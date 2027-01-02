"""Where a one-filament print pauses for the filament swap."""
from __future__ import annotations

LAYER_HEIGHT = 0.2
LAYER_TOLERANCE = 1e-6


def pause_layer(base_top: float, first_layer: float, layer_height: float = LAYER_HEIGHT) -> tuple:
    """(layer number counted from 1 as OrcaSlicer's slider shows it, that layer's top Z).

    OrcaSlicer cuts the model at the middle of each layer, so the first layer of the code is the
    first one whose middle is above the base. A layer cut right at the boundary counts as plate:
    a light layer under the code does no harm, a dark one over the whole plate would hide it.
    """
    number, bottom, top = 1, 0.0, first_layer
    while (bottom + top) / 2 <= base_top + LAYER_TOLERANCE:
        number, bottom = number + 1, top
        top = first_layer + (number - 1) * layer_height
    return number, top
