"""The payload as a QR module grid, sized to the code width the user picked."""
from __future__ import annotations

import math
from dataclasses import dataclass

import segno

MIN_MODULE = 1.0  # mm; about two and a half 0.42 mm lines, the finest a 0.4 mm nozzle prints cleanly
QUIET_ZONE_MODULES = 2  # light margin around the code; the scan check renders exactly this
BASE_ERROR = "m"  # segno raises it for free when the same version has room
SHORTEN_CONTENT = "This content is too long for a printable code. Shorten it."

Polygon = tuple


class SizeError(ValueError):
    def __init__(self, modules: int) -> None:
        self.modules = modules
        self.smallest_width = math.ceil(modules * MIN_MODULE)
        super().__init__(f"This content needs a code at least {self.smallest_width:g} mm wide. Make it larger or shorten the content.")


@dataclass(frozen=True)
class QrCode:
    modules: tuple  # rows of bools, row 0 at the top, no border
    version: int
    error: str
    module_size: float  # mm
    code_width: float  # mm, modules only, without the quiet zone


def encode(payload: str, code_width: float) -> QrCode:
    """UTF-8 without ECI: phone cameras assume UTF-8, and some stumble on the ECI header."""
    try:
        symbol = segno.make(payload, error=BASE_ERROR, micro=False, encoding="utf-8")
    except segno.DataOverflowError:
        raise ValueError(SHORTEN_CONTENT) from None
    modules = tuple(tuple(bool(cell) for cell in row) for row in symbol.matrix)
    module_size = code_width / len(modules)
    if module_size < MIN_MODULE:
        raise SizeError(len(modules))
    return QrCode(modules=modules, version=int(symbol.version), error=symbol.error.upper(), module_size=module_size, code_width=code_width)


def dark_squares(code: QrCode) -> tuple:
    """One rectangle per horizontal run of dark modules, in mm, y up, the code's bottom-left at the origin."""
    size, count = code.module_size, len(code.modules)
    squares = []
    for row_index, row in enumerate(code.modules):
        top = (count - row_index) * size
        bottom = top - size
        column = 0
        while column < count:
            if not row[column]:
                column += 1
                continue
            start = column
            while column < count and row[column]:
                column += 1
            left, right = start * size, column * size
            squares.append(((left, bottom), (right, bottom), (right, top), (left, top)))
    return tuple(squares)
