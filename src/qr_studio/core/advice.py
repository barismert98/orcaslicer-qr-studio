"""What the tab tells the user. Only the color order blocks; nothing here promises a scan."""
from __future__ import annotations

from .colors import MIN_CONTRAST, contrast_ratio, is_darker
from .layout import Design

COLORS_FROM_PREPARE = "QR Studio uses the filament colors set in Prepare, so give them the colors that are really loaded."
DARKER_CODE = f"The code has to be darker than the plate: pick a darker code filament. {COLORS_FROM_PREPARE}"
LOW_CONTRAST = f"The two filament colors have low contrast. Pick colors further apart so a phone can tell them apart. {COLORS_FROM_PREPARE}"
TOWER_OFF = "The prime tower is off. Turn it on for clean color changes: process settings, Multimaterial tab."
COLOR_UNKNOWN = "OrcaSlicer reports no color for a filament you picked, so the scan check assumes a white plate or a black code in its place."
NO_PAUSE_GCODE = (
    "Do not print yet: your printer profile has no pause command, so the printer will not stop for the swap. "
    "Fill in Printer settings > Machine G-code > Pause G-code first."
)
PAUSE_HINT = (
    "Swap by hand: pause at layer {layer} (Z {z:.2f} mm), the first layer of the code. "
    "The steps are under How to print it."
)


def blocking_problem(design: Design, colors: tuple) -> str | None:
    """`colors` is (plate, code); either may be None when OrcaSlicer reports no color."""
    plate, code = colors
    if design.single_filament or plate is None or code is None:
        return None
    return None if is_darker(code, plate) else DARKER_CODE


def warnings_for(design: Design, colors: tuple, tower_on, pause_missing=None) -> list:
    """`tower_on` and `pause_missing` are None when the presets could not be read; then nothing is claimed."""
    warnings = []
    plate, code = colors
    problem = blocking_problem(design, colors)
    if problem:
        warnings.append(problem)  # Add stays disabled, so this is where the user reads it
    elif not design.single_filament and plate and code and contrast_ratio(plate, code) < MIN_CONTRAST:
        warnings.append(LOW_CONTRAST)
    if not design.single_filament and None in colors:
        warnings.append(COLOR_UNKNOWN)
    if pause_missing and design.single_filament:
        warnings.append(NO_PAUSE_GCODE)
    if tower_on is False and not design.single_filament:
        warnings.append(TOWER_OFF)
    return warnings
