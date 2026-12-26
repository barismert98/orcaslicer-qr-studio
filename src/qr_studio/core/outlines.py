"""The coaster's disc outline, in mm. Square plates and keychains use the shared keyring module."""
from __future__ import annotations

import math
from dataclasses import dataclass

import manifold3d

CIRCLE_SEGMENTS = 48

Polygon = tuple


@dataclass(frozen=True)
class Outline:
    plate: tuple  # even-odd loops: the outer edge and every hole
    edge: tuple  # the outer edge alone


def area(polygons, fill_rule_even_odd: bool = True) -> float:
    rule = manifold3d.FillRule.EvenOdd if fill_rule_even_odd else manifold3d.FillRule.NonZero
    return manifold3d.CrossSection([list(polygon) for polygon in polygons], rule).area()


def disc_outline(radius: float, center: tuple) -> Outline:
    disc = (circle(*center, radius),)
    return Outline(plate=disc, edge=disc)


def circle(cx: float, cy: float, radius: float) -> Polygon:
    return tuple((cx + radius * math.cos(2 * math.pi * i / CIRCLE_SEGMENTS), cy + radius * math.sin(2 * math.pi * i / CIRCLE_SEGMENTS))
                 for i in range(CIRCLE_SEGMENTS))
