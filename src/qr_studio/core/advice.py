"""What the tab tells the user. Only the color order blocks; nothing here promises a scan."""
from __future__ import annotations

from .colors import MIN_CONTRAST, contrast_ratio, is_darker
from .layout import Design

DARKER_CODE = "Pick a darker code filament than the plate filament."
LOW_CONTRAST = "The two filament colors have low contrast. Pick colors further apart so a phone can tell them apart."
TOWER_OFF = "The prime tower is off. Turn it on for clean color changes."
PAUSE_HINT = "One filament: pause at layer {layer} (Z {z:.2f} mm). In the preview, right-click that layer on the slider and choose Add pause."


def blocking_problem(design: Design, colors: tuple) -> str | None:
    """`colors` is (plate, code); either may be None when the presets cannot be read."""
    plate, code = colors
    if design.single_filament or plate is None or code is None:
        return None
    return None if is_darker(code, plate) else DARKER_CODE


def warnings_for(design: Design, colors: tuple, tower_on) -> list:
    """`tower_on` is None when the presets could not be read; then nothing is claimed."""
    warnings = []
    plate, code = colors
    if not design.single_filament and plate and code and contrast_ratio(plate, code) < MIN_CONTRAST:
        warnings.append(LOW_CONTRAST)
    if tower_on is False and not design.single_filament:
        warnings.append(TOWER_OFF)
    return warnings
