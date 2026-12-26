"""Process options the object carries, so the user's presets stay as they are."""
from __future__ import annotations

from .layout import COLOR_DEPTH, LAYER_HEIGHT, Design

WALL_LOOPS = 2


def per_object(design: Design) -> dict:
    """Layer boundaries must meet the color depth, and the top shells must fill it."""
    return {
        "layer_height": f"{LAYER_HEIGHT:g}",
        "wall_generator": "arachne",
        "wall_loops": str(WALL_LOOPS),
        "top_shell_layers": str(round(COLOR_DEPTH / LAYER_HEIGHT)),
        "top_surface_pattern": "monotonic",
    }
