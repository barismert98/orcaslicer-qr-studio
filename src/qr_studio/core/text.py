"""A line of text as flat loops in mm, drawn with the bundled Noto Sans Bold (SIL Open Font License 1.1).

The baseline is at y = 0 and the first letter starts at x = 0. Letters are placed by their advance
widths; kerning is left out.
"""
from __future__ import annotations

import math
import threading
from functools import lru_cache
from pathlib import Path

import manifold3d
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont


FONT_PATH = Path(__file__).resolve().parent.parent / "fonts" / "NotoSans-Bold.ttf"
FLATTEN_TOLERANCE_MM = 0.02
SPACE = " "
MAX_CURVE_STEPS = 64
CUBIC_ERROR_FACTOR = 0.75  # chord error of n equal steps is at most 3/4 * second difference / n^2
_FONT_LOCK = threading.Lock()  # the font loads glyphs on demand, and the worker and the UI thread both draw


class MissingGlyph(ValueError):
    def __init__(self, letter: str) -> None:
        super().__init__(f"The font has no letter for “{letter}”.")


class _LoopPen(BasePen):
    """Collects a glyph's contours as point lists in font units, curves flattened."""

    def __init__(self, glyph_set, tolerance: float) -> None:
        super().__init__(glyph_set)
        self.tolerance = tolerance
        self.loops = []
        self._current = []

    def _moveTo(self, point):
        self._current = [point]

    def _lineTo(self, point):
        self._current.append(point)

    def _curveToOne(self, first, second, end):
        self._current.extend(flatten_cubic(self._current[-1], first, second, end, self.tolerance))

    def _qCurveToOne(self, control, end):
        start = self._current[-1]
        first = (start[0] + 2 / 3 * (control[0] - start[0]), start[1] + 2 / 3 * (control[1] - start[1]))
        second = (end[0] + 2 / 3 * (control[0] - end[0]), end[1] + 2 / 3 * (control[1] - end[1]))
        self._curveToOne(first, second, end)

    def _closePath(self):
        if len(self._current) >= 3:
            self.loops.append(tuple(self._current))
        self._current = []

    _endPath = _closePath


def flatten_cubic(p0: tuple, p1: tuple, p2: tuple, p3: tuple, tolerance: float) -> list:
    """Points after p0, in as few equal steps as keep the chord within `tolerance`, in the points' units."""
    second = max(math.hypot(a[0] - 2 * b[0] + c[0], a[1] - 2 * b[1] + c[1]) for a, b, c in ((p0, p1, p2), (p1, p2, p3)))
    steps = min(MAX_CURVE_STEPS, max(1, math.ceil(math.sqrt(CUBIC_ERROR_FACTOR * second / tolerance))))
    points = []
    for step in range(1, steps + 1):
        t = step / steps
        u = 1 - t
        points.append((
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
        ))
    return points


@lru_cache(maxsize=1)
def _font():
    font = TTFont(str(FONT_PATH), lazy=True)
    return font, font.getGlyphSet(), font.getBestCmap(), font["hmtx"], font["OS/2"].sCapHeight


def _glyph_names(text: str) -> list:
    _, _, cmap, _, _ = _font()
    names = []
    for letter in text:
        if ord(letter) not in cmap:
            raise MissingGlyph(letter)
        names.append(cmap[ord(letter)])
    return names


def text_width(text: str, cap_height: float) -> float:
    with _FONT_LOCK:
        _, _, _, metrics, font_cap = _font()
        return sum(metrics[name][0] for name in _glyph_names(text)) * cap_height / font_cap


def text_loops(text: str, cap_height: float) -> tuple:
    """Non-overlapping loops, safe to fill even-odd: a letter's counters stay open."""
    with _FONT_LOCK:
        _, glyph_set, _, metrics, font_cap = _font()
        scale = cap_height / font_cap
        loops, cursor = [], 0.0
        for name in _glyph_names(text):
            pen = _LoopPen(glyph_set, FLATTEN_TOLERANCE_MM / scale)
            glyph_set[name].draw(pen)
            loops += [tuple((cursor + x * scale, y * scale) for x, y in loop) for loop in pen.loops]
            cursor += metrics[name][0] * scale
    return _merged(loops)


def _merged(loops: list) -> tuple:
    """Fonts may overlap contours (a ring on an A, a cedilla). Filled by winding they merge into clean loops."""
    if not loops:
        return ()
    merged = manifold3d.CrossSection([list(loop) for loop in loops], manifold3d.FillRule.NonZero)
    return tuple(tuple((float(x), float(y)) for x, y in loop) for loop in merged.to_polygons())
