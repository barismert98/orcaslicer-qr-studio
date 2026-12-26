"""The user's choices, and the 2D arrangement in mm that the solids are cut from.

The code box is [0, code_width] in x and y, y up. Everything else is placed around it, outside
the quiet zone.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, fields

import manifold3d

from . import keyring as rings  # the shared keyring module; `keyring` is also a Design field
from .outlines import disc_outline
from .qr import QUIET_ZONE_MODULES, SHORTEN_CONTENT, QrCode, SizeError, dark_squares
from .text import text_loops, text_width

SQUARE, KEYCHAIN, COASTER = "square", "keychain", "coaster"
SHAPES = (SQUARE, KEYCHAIN, COASTER)
INLAY, RAISED = "inlay", "raised"
STYLES = (INLAY, RAISED)
FACE_UP, FACE_DOWN = "up", "down"
FACES = (FACE_UP, FACE_DOWN)

SHAPE_DEFAULTS = {SQUARE: (50.0, 3.0), KEYCHAIN: (30.0, rings.DEFAULT_THICKNESS), COASTER: (50.0, 4.0)}  # (code width, thickness)
SHAPE_RANGES = {SQUARE: (25.0, 100.0), KEYCHAIN: (20.0, 50.0), COASTER: (30.0, 70.0)}
LAYER_HEIGHT = 0.2
COLOR_DEPTH = 0.6  # three layers, so a light color hides the dark one under it
MIN_BASE = 0.6  # plastic under the color layers
MAX_THICKNESS = 6.0
LAYER_TOLERANCE = 1e-6
MAX_FILAMENT_SLOT = 16
KEYRING_EXTRAS = ()  # the shared module's extras (pointed tag, slot inside) are not offered here
MAX_CAPTION_LENGTH = 40
TEXT_START_CAP = 5.0
TEXT_MIN_CAP = 3.5  # the smallest letters a 0.4 mm nozzle prints legibly
TEXT_CAP_STEP = 0.25
TEXT_FIT = 0.9  # of the code width
TEXT_GAP = 1.5  # between the quiet zone and the caption
PLATE_MARGIN = 2.0  # plate beyond the quiet zone, and below the caption
PLATE_CORNER_RADIUS = 2.0  # square plates
MAX_DISC = 120.0
PREVIEW_DECIMALS = 2

NUMBER_LABELS = {
    "code_width": "the code size",
    "thickness": "the thickness",
    "hole_size": "the hole size",
    "corner_radius": "the corner radius",
    "plate_filament": "the plate filament",
    "code_filament": "the code filament",
}
NEEDS_SQUARE = "This content needs a code at least {width:g} mm wide. Pick the square plate, or shorten the content."
CAPTION_TOO_LONG = "The caption does not fit. Shorten it or make the code larger."
COASTER_TOO_BIG = f"The coaster would be wider than {MAX_DISC:g} mm. Make the code smaller or shorten the caption."


@dataclass(frozen=True)
class Design:
    shape: str = SQUARE
    code_width: float = SHAPE_DEFAULTS[SQUARE][0]
    thickness: float = SHAPE_DEFAULTS[SQUARE][1]
    style: str = INLAY
    face: str = FACE_UP
    single_filament: bool = False
    plate_filament: int = 1
    code_filament: int = 2
    keyring: str = rings.DEFAULT_KEYRING  # the keychain shape only
    hole_size: float = rings.DEFAULT_HOLE_SIZE
    position: str = rings.DEFAULT_POSITION
    corners: str = rings.DEFAULT_CORNERS
    corner_radius: float = rings.DEFAULT_CORNER_RADIUS
    caption: str = ""

    @property
    def keyring_options(self) -> rings.KeyringOptions:
        return rings.KeyringOptions(self.keyring, self.hole_size, self.position)

    @property
    def filaments(self) -> tuple:
        return (self.plate_filament,) if self.single_filament else (self.plate_filament, self.code_filament)

    def validate(self) -> None:
        if self.shape not in SHAPES or self.style not in STYLES or self.face not in FACES:
            raise ValueError("Unknown shape, style or face.")
        low, high = SHAPE_RANGES[self.shape]
        if not low <= self.code_width <= high:
            raise ValueError(f"The code width must be {low:g} to {high:g} mm for this shape.")
        self._validate_thickness()
        if self.single_filament and self.style == INLAY:
            raise ValueError("One filament needs raised modules.")
        if self.style == RAISED and self.face == FACE_DOWN:
            raise ValueError("Raised modules need the code facing up.")
        for slot in self.filaments:
            if not 1 <= slot <= MAX_FILAMENT_SLOT:
                raise ValueError(f"Filament slots run from 1 to {MAX_FILAMENT_SLOT}.")
        if not self.single_filament and self.plate_filament == self.code_filament:
            raise ValueError("Pick two different filaments for the plate and the code.")
        if len(self.caption) > MAX_CAPTION_LENGTH:
            raise ValueError(f"The caption can be at most {MAX_CAPTION_LENGTH} characters.")
        self.keyring_options.validate(extras=KEYRING_EXTRAS)
        rings.validate_corners(self.corners, self.corner_radius)

    def _validate_thickness(self) -> None:
        if self.shape == KEYCHAIN and not rings.MIN_THICKNESS <= self.thickness <= rings.MAX_THICKNESS:
            raise ValueError(f"The thickness must be {rings.MIN_THICKNESS:g} to {rings.MAX_THICKNESS:g} mm for a keychain.")
        if not COLOR_DEPTH + MIN_BASE <= self.thickness <= MAX_THICKNESS:
            raise ValueError(f"The thickness must be at least {COLOR_DEPTH + MIN_BASE:g} and at most {MAX_THICKNESS:g} mm.")
        layers = self.thickness / LAYER_HEIGHT
        if abs(layers - round(layers)) > LAYER_TOLERANCE:
            raise ValueError(f"The thickness must be a multiple of {LAYER_HEIGHT:g} mm.")


def design_from(params: dict) -> Design:
    """Missing keys keep their defaults; values arrive from the page as strings or numbers.
    Option names saved by older versions (attachment, side) are mapped to the shared ones."""
    params = rings.renamed(params)
    values = {}
    for field in fields(Design):
        if field.name not in params:
            continue
        raw = params[field.name]
        if field.type == "bool":
            values[field.name] = raw is True or str(raw).lower() in ("true", "1", "yes", "on")
        elif field.type in ("float", "int"):
            values[field.name] = _number(field.name, raw, float if field.type == "float" else int)
        else:
            values[field.name] = str(raw)
    return Design(**values)


def _number(name: str, raw, kind):
    """A cleared number box arrives as null or an empty string."""
    try:
        return kind(raw)
    except (TypeError, ValueError):
        raise ValueError(f"Fill in {NUMBER_LABELS.get(name, name)}.") from None


def size_advice(error: SizeError, shape: str) -> str:
    """Name a size only when some shape can reach it."""
    if error.smallest_width <= SHAPE_RANGES[shape][1]:
        return str(error)
    if error.smallest_width <= SHAPE_RANGES[SQUARE][1]:
        return NEEDS_SQUARE.format(width=error.smallest_width)
    return SHORTEN_CONTENT


@dataclass(frozen=True)
class Arrangement:
    plate: tuple  # even-odd loops: the outline and its holes
    code: tuple  # the dark modules
    caption: tuple  # the caption's letters, in the code's color
    bounds: tuple  # (low_x, low_y, high_x, high_y) of the plate


def caption_cap_height(caption: str, code_width: float) -> float:
    """The largest letters, in 0.25 mm steps from 5 mm down, whose line fits 90% of the code width."""
    steps = round((TEXT_START_CAP - TEXT_MIN_CAP) / TEXT_CAP_STEP)
    for step in range(steps + 1):
        cap = TEXT_START_CAP - step * TEXT_CAP_STEP
        if text_width(caption, cap) <= TEXT_FIT * code_width:
            return cap
    raise ValueError(CAPTION_TOO_LONG)


def arrange(design: Design, code: QrCode) -> Arrangement:
    width = code.code_width
    quiet = QUIET_ZONE_MODULES * code.module_size
    caption = _caption(design.caption.strip(), width, quiet)
    content_bottom = _low_y(caption) if caption else -quiet
    if design.shape == COASTER:
        outline = _coaster(width, quiet, caption)
    else:
        outline = _rectangular_plate(design, width, quiet, content_bottom if caption else None)
    return Arrangement(plate=outline, code=dark_squares(code), caption=caption, bounds=_bounds(outline))


def _rectangular_plate(design: Design, width: float, quiet: float, caption_bottom) -> tuple:
    """Square plate or keychain body around the quiet zone; a keychain then gets the shared rings."""
    corners, radius = (design.corners, design.corner_radius) if design.shape == KEYCHAIN else (rings.ROUND, PLATE_CORNER_RADIUS)
    margin = _corner_margin(corners, radius)
    bottom = caption_bottom - margin if caption_bottom is not None else -quiet - margin
    left, top = -quiet - margin, width + quiet + margin
    body = rings.cornered_rectangle(width - 2 * left, top - bottom, corners, radius).translate((left, bottom))
    if design.shape != KEYCHAIN:
        return _loops(body)
    outline, holes = rings.attach(body, design.keyring_options)
    return _loops(outline - holes)


def _corner_margin(corners: str, radius: float) -> float:
    """Plate beyond the quiet zone, so a cut corner never reaches it.

    A round corner of radius r stays clear of the zone's corner with r * (1 - 1/sqrt 2) of margin;
    a chamfer of r needs r / 2.
    """
    if corners == rings.CHAMFER:
        return max(PLATE_MARGIN, radius / 2)
    if corners == rings.ROUND:
        return max(PLATE_MARGIN, radius * (1 - 1 / math.sqrt(2)))
    return PLATE_MARGIN


def _loops(section: manifold3d.CrossSection) -> tuple:
    return tuple(tuple((float(x), float(y)) for x, y in loop) for loop in section.to_polygons())


def _caption(caption: str, width: float, quiet: float) -> tuple:
    """Centered under the code; the letters' top sits TEXT_GAP below the quiet zone."""
    if not caption:
        return ()
    loops = text_loops(caption, caption_cap_height(caption, width))
    low_x, _, high_x, high_y = _bounds(loops)
    shift_x, shift_y = width / 2 - (low_x + high_x) / 2, -quiet - TEXT_GAP - high_y
    return tuple(tuple((x + shift_x, y + shift_y) for x, y in loop) for loop in loops)


def _coaster(width: float, quiet: float, caption: tuple):
    """The smallest disc around the code, its quiet zone and the caption, centered on their box."""
    corners = [(-quiet, -quiet), (width + quiet, -quiet), (width + quiet, width + quiet), (-quiet, width + quiet)]
    if caption:
        low_x, low_y, high_x, high_y = _bounds(caption)
        corners += [(low_x, low_y), (high_x, low_y)]
    low_y = min(y for _, y in corners)
    center = (width / 2, (low_y + width + quiet) / 2)
    radius = max(math.hypot(x - center[0], y - center[1]) for x, y in corners) + PLATE_MARGIN
    if 2 * radius > MAX_DISC:
        raise ValueError(COASTER_TOO_BIG)
    return disc_outline(radius, center).plate


def _low_y(loops: tuple) -> float:
    return min(y for loop in loops for _, y in loop)


def _bounds(loops: tuple) -> tuple:
    xs = [x for loop in loops for x, _ in loop]
    ys = [y for loop in loops for _, y in loop]
    return (min(xs), min(ys), max(xs), max(ys))


def preview_payload(arrangement: Arrangement) -> dict:
    def rounded(polygons):
        return [[[round(x, PREVIEW_DECIMALS), round(y, PREVIEW_DECIMALS)] for x, y in polygon] for polygon in polygons]

    return {
        "plate": rounded(arrangement.plate),
        "code": rounded(arrangement.code),
        "caption": rounded(arrangement.caption),
        "bounds": [round(value, PREVIEW_DECIMALS) for value in arrangement.bounds],
    }
