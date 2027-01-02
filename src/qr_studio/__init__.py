"""QR Studio for OrcaSlicer 2.5: content becomes a printable QR code part.

Host calls happen here, on the UI thread. Builds run on one worker thread and touch only plain
data. The content is never logged, named or stored: the one file written holds geometry only,
which still encodes the content, and is removed soon after OrcaSlicer has loaded it.
"""
import dataclasses
import os
import re
import threading

import orca

from . import plate
from .core import advice, keyring, print_settings, scan_check
from .core.colors import relative_luminance
from .core.layout import (
    COLOR_DEPTH, SHAPE_DEFAULTS, SHAPE_RANGES, Design, arrange, caption_cap_height, design_from, preview_payload, size_advice,
)
from .core.pause import pause_layer
from .core.payloads import SOCIAL_NETWORKS, TYPES, PayloadError, payload, suggested_caption
from .core.qr import SHORTEN_CONTENT, SizeError, encode
from .core.solids import build_parts
from .core.threemf import qr_3mf
from .ui import PAGE_HTML

PAGE_NAME = "QR Studio"
FILE_NAME = "qr_studio.3mf"
# OrcaSlicer reads the file only after the user answers its load-choice dialog, which may stay open a while.
CLEANUP_DELAY_SECONDS = 600
SUPPORTED_NOZZLE = 0.4
NOZZLE_TOLERANCE = 0.001
DEFAULT_BED_CENTER = (128.0, 128.0)
DEFAULT_FIRST_LAYER = 0.2
UNKNOWN_VERSION = "2.5.5"
MIDDLE_GRAY = "#808080"  # where a filament without a color ranks between light and dark
LIGHT_GRAY, DARK_GRAY = 255, 0  # what the check assumes when the colors are unknown or picked at the pause
MISSING_SLOT = "This project has no filament {slot}. Add it in OrcaSlicer, or pick another filament."
BLANK_OPTION = ' "\t\r\n'  # what an empty text option can still hold when it is read as text
REFRESH_EVENTS = (
    orca.LifecycleEvent.NewProject,
    orca.LifecycleEvent.ProjectOpened,
    orca.LifecycleEvent.ObjectAdded,
    orca.LifecycleEvent.ObjectDeleted,
    orca.LifecycleEvent.PresetSelected,
)
STILL_WORKING = "Still working on the last request. Try again when it has finished."
SSID_SPACES = "The network name starts or ends with a space. Keep it only if your network's name really has one."


def preset_value(key):
    try:
        return orca.host.preset_bundle().full_config_value(key)
    except (RuntimeError, KeyError, AttributeError):
        return None


def first_number(value):
    found = re.search(r"[-\d.]+", str(value or ""))
    return float(found.group()) if found else None


def prime_tower_on():
    value = preset_value("enable_prime_tower")
    return None if value is None else str(value) not in ("0", "false")


def pause_gcode_missing():
    """True when the printer profile holds no pause command; None when it cannot be read."""
    value = preset_value("machine_pause_gcode")
    return None if value is None else not str(value).strip(BLANK_OPTION)


def printer_state():
    return {
        "nozzle": first_number(preset_value("nozzle_diameter")),
        "tower_on": prime_tower_on(),
        "first_layer": first_number(preset_value("initial_layer_print_height")) or DEFAULT_FIRST_LAYER,
        "pause_missing": pause_gcode_missing(),
    }


def filament_slots():
    """The project's filaments, in slot order; slot numbers start at 1. A color OrcaSlicer does not report is None."""
    try:
        names = list(orca.host.preset_bundle().current_filament_preset_names())
    except (RuntimeError, AttributeError):
        names = []
    colors = re.findall(r"#[0-9A-Fa-f]{6}", str(preset_value("filament_colour") or ""))
    count = max(len(names), len(colors), 1)
    return [
        {"slot": i + 1, "name": names[i] if i < len(names) else f"Filament {i + 1}", "color": colors[i] if i < len(colors) else None}
        for i in range(count)
    ]


def default_slots(filaments):
    """Dark modules on a light ground: the lightest filament carries the plate, the darkest the code."""
    def lightness(filament):
        return relative_luminance(filament["color"] or MIDDLE_GRAY)
    light = max(filaments, key=lightness)
    others = [filament for filament in filaments if filament is not light]  # one color everywhere still means two slots
    return {"plate_filament": light["slot"], "code_filament": min(others or [light], key=lightness)["slot"]}


def object_count():
    """Objects in the open project; None when the model cannot be read. Read on the UI thread only."""
    try:
        return orca.host.model().object_count()
    except (RuntimeError, AttributeError):
        return None


def host_state():
    """What the page shows of OrcaSlicer; it asks again whenever something may have changed."""
    filaments = filament_slots()
    return {"printer": printer_state(), "filaments": filaments, "default_slots": default_slots(filaments), "object_count": object_count()}


def slot_color(filaments, slot):
    return next((f["color"] for f in filaments if f["slot"] == slot), None)


def bed_center():
    corners = re.findall(r"([-\d.]+)x([-\d.]+)", str(preset_value("printable_area") or ""))
    if not corners:
        return DEFAULT_BED_CENTER
    xs, ys = [float(x) for x, _ in corners], [float(y) for _, y in corners]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def running_version():
    try:
        return str(orca.host.app_info()["version"] or "").strip() or UNKNOWN_VERSION
    except (RuntimeError, KeyError, AttributeError):
        return UNKNOWN_VERSION


def nozzle_problem():
    """The reason Add refuses this printer preset, or None when the nozzle fits or cannot be read."""
    nozzle = first_number(preset_value("nozzle_diameter"))
    if nozzle is not None and abs(nozzle - SUPPORTED_NOZZLE) > NOZZLE_TOLERANCE:
        return f"This version is made for a {SUPPORTED_NOZZLE} mm nozzle, and the printer preset has {nozzle:g} mm."
    return None


def require_supported_nozzle():
    problem = nozzle_problem()
    if problem:
        raise ValueError(problem)


def require_slots_exist(design):
    known = {f["slot"] for f in filament_slots()}
    for slot in design.filaments:
        if slot not in known:
            raise ValueError(MISSING_SLOT.format(slot=slot))


def keyring_choices():
    """The shared keyring section, with the shared module's own labels."""
    labeled = lambda values: [[value, keyring.LABELS[value]] for value in values]  # noqa: E731
    return {
        "keyrings": labeled(keyring.KEYRINGS),
        "positions": labeled(keyring.POSITIONS),
        "corners": labeled(keyring.CORNERS),
        "hole_sizes": list(keyring.HOLE_SIZES),
        "thickness": [keyring.MIN_THICKNESS, keyring.MAX_THICKNESS],
        "corner_radius": [0.0, keyring.MAX_CORNER_RADIUS, keyring.CORNER_STEP],
    }


def remove_file(path):
    try:
        os.remove(path)
    except FileNotFoundError:
        pass


@dataclasses.dataclass(frozen=True)
class HostView:
    """Everything a build needs from the host, read on the UI thread."""
    colors: tuple  # (plate, code) hex colors, None when unknown
    grays: tuple  # (plate, code) for the scan check
    warnings: list


def fitting_caption(kind, fields, code_width):
    """The suggested caption when it fits under the code, else nothing: the user types one."""
    suggestion = suggested_caption(kind, fields)
    if not suggestion:
        return ""
    try:
        caption_cap_height(suggestion, code_width)
    except ValueError:
        return ""
    return suggestion


def build_job(kind, fields, design, view):
    """Runs on the worker: plain data in, the preview message and the built parts out."""
    text = payload(kind, fields)
    try:
        code = encode(text, design.code_width)
    except SizeError as error:
        raise ValueError(size_advice(error, design.shape)) from None
    arrangement = arrange(design, code)
    built = build_parts(design, arrangement)
    result = scan_check.check(built, text, *view.grays)
    warnings = list(view.warnings)
    if kind == "wifi" and str(fields.get("ssid") or "") != str(fields.get("ssid") or "").strip():
        warnings.append(SSID_SPACES)
    message = {
        "type": "preview",
        "preview": preview_payload(arrangement),
        "scan": {"ok": result.ok, "message": result.message, "version": code.version, "modules": len(code.modules),
                 "module_size": round(code.module_size, 2)},
        "warnings": warnings,
        "caption_suggestion": fitting_caption(kind, fields, design.code_width),
    }
    return message, built, result


class QrStudioPage(orca.pages.PagesPluginCapabilityBase):
    worker = None  # one build at a time
    cleanup_timer = None

    def get_name(self):
        return PAGE_NAME

    def get_ui(self):
        return PAGE_HTML

    def get_icon(self):
        """OrcaSlicer strips the extension, adds .svg and uses an existing path as it is."""
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.svg").replace("\\", "/")

    def on_message(self, data):
        handlers = {"init": self._init, "state": self._state, "preview": self._preview, "add": self._add}
        handler = handlers.get(data.get("cmd"))
        if handler is None:
            return
        try:
            handler(data)
        except (ValueError, OSError) as error:
            self.post_message({"type": "error", "message": str(error)})

    def on_lifecycle_event(self, event, _ctx):
        """The tab is built once and stays open. Events can come from any thread, so the page is
        told to ask for the state, and the host is read in on_message on the UI thread."""
        if event in REFRESH_EVENTS:
            self.post_message({"type": "refresh"})

    def _file_path(self):
        return os.path.join(orca.host.plugin.storage(), FILE_NAME)

    def _init(self, _data):
        remove_file(self._file_path())  # a file left by a closed session
        self.post_message({
            "type": "init",
            "types": list(TYPES),
            "defaults": dataclasses.asdict(Design()),
            "shape_defaults": {shape: list(values) for shape, values in SHAPE_DEFAULTS.items()},
            "shape_ranges": {shape: list(values) for shape, values in SHAPE_RANGES.items()},
            "social_networks": list(SOCIAL_NETWORKS),
            "keyring": keyring_choices(),
            "host": host_state(),
        })

    def _state(self, _data):
        self.post_message({"type": "state", "host": host_state()})

    def _busy(self):
        return self.worker is not None and self.worker.is_alive()

    def _start(self, target, *arguments):
        worker = threading.Thread(target=self._guarded, args=(target, *arguments), daemon=True)
        try:
            worker.start()
        except PermissionError:
            # threads were not granted: build here, which keeps the slicer busy for a few seconds
            self.worker = None
            self._guarded(target, *arguments)
            return
        self.worker = worker

    def _guarded(self, target, *arguments):
        try:
            self.post_message(target(*arguments))
        except (PayloadError, ValueError, OSError) as error:
            self.post_message({"type": "error", "message": str(error)})
        except Exception as error:
            self.post_message({"type": "error", "message": f"Something went wrong: {type(error).__name__}"})
            raise

    def _host_view(self, design):
        filaments = filament_slots()
        printer = printer_state()
        if design.single_filament:
            colors, grays = (None, None), (LIGHT_GRAY, DARK_GRAY)
        else:
            colors = (slot_color(filaments, design.plate_filament), slot_color(filaments, design.code_filament))
            grays = (scan_check.gray_for(colors[0], LIGHT_GRAY), scan_check.gray_for(colors[1], DARK_GRAY))
        warnings = advice.warnings_for(design, colors, printer["tower_on"], printer["pause_missing"])
        if nozzle_problem():
            warnings.insert(0, nozzle_problem())  # said before Add, which refuses it
        if design.single_filament:
            layer, z = pause_layer(design.thickness - COLOR_DEPTH, printer["first_layer"])
            warnings.append(advice.PAUSE_HINT.format(layer=layer, z=z))
        return HostView(colors=colors, grays=grays, warnings=warnings)

    def _request(self, data):
        """With `caption_auto` the page has not typed a caption: the suggestion is used when it fits."""
        kind, fields, params = str(data.get("kind", "")), dict(data.get("fields") or {}), dict(data.get("params") or {})
        if params.get("caption_auto"):
            width = design_from(params).code_width
            params["caption"] = fitting_caption(kind, fields, width) if kind in TYPES else ""
        design = design_from(params)
        design.validate()
        return kind, fields, design

    def _preview(self, data):
        kind, fields, design = self._request(data)
        if self._busy():
            self.post_message({"type": "busy"})  # the page asks again when the running build answers
            return
        view = self._host_view(design)
        self._start(lambda: build_job(kind, fields, design, view)[0])

    def _add(self, data):
        kind, fields, design = self._request(data)
        if self._busy():
            raise ValueError(STILL_WORKING)
        require_supported_nozzle()
        require_slots_exist(design)
        view = self._host_view(design)
        problem = advice.blocking_problem(design, view.colors)
        if problem:
            raise ValueError(problem)
        if self.cleanup_timer is not None:
            self.cleanup_timer.cancel()  # an older timer must not remove this add's file
        path = self._file_path()
        remove_file(path)
        self._start(self._build_and_place, kind, fields, design, view, path, bed_center(), running_version(), object_count())

    def _build_and_place(self, kind, fields, design, view, path, center, version, objects_before):
        """Runs on the worker: no host calls here."""
        message, built, result = build_job(kind, fields, design, view)
        if not result.ok:
            return {"type": "error", "message": result.message}
        content = qr_3mf(built, design.filaments, print_settings.per_object(design), center, version)
        with open(path, "wb") as handle:
            handle.write(content)
        if not plate.add_to_plate(path):
            # the user imports it by hand, so it stays until the next add or the next session
            return {"type": "added", "plate": "manual", "path": path, "warnings": message["warnings"]}
        self._schedule_cleanup(path)
        return {"type": "added", "plate": "added", "objects_before": objects_before, "warnings": message["warnings"]}

    def _schedule_cleanup(self, path):
        timer = threading.Timer(CLEANUP_DELAY_SECONDS, remove_file, args=(path,))
        timer.daemon = True
        try:
            timer.start()
        except PermissionError:
            return  # without threads the file goes at the next add or when the tab opens again
        self.cleanup_timer = timer


@orca.plugin
class QrStudioPlugin(orca.base):
    def register_capabilities(self):
        # Builds run on a thread so the slicer stays usable. No network: everything is local.
        orca.request_permissions(threading=True)
        orca.register_capability(QrStudioPage)
