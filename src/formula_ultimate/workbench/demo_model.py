"""Build the deterministic low-poly demo vehicle glTF model.

Usage: ``python -m formula_ultimate.workbench.demo_model --output PATH``.
"""

from __future__ import annotations

import argparse
import json
import math
import struct
from pathlib import Path
from typing import Iterable


MeshData = tuple[str, list[float], list[float], list[int], int]


def _normal(a, b, c):
    """Return the unit normal of the counter-clockwise triangle ``a, b, c``."""
    ab = tuple(b[index] - a[index] for index in range(3))
    ac = tuple(c[index] - a[index] for index in range(3))
    cross = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(value * value for value in cross))
    return tuple(value / length for value in cross)


def _box(name: str, corners: list[tuple[float, float, float]], material: int) -> MeshData:
    """Build a closed box from corners indexed as ``ix + 2*iz + 4*iy``.

    Bit 0 selects x, bit 1 selects z, and bit 2 selects y. Every face loop
    is counter-clockwise when seen from outside.
    """
    faces = (
        (0, 1, 3, 2),
        (4, 6, 7, 5),
        (0, 2, 6, 4),
        (1, 5, 7, 3),
        (0, 4, 5, 1),
        (2, 3, 7, 6),
    )
    positions: list[float] = []
    normals: list[float] = []
    indices: list[int] = []
    for face in faces:
        points = [corners[index] for index in face]
        face_normal = _normal(points[0], points[1], points[2])
        start = len(positions) // 3
        for point in points:
            positions.extend(point)
            normals.extend(face_normal)
        indices.extend((start, start + 1, start + 2, start, start + 2, start + 3))
    return name, positions, normals, indices, material


def _cylinder(
    name: str,
    cx: float,
    cy: float,
    cz: float,
    radius: float,
    width: float,
    material: int,
) -> MeshData:
    """Build a closed, flat-shaded cylinder whose axis is X."""
    positions: list[float] = []
    normals: list[float] = []
    indices: list[int] = []
    segments = 16

    def add_triangle(points) -> None:
        start = len(positions) // 3
        face_normal = _normal(*points)
        for point in points:
            positions.extend(point)
            normals.extend(face_normal)
        indices.extend((start, start + 1, start + 2))

    for segment in range(segments):
        angle_a = 2.0 * math.pi * segment / segments
        angle_b = 2.0 * math.pi * (segment + 1) / segments
        ring_a = (cy + radius * math.cos(angle_a), cz + radius * math.sin(angle_a))
        ring_b = (cy + radius * math.cos(angle_b), cz + radius * math.sin(angle_b))
        left_a = (cx - width / 2.0, ring_a[0], ring_a[1])
        left_b = (cx - width / 2.0, ring_b[0], ring_b[1])
        right_a = (cx + width / 2.0, ring_a[0], ring_a[1])
        right_b = (cx + width / 2.0, ring_b[0], ring_b[1])
        add_triangle((left_a, left_b, right_b))
        add_triangle((left_a, right_b, right_a))
        add_triangle(((cx - width / 2.0, cy, cz), left_b, left_a))
        add_triangle(((cx + width / 2.0, cy, cz), right_a, right_b))
    return name, positions, normals, indices, material


def _mesh_data() -> list[MeshData]:
    """Return all deterministic demo vehicle parts."""
    return [
        _box("chassis", [
            (-0.75, 0.28, -1.9), (0.75, 0.28, -1.9),
            (-0.75, 0.28, 1.9), (0.75, 0.28, 1.9),
            (-0.75, 0.62, -1.9), (0.75, 0.62, -1.9),
            (-0.75, 0.62, 1.9), (0.75, 0.62, 1.9)], 0),
        _box("nose", [
            (-0.65, 0.32, 1.0), (0.65, 0.32, 1.0),
            (-0.35, 0.32, 2.5), (0.35, 0.32, 2.5),
            (-0.65, 0.48, 1.0), (0.65, 0.48, 1.0),
            (-0.35, 0.48, 2.5), (0.35, 0.48, 2.5)], 0),
        _box("cockpit", [
            (-0.48, 0.58, -0.45), (0.48, 0.58, -0.45),
            (-0.40, 0.58, 0.55), (0.40, 0.58, 0.55),
            (-0.48, 0.98, -0.45), (0.48, 0.98, -0.45),
            (-0.40, 0.98, 0.55), (0.40, 0.98, 0.55)], 0),
        _box("front_wing", [
            (-0.95, 0.18, 2.15), (0.95, 0.18, 2.15),
            (-0.95, 0.23, 2.5), (0.95, 0.23, 2.5),
            (-0.95, 0.22, 2.15), (0.95, 0.22, 2.15),
            (-0.95, 0.27, 2.5), (0.95, 0.27, 2.5)], 0),
        _box("rear_wing", [
            (-0.9, 0.85, -2.0), (0.9, 0.85, -2.0),
            (-0.9, 0.9, -1.65), (0.9, 0.9, -1.65),
            (-0.9, 1.15, -2.0), (0.9, 1.15, -2.0),
            (-0.9, 1.2, -1.65), (0.9, 1.2, -1.65)], 0),
        _cylinder("wheel_front_left", -0.86, 0.33, 1.35, 0.33, 0.35, 1),
        _cylinder("wheel_front_right", 0.86, 0.33, 1.35, 0.33, 0.35, 1),
        _cylinder("wheel_rear_left", -0.86, 0.33, -1.25, 0.33, 0.35, 1),
        _cylinder("wheel_rear_right", 0.86, 0.33, -1.25, 0.33, 0.35, 1),
    ]


def build_demo_vehicle_glb() -> bytes:
    """Build the deterministic binary glTF 2.0 demo vehicle."""
    blob = bytearray()
    buffer_views: list[dict] = []
    accessors: list[dict] = []
    gltf_meshes: list[dict] = []
    nodes: list[dict] = []
    for name, positions, normals, indices, material in _mesh_data():
        while len(blob) % 4:
            blob.append(0)
        position_offset = len(blob)
        blob.extend(struct.pack(f"<{len(positions)}f", *positions))
        stored_positions = struct.unpack(
            f"<{len(positions)}f", struct.pack(f"<{len(positions)}f", *positions)
        )
        buffer_views.append({"buffer": 0, "byteOffset": position_offset,
                             "byteLength": len(positions) * 4, "target": 34962})
        position_view = len(buffer_views) - 1
        normal_offset = len(blob)
        blob.extend(struct.pack(f"<{len(normals)}f", *normals))
        buffer_views.append({"buffer": 0, "byteOffset": normal_offset,
                             "byteLength": len(normals) * 4, "target": 34962})
        normal_view = len(buffer_views) - 1
        while len(blob) % 4:
            blob.append(0)
        index_offset = len(blob)
        blob.extend(struct.pack(f"<{len(indices)}H", *indices))
        buffer_views.append({"buffer": 0, "byteOffset": index_offset,
                             "byteLength": len(indices) * 2, "target": 34963})
        index_view = len(buffer_views) - 1
        count = len(positions) // 3
        position_min = [min(stored_positions[index::3]) for index in range(3)]
        position_max = [max(stored_positions[index::3]) for index in range(3)]
        accessors.extend([
            {"bufferView": position_view, "componentType": 5126, "count": count,
             "type": "VEC3", "min": position_min, "max": position_max},
            {"bufferView": normal_view, "componentType": 5126, "count": count, "type": "VEC3"},
            {"bufferView": index_view, "componentType": 5123, "count": len(indices),
             "type": "SCALAR", "min": [min(indices)], "max": [max(indices)]},
        ])
        base = len(accessors) - 3
        gltf_meshes.append({"name": name, "primitives": [{
            "attributes": {"POSITION": base, "NORMAL": base + 1},
            "indices": base + 2, "material": material,
        }]})
        nodes.append({"name": name, "mesh": len(gltf_meshes) - 1})

    document = {
        "asset": {"version": "2.0", "generator": "formula_ultimate.workbench.demo_model"},
        "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))},], "nodes": nodes,
        "meshes": gltf_meshes,
        "materials": [
            {"pbrMetallicRoughness": {"baseColorFactor": [0.80, 0.12, 0.10, 1.0]}},
            {"pbrMetallicRoughness": {"baseColorFactor": [0.05, 0.05, 0.05, 1.0]}},
        ],
        "accessors": accessors, "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(blob)}],
    }
    json_chunk = json.dumps(document, sort_keys=True, separators=(",", ":")).encode("utf-8")
    json_chunk += b" " * (-len(json_chunk) % 4)
    body = struct.pack("<II", len(json_chunk), 0x4E4F534A) + json_chunk
    body += struct.pack("<II", len(blob), 0x004E4942) + blob
    return struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body


def main(argv: Iterable[str] | None = None) -> None:
    """Write the demo GLB to ``--output`` and print its path and size."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="artifacts/demo_vehicle.glb")
    args = parser.parse_args(argv)
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = build_demo_vehicle_glb()
    path.write_bytes(data)
    print(f"{path} {len(data)} bytes")


if __name__ == "__main__":
    main()
