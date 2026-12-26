"""Filament colors: how light they are, and whether a phone can tell them apart."""
from __future__ import annotations

import re

MIN_CONTRAST = 3.0
HEX_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")
SRGB_LINEAR_LIMIT = 0.04045
SRGB_WEIGHTS = (0.2126, 0.7152, 0.0722)


def relative_luminance(color: str) -> float:
    """WCAG 2.x relative luminance, 0 for black to 1 for white."""
    if not HEX_COLOR.match(str(color)):
        raise ValueError(f"Not a #RRGGBB color: {color}")
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= SRGB_LINEAR_LIMIT else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return sum(weight * value for weight, value in zip(SRGB_WEIGHTS, linear))


def contrast_ratio(color_a: str, color_b: str) -> float:
    """WCAG 2.x contrast ratio, 1 to 21. A high ratio does not mean the code scans."""
    lighter, darker = sorted((relative_luminance(color_a), relative_luminance(color_b)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def is_darker(code_color: str, plate_color: str) -> bool:
    """Phones read dark modules on a light ground; many fail on the inverse."""
    return relative_luminance(code_color) < relative_luminance(plate_color)
