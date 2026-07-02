from __future__ import annotations

import json
import re
import shutil
import struct
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "curated" / "high_quality" / "polyhaven"
OUT = ROOT / "curated" / "high_quality" / "polyhaven_obj"
MANIFEST = SRC / "manifest.json"

COMPONENT_DTYPES = {
    5120: ("b", np.int8),
    5121: ("B", np.uint8),
    5122: ("h", np.int16),
    5123: ("H", np.uint16),
    5125: ("I", np.uint32),
    5126: ("f", np.float32),
}
TYPE_COUNTS = {
    "SCALAR": 1,
    "VEC2": 2,
    "VEC3": 3,
    "VEC4": 4,
    "MAT4": 16,
}


def clean_name(name: str) -> str:
    value = re.sub(r"[^A-Za-z0-9_]+", "_", name.strip())
    return value.strip("_") or "material"


def read_buffer(gltf: dict, gltf_path: Path, index: int = 0) -> bytes:
    uri = gltf["buffers"][index]["uri"]
    if uri.startswith("data:"):
        raise ValueError("embedded base64 buffers are not supported by this lightweight converter")
    return (gltf_path.parent / uri).read_bytes()


def accessor_array(gltf: dict, buffers: list[bytes], accessor_index: int) -> np.ndarray:
    accessor = gltf["accessors"][accessor_index]
    view = gltf["bufferViews"][accessor["bufferView"]]
    _, dtype = COMPONENT_DTYPES[accessor["componentType"]]
    ncomp = TYPE_COUNTS[accessor["type"]]
    count = accessor["count"]
    byte_offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    stride = view.get("byteStride")
    component_size = np.dtype(dtype).itemsize
    item_size = component_size * ncomp
    raw = buffers[view.get("buffer", 0)]

    if stride and stride != item_size:
        out = np.empty((count, ncomp), dtype=dtype)
        for i in range(count):
            start = byte_offset + i * stride
            out[i] = np.frombuffer(raw, dtype=dtype, count=ncomp, offset=start)
    else:
        out = np.frombuffer(raw, dtype=dtype, count=count * ncomp, offset=byte_offset).reshape(count, ncomp)
    if accessor["type"] == "SCALAR":
        return out.reshape(count)
    return out


def quat_matrix(q: list[float]) -> np.ndarray:
    x, y, z, w = q
    xx, yy, zz = x * x, y * y, z * z
    xy, xz, yz = x * y, x * z, y * z
    wx, wy, wz = w * x, w * y, w * z
    return np.array(
        [
            [1 - 2 * (yy + zz), 2 * (xy - wz), 2 * (xz + wy), 0],
            [2 * (xy + wz), 1 - 2 * (xx + zz), 2 * (yz - wx), 0],
            [2 * (xz - wy), 2 * (yz + wx), 1 - 2 * (xx + yy), 0],
            [0, 0, 0, 1],
        ],
        dtype=np.float64,
    )


def node_matrix(node: dict) -> np.ndarray:
    if "matrix" in node:
        return np.array(node["matrix"], dtype=np.float64).reshape(4, 4).T
    translation = np.array(node.get("translation", [0, 0, 0]), dtype=np.float64)
    rotation = node.get("rotation", [0, 0, 0, 1])
    scale = np.array(node.get("scale", [1, 1, 1]), dtype=np.float64)
    t = np.eye(4, dtype=np.float64)
    t[:3, 3] = translation
    s = np.diag([scale[0], scale[1], scale[2], 1.0])
    return t @ quat_matrix(rotation) @ s


def scene_nodes(gltf: dict) -> list[int]:
    scene_index = gltf.get("scene", 0)
    return gltf["scenes"][scene_index].get("nodes", [])


def walk_nodes(gltf: dict, node_indices: list[int], parent: np.ndarray):
    for idx in node_indices:
        node = gltf["nodes"][idx]
        transform = parent @ node_matrix(node)
        yield idx, node, transform
        yield from walk_nodes(gltf, node.get("children", []), transform)


def texture_for_material(gltf: dict, gltf_path: Path, material: dict, out_asset_dir: Path) -> str | None:
    pbr = material.get("pbrMetallicRoughness", {})
    tex_ref = pbr.get("baseColorTexture")
    if not tex_ref:
        return None
    texture = gltf["textures"][tex_ref["index"]]
    image = gltf["images"][texture["source"]]
    uri = image.get("uri")
    if not uri or uri.startswith("data:"):
        return None
    src = gltf_path.parent / uri
    if not src.exists():
        return None
    tex_dir = out_asset_dir / "textures"
    tex_dir.mkdir(parents=True, exist_ok=True)
    dest = tex_dir / src.name
    shutil.copy2(src, dest)
    return f"textures/{dest.name}"


def material_table(gltf: dict, gltf_path: Path, out_asset_dir: Path) -> dict[int, dict]:
    table: dict[int, dict] = {}
    for i, material in enumerate(gltf.get("materials", [])):
        name = clean_name(material.get("name", f"material_{i}"))
        color = material.get("pbrMetallicRoughness", {}).get("baseColorFactor", [0.8, 0.8, 0.8, 1.0])
        table[i] = {
            "name": name,
            "kd": color[:3],
            "texture": texture_for_material(gltf, gltf_path, material, out_asset_dir),
        }
    if not table:
        table[0] = {"name": "default", "kd": [0.8, 0.8, 0.8], "texture": None}
    return table


def write_mtl(path: Path, materials: dict[int, dict]) -> None:
    lines: list[str] = []
    for material in materials.values():
        kd = material["kd"]
        lines.extend(
            [
                f"newmtl {material['name']}",
                f"Kd {kd[0]:.6f} {kd[1]:.6f} {kd[2]:.6f}",
                "Ka 0.050000 0.050000 0.050000",
                "Ks 0.150000 0.150000 0.150000",
                "Ns 32.0",
            ]
        )
        if material.get("texture"):
            lines.append(f"map_Kd {material['texture']}")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def transform_points(points: np.ndarray, transform: np.ndarray) -> np.ndarray:
    homog = np.c_[points.astype(np.float64), np.ones(len(points))]
    return (transform @ homog.T).T[:, :3]


def transform_normals(normals: np.ndarray, transform: np.ndarray) -> np.ndarray:
    normal_matrix = np.linalg.inv(transform[:3, :3]).T
    out = (normal_matrix @ normals.astype(np.float64).T).T
    lengths = np.linalg.norm(out, axis=1)
    lengths[lengths == 0] = 1.0
    return out / lengths[:, None]


def write_asset(asset: str, gltf_path: Path) -> dict:
    gltf = json.loads(gltf_path.read_text(encoding="utf-8"))
    buffers = [read_buffer(gltf, gltf_path, i) for i in range(len(gltf.get("buffers", [])))]
    out_asset_dir = OUT / asset
    out_asset_dir.mkdir(parents=True, exist_ok=True)
    mtl_path = out_asset_dir / f"{asset}.mtl"
    obj_path = out_asset_dir / f"{asset}.obj"
    materials = material_table(gltf, gltf_path, out_asset_dir)
    write_mtl(mtl_path, materials)

    lines: list[str] = [f"mtllib {mtl_path.name}", f"o {asset}"]
    vertex_offset = 0
    texcoord_offset = 0
    normal_offset = 0
    primitive_count = 0
    triangle_count = 0

    for _, node, transform in walk_nodes(gltf, scene_nodes(gltf), np.eye(4, dtype=np.float64)):
        if "mesh" not in node:
            continue
        mesh = gltf["meshes"][node["mesh"]]
        for primitive in mesh.get("primitives", []):
            if primitive.get("mode", 4) != 4:
                continue
            attrs = primitive["attributes"]
            positions = transform_points(accessor_array(gltf, buffers, attrs["POSITION"]), transform)
            normals = None
            if "NORMAL" in attrs:
                normals = transform_normals(accessor_array(gltf, buffers, attrs["NORMAL"]), transform)
            texcoords = None
            if "TEXCOORD_0" in attrs:
                texcoords = accessor_array(gltf, buffers, attrs["TEXCOORD_0"])

            lines.append(f"g {clean_name(mesh.get('name', f'mesh_{primitive_count}'))}_{primitive_count}")
            mat_index = primitive.get("material", 0)
            lines.append(f"usemtl {materials.get(mat_index, materials[0])['name']}")
            for p in positions:
                lines.append(f"v {p[0]:.8f} {p[1]:.8f} {p[2]:.8f}")
            if texcoords is not None:
                for uv in texcoords:
                    lines.append(f"vt {uv[0]:.8f} {1.0 - uv[1]:.8f}")
            if normals is not None:
                for n in normals:
                    lines.append(f"vn {n[0]:.8f} {n[1]:.8f} {n[2]:.8f}")

            if "indices" in primitive:
                indices = accessor_array(gltf, buffers, primitive["indices"]).astype(np.int64)
            else:
                indices = np.arange(len(positions), dtype=np.int64)
            indices = indices.reshape((-1, 3))
            for tri in indices:
                face_parts = []
                for raw_idx in tri:
                    i = int(raw_idx)
                    vi = vertex_offset + i + 1
                    ti = texcoord_offset + i + 1 if texcoords is not None and i < len(texcoords) else ""
                    ni = normal_offset + i + 1 if normals is not None and i < len(normals) else ""
                    if ti != "" and ni != "":
                        face_parts.append(f"{vi}/{ti}/{ni}")
                    elif ti != "":
                        face_parts.append(f"{vi}/{ti}")
                    elif ni != "":
                        face_parts.append(f"{vi}//{ni}")
                    else:
                        face_parts.append(str(vi))
                lines.append("f " + " ".join(face_parts))
            vertex_offset += len(positions)
            texcoord_offset += len(texcoords) if texcoords is not None else 0
            normal_offset += len(normals) if normals is not None else 0
            primitive_count += 1
            triangle_count += len(indices)

    obj_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "obj": str(obj_path.relative_to(ROOT)),
        "mtl": str(mtl_path.relative_to(ROOT)),
        "primitive_count": primitive_count,
        "triangle_count": triangle_count,
    }


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    out_manifest = {
        "source_manifest": str(MANIFEST.relative_to(ROOT)),
        "format": "OBJ converted from Poly Haven glTF",
        "assets": {},
    }
    for asset, item in manifest["assets"].items():
        gltf = ROOT / item["files"]["gltf"]
        print(f"converting {asset}")
        out_manifest["assets"][asset] = write_asset(asset, gltf)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "manifest.json"
    path.write_text(json.dumps(out_manifest, indent=2), encoding="utf-8")
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
