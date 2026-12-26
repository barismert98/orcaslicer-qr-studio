"""The printable parts as closed meshes in mm, and the code's face as the scan check sees it."""
from __future__ import annotations

from dataclasses import dataclass

import manifold3d
import numpy as np

from .layout import COLOR_DEPTH, FACE_DOWN, RAISED, Arrangement, Design

FLIP_ABOUT_X = (180.0, 0.0, 0.0)  # turns the code face down without mirroring it
MODEL_ERROR = "The model could not be made. Try a slightly different size."


class ModelError(ValueError):
    pass


@dataclass(frozen=True)
class MeshData:
    vertices: np.ndarray  # float64 (N, 3)
    triangles: np.ndarray  # int (M, 3)


@dataclass(frozen=True)
class Built:
    plate: MeshData
    code: MeshData | None  # None for one filament, where everything is one body
    face_plate: tuple  # the part seen from the code's side: loops of the light ground
    face_code: tuple  # loops of the dark code, sliced through its color layers


def _section(polygons, fill_rule) -> manifold3d.CrossSection:
    return manifold3d.CrossSection([list(polygon) for polygon in polygons], fill_rule)


def code_region(arrangement: Arrangement) -> manifold3d.CrossSection:
    """Module runs touch along their edges, so they are merged by winding; letters keep their counters."""
    squares = _section(arrangement.code, manifold3d.FillRule.NonZero)
    if not arrangement.caption:
        return squares
    return squares + _section(arrangement.caption, manifold3d.FillRule.EvenOdd)


def build_parts(design: Design, arrangement: Arrangement) -> Built:
    """Thickness is always the total height. Inlay keeps a flat top; raised modules stand on a thinner base."""
    outline = _section(arrangement.plate, manifold3d.FillRule.EvenOdd)
    code = manifold3d.Manifold.extrude(code_region(arrangement), COLOR_DEPTH).translate((0.0, 0.0, design.thickness - COLOR_DEPTH))
    if design.style == RAISED:
        plate = manifold3d.Manifold.extrude(outline, design.thickness - COLOR_DEPTH)
    else:
        plate = manifold3d.Manifold.extrude(outline, design.thickness) - code
    face_plate = _loops((plate + code).project())
    face_code = _loops(code.slice(design.thickness - COLOR_DEPTH / 2))
    if design.single_filament:
        plate, code = plate + code, manifold3d.Manifold()
    if design.face == FACE_DOWN:
        plate, code = plate.rotate(FLIP_ABOUT_X), code.rotate(FLIP_ABOUT_X)
    plate, code = _centered(plate, code)
    return Built(
        plate=_mesh_data(plate),
        code=None if design.single_filament else _mesh_data(code),
        face_plate=face_plate,
        face_code=face_code,
    )


def _loops(cross_section: manifold3d.CrossSection) -> tuple:
    return tuple(tuple((float(x), float(y)) for x, y in loop) for loop in cross_section.to_polygons())


def _centered(plate: manifold3d.Manifold, code: manifold3d.Manifold) -> tuple:
    low_x, low_y, low_z, high_x, high_y, _ = (plate + code).bounding_box()
    shift = (-(low_x + high_x) / 2, -(low_y + high_y) / 2, -low_z)
    return plate.translate(shift), code.translate(shift)


def _mesh_data(part: manifold3d.Manifold) -> MeshData:
    if part.status() != manifold3d.Error.NoError or part.is_empty() or part.volume() <= 0:
        raise ModelError(MODEL_ERROR)
    mesh = part.to_mesh64()
    return MeshData(vertices=np.asarray(mesh.vert_properties, dtype=np.float64)[:, :3], triangles=np.asarray(mesh.tri_verts, dtype=np.int64))
