"""Decode the part as built, before it reaches the plate.

The code's face is drawn in the filaments' own lightness and read with zxing-cpp. Inverted codes
are not tried, because many phone cameras do not try them either. The world around the part is
drawn dark, so only the plate's own quiet zone separates the code from its surroundings.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import zxingcpp

from .colors import relative_luminance

PIXELS_PER_MM = 10
OUTSIDE_GRAY = 0
OUTSIDE_MARGIN = 3.0  # mm of dark surroundings drawn around the part
SRGB_LINEAR_LIMIT = 0.0031308
MAX_GRAY = 255
DOES_NOT_READ = "The code does not read in the check. Make it larger, shorten the content or pick filaments with more contrast."
READS_WRONG = "The code reads differently from the content in the check. Make it larger."


@dataclass(frozen=True)
class ScanResult:
    ok: bool
    decoded: str | None
    message: str


def gray_for(hex_color: str | None, fallback: int) -> int:
    """The sRGB gray a camera sees for this filament color, by its relative luminance."""
    if hex_color is None:
        return fallback
    luminance = relative_luminance(hex_color)
    encoded = 12.92 * luminance if luminance <= SRGB_LINEAR_LIMIT else 1.055 * luminance ** (1 / 2.4) - 0.055
    return round(MAX_GRAY * encoded)


def check(built, payload: str, plate_gray: int, code_gray: int) -> ScanResult:
    low_x, low_y, high_x, high_y = _bounds(built.face_plate)
    bounds = (low_x - OUTSIDE_MARGIN, low_y - OUTSIDE_MARGIN, high_x + OUTSIDE_MARGIN, high_y + OUTSIDE_MARGIN)
    image_plate = rasterize(built.face_plate, bounds, PIXELS_PER_MM)
    image = np.full(image_plate.shape, OUTSIDE_GRAY, np.uint8)
    image[image_plate] = plate_gray
    image[rasterize(built.face_code, bounds, PIXELS_PER_MM)] = code_gray
    results = zxingcpp.read_barcodes(image, formats=zxingcpp.BarcodeFormat.QRCode, try_invert=False, text_mode=zxingcpp.TextMode.Plain)
    if len(results) != 1:
        return ScanResult(ok=False, decoded=None, message=DOES_NOT_READ)
    decoded = results[0].text
    if decoded != payload:
        return ScanResult(ok=False, decoded=decoded, message=READS_WRONG)
    return ScanResult(ok=True, decoded=decoded, message="")


def rasterize(loops, bounds: tuple, pixels_per_mm: float) -> np.ndarray:
    """Even-odd fill sampled at pixel centers. Row 0 is the top (highest y), as an image is read."""
    low_x, low_y, high_x, high_y = bounds
    width = int(round((high_x - low_x) * pixels_per_mm))
    height = int(round((high_y - low_y) * pixels_per_mm))
    starts, ends = _edges(loops)
    if len(starts) == 0:
        return np.zeros((height, width), bool)
    row_y = high_y - (np.arange(height) + 0.5) / pixels_per_mm
    y1, y2 = starts[:, 1][None, :], ends[:, 1][None, :]
    y = row_y[:, None]
    crosses = (y1 <= y) != (y2 <= y)
    with np.errstate(divide="ignore", invalid="ignore"):
        x = starts[:, 0] + (y - y1) * (ends[:, 0] - starts[:, 0]) / (y2 - y1)
    rows, edges = np.nonzero(crosses)
    # each crossing flips every pixel whose center lies right of it
    columns = np.clip(np.ceil((x[rows, edges] - low_x) * pixels_per_mm - 0.5).astype(int), 0, width)
    flips = np.zeros((height, width + 1), np.int32)
    np.add.at(flips, (rows, columns), 1)
    return (np.cumsum(flips, axis=1)[:, :width] % 2).astype(bool)


def _edges(loops) -> tuple:
    starts, ends = [], []
    for loop in loops:
        points = np.asarray(loop, dtype=np.float64)
        if len(points) < 3:
            continue
        starts.append(points)
        ends.append(np.roll(points, -1, axis=0))
    if not starts:
        return np.empty((0, 2)), np.empty((0, 2))
    return np.concatenate(starts), np.concatenate(ends)


def _bounds(loops) -> tuple:
    points = np.concatenate([np.asarray(loop, dtype=np.float64) for loop in loops])
    return (*points.min(axis=0), *points.max(axis=0))
