"""A 3MF holding one object: a plate part and, unless one filament prints it all, a code part, each on its own filament.

Adapted from Song Keychain. It holds no project settings, so OrcaSlicer keeps the
current presets and takes only the geometry, the part filaments and the object's own options.
`app_version` must be the running version: an older tag makes OrcaSlicer warn about old files.
"""
from __future__ import annotations

import io
import zipfile
from xml.sax.saxutils import quoteattr

from .solids import Built

HEADER = '<?xml version="1.0" encoding="UTF-8"?>\n'
NAMESPACES = (
    'unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
    'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
    'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
)
OBJECTS_PATH = "/3D/Objects/qr_studio.model"
MODEL_TYPE = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
PART_NAMES = ("Plate", "Code")
OBJECT_NAME = "QR Studio"  # never the content: a Wi-Fi password must not show up in the object list
PLATE_MESH_ID, CODE_MESH_ID, ROOT_ID = 1, 2, 3
IDENTITY = "1 0 0 0 1 0 0 0 1"


def _uuid(number: int) -> str:
    return f"{number:08x}-5a1e-4c0d-9e11-6b2f0c0de5a1"


def _mesh_object(object_id: int, mesh: MeshData) -> str:
    points = "".join(f'<vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>' for x, y, z in mesh.vertices.tolist())
    cells = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in mesh.triangles.tolist())
    return f'<object id="{object_id}" p:UUID="{_uuid(object_id)}" type="model"><mesh><vertices>{points}</vertices><triangles>{cells}</triangles></mesh></object>'


def _mesh_ids(parts: Built) -> tuple:
    return (PLATE_MESH_ID,) if parts.code is None else (PLATE_MESH_ID, CODE_MESH_ID)


def _root_model(mesh_ids: tuple, position: tuple, app_version: str) -> str:
    components = "".join(
        f'<component p:path="{OBJECTS_PATH}" objectid="{mesh_id}" p:UUID="{_uuid(10 + mesh_id)}" transform="{IDENTITY} 0 0 0"/>'
        for mesh_id in mesh_ids
    )
    return (
        f"{HEADER}<model {NAMESPACES}>"
        '<metadata name="Application">BambuStudio-02.08.01.55</metadata>'
        f'<metadata name="OrcaSlicer">{app_version}</metadata>'
        '<metadata name="BambuStudio:3mfVersion">1</metadata>'
        f'<resources><object id="{ROOT_ID}" p:UUID="{_uuid(ROOT_ID)}" type="model"><components>{components}</components></object></resources>'
        f'<build p:UUID="{_uuid(20)}"><item objectid="{ROOT_ID}" p:UUID="{_uuid(21)}" '
        f'transform="{IDENTITY} {position[0]:.3f} {position[1]:.3f} 0" printable="1"/></build></model>\n'
    )


def _model_settings(mesh_ids: tuple, object_name: str, filaments: tuple, object_settings: dict) -> str:
    options = "".join(f'<metadata key="{key}" value={quoteattr(value)}/>' for key, value in object_settings.items())
    parts = "".join(
        f'<part id="{mesh_id}" subtype="normal_part"><metadata key="name" value="{name}"/><metadata key="extruder" value="{filament}"/></part>'
        for mesh_id, name, filament in zip(mesh_ids, PART_NAMES, filaments)
    )
    return (
        f'{HEADER}<config><object id="{ROOT_ID}"><metadata key="name" value={quoteattr(object_name)}/>'
        f'<metadata key="extruder" value="{filaments[0]}"/>{options}{parts}</object></config>\n'
    )


def _relationships(target: str) -> str:
    return (
        f'{HEADER}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Target="{target}" Id="rel-1" Type="{MODEL_TYPE}"/></Relationships>\n'
    )


def qr_3mf(parts: Built, filaments: tuple, object_settings: dict, position: tuple, app_version: str) -> bytes:
    mesh_ids = _mesh_ids(parts)
    objects = _mesh_object(PLATE_MESH_ID, parts.plate) + ("" if parts.code is None else _mesh_object(CODE_MESH_ID, parts.code))
    meshes = f"{HEADER}<model {NAMESPACES}><metadata name=\"BambuStudio:3mfVersion\">1</metadata><resources>{objects}</resources><build/></model>\n"
    files = {
        "[Content_Types].xml": (
            f'{HEADER}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>\n'
        ),
        "_rels/.rels": _relationships("/3D/3dmodel.model"),
        "3D/3dmodel.model": _root_model(mesh_ids, position, app_version),
        "3D/_rels/3dmodel.model.rels": _relationships(OBJECTS_PATH),
        OBJECTS_PATH[1:]: meshes,
        "Metadata/model_settings.config": _model_settings(mesh_ids, OBJECT_NAME, filaments, object_settings),
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return buffer.getvalue()
