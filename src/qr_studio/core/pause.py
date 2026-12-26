"""Where a one-filament print pauses for the filament swap."""
from __future__ import annotations

LAYER_HEIGHT = 0.2
LAYER_TOLERANCE = 1e-6


def pause_layer(base_top: float, first_layer: float, layer_height: float = LAYER_HEIGHT) -> tuple:
    """(layer number counted from 1 as OrcaSlicer's slider shows it, that layer's top Z).

    The pause goes before the first layer whose top is above the base, so that layer is the first
    one printed in the code's color.
    """
    number, top = 1, first_layer
    while top <= base_top + LAYER_TOLERANCE:
        number += 1
        top = first_layer + (number - 1) * layer_height
    return number, top
