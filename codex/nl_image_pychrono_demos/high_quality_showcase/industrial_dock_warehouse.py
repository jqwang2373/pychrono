from __future__ import annotations

import argparse
import json
import math
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path

import numpy as np
import pychrono.core as chrono
import pychrono.irrlicht as chronoirr


ROOT = Path(__file__).resolve().parents[1] / "assets"
OBJ_MANIFEST = ROOT / "curated" / "high_quality" / "polyhaven_obj" / "manifest.json"
GO2_XML = Path(__file__).resolve().parents[3] / "external" / "mujoco_menagerie" / "unitree_go2" / "go2.xml"


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def q_yaw(yaw: float) -> chrono.ChQuaterniond:
    return chrono.QuatFromAngleY(float(yaw))


def floats(value: str | None, n: int, default: tuple[float, ...]) -> np.ndarray:
    if not value:
        return np.array(default, dtype=np.float64)
    parsed = [float(x) for x in value.split()]
    if len(parsed) != n:
        raise ValueError(f"expected {n} floats, got {value!r}")
    return np.array(parsed, dtype=np.float64)


def quat_wxyz_to_matrix(q: np.ndarray) -> np.ndarray:
    w, x, y, z = q
    norm = math.sqrt(w * w + x * x + y * y + z * z)
    if norm == 0:
        return np.eye(3)
    w, x, y, z = w / norm, x / norm, y / norm, z / norm
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ],
        dtype=np.float64,
    )


def matrix_to_quat_wxyz(m: np.ndarray) -> tuple[float, float, float, float]:
    tr = float(np.trace(m))
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        w = 0.25 * s
        x = (m[2, 1] - m[1, 2]) / s
        y = (m[0, 2] - m[2, 0]) / s
        z = (m[1, 0] - m[0, 1]) / s
    else:
        idx = int(np.argmax([m[0, 0], m[1, 1], m[2, 2]]))
        if idx == 0:
            s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
            w = (m[2, 1] - m[1, 2]) / s
            x = 0.25 * s
            y = (m[0, 1] + m[1, 0]) / s
            z = (m[0, 2] + m[2, 0]) / s
        elif idx == 1:
            s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
            w = (m[0, 2] - m[2, 0]) / s
            x = (m[0, 1] + m[1, 0]) / s
            y = 0.25 * s
            z = (m[1, 2] + m[2, 1]) / s
        else:
            s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
            w = (m[1, 0] - m[0, 1]) / s
            x = (m[0, 2] + m[2, 0]) / s
            y = (m[1, 2] + m[2, 1]) / s
            z = 0.25 * s
    return (w, x, y, z)


def axis_angle_matrix(axis: np.ndarray, angle: float) -> np.ndarray:
    norm = float(np.linalg.norm(axis))
    if norm == 0:
        return np.eye(3)
    x, y, z = axis / norm
    c = math.cos(angle)
    s = math.sin(angle)
    c1 = 1.0 - c
    return np.array(
        [
            [c + x * x * c1, x * y * c1 - z * s, x * z * c1 + y * s],
            [y * x * c1 + z * s, c + y * y * c1, y * z * c1 - x * s],
            [z * x * c1 - y * s, z * y * c1 + x * s, c + z * z * c1],
        ],
        dtype=np.float64,
    )


GO2_HOME_JOINTS = {
    "FL_hip_joint": 0.0,
    "FL_thigh_joint": 0.9,
    "FL_calf_joint": -1.8,
    "FR_hip_joint": 0.0,
    "FR_thigh_joint": 0.9,
    "FR_calf_joint": -1.8,
    "RL_hip_joint": 0.0,
    "RL_thigh_joint": 0.9,
    "RL_calf_joint": -1.8,
    "RR_hip_joint": 0.0,
    "RR_thigh_joint": 0.9,
    "RR_calf_joint": -1.8,
}


@lru_cache(maxsize=None)
def obj_manifest() -> dict:
    return json.loads(OBJ_MANIFEST.read_text(encoding="utf-8"))["assets"]


@lru_cache(maxsize=None)
def asset_obj(asset: str) -> Path:
    return ROOT / obj_manifest()[asset]["obj"]


@lru_cache(maxsize=None)
def asset_bbox(asset: str) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    obj = asset_obj(asset)
    mins = [math.inf, math.inf, math.inf]
    maxs = [-math.inf, -math.inf, -math.inf]
    with obj.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.startswith("v "):
                continue
            x, y, z = (float(v) for v in line.split()[1:4])
            vals = (x, y, z)
            for i, value in enumerate(vals):
                mins[i] = min(mins[i], value)
                maxs[i] = max(maxs[i], value)
    return tuple(mins), tuple(maxs)


def asset_dims_center(asset: str, scale: float) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    mn, mx = asset_bbox(asset)
    dims = tuple((mx[i] - mn[i]) * scale for i in range(3))
    center = tuple((mn[i] + mx[i]) * 0.5 * scale for i in range(3))
    return dims, center


def diffuse_texture(asset: str) -> Path | None:
    tex_dir = asset_obj(asset).parent / "textures"
    if not tex_dir.exists():
        return None
    textures = sorted(tex_dir.glob("*_diff_1k.jpg"))
    return textures[0] if textures else None


def mesh_shape(asset: str, scale: float) -> chrono.ChVisualShapeModelFile:
    shape = chrono.ChVisualShapeModelFile()
    shape.SetFilename(str(asset_obj(asset)))
    shape.SetScale(vec(scale, scale, scale))
    texture = diffuse_texture(asset)
    if texture:
        shape.SetTexture(str(texture))
    shape.SetColor(chrono.ChColor(1.0, 1.0, 1.0))
    return shape


def add_asset(
    system: chrono.ChSystemNSC,
    asset: str,
    center: tuple[float, float, float],
    *,
    scale: float = 1.0,
    yaw: float = 0.0,
    fixed: bool = True,
    collision: bool = False,
    density: float = 350.0,
    material: chrono.ChContactMaterialNSC | None = None,
) -> chrono.ChBody:
    dims, bbox_center = asset_dims_center(asset, scale)
    local_offset = vec(-bbox_center[0], -bbox_center[1], -bbox_center[2])
    if collision:
        mat = material or chrono.ChContactMaterialNSC()
        body = chrono.ChBodyEasyBox(max(dims[0], 0.02), max(dims[1], 0.02), max(dims[2], 0.02), density, False, True, mat)
    else:
        body = chrono.ChBody()
        body.EnableCollision(False)
        body.SetMass(1.0)
        body.SetInertiaXX(vec(1, 1, 1))
    body.SetName(asset)
    body.SetFixed(fixed)
    body.SetPos(vec(*center))
    body.SetRot(q_yaw(yaw))
    body.AddVisualShape(mesh_shape(asset, scale), chrono.ChFramed(local_offset, chrono.QUNIT))
    system.AddBody(body)
    return body


def add_mesh_visual_body(
    system: chrono.ChSystemNSC,
    mesh_path: Path,
    pos: np.ndarray,
    rot: np.ndarray,
    color: tuple[float, float, float],
    name: str,
    scale: float = 1.0,
) -> None:
    shape = chrono.ChVisualShapeModelFile()
    shape.SetFilename(str(mesh_path))
    shape.SetScale(vec(scale, scale, scale))
    shape.SetColor(chrono.ChColor(*color))
    q = matrix_to_quat_wxyz(rot)
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(pos[0], pos[1], pos[2]))
    body.SetRot(chrono.ChQuaterniond(q[0], q[1], q[2], q[3]))
    body.AddVisualShape(shape)
    system.AddBody(body)


def add_go2_visual(system: chrono.ChSystemNSC, offset: tuple[float, float, float], yaw: float, scale: float = 1.0) -> None:
    if not GO2_XML.exists():
        return
    tree = ET.parse(GO2_XML)
    root = tree.getroot()
    asset_dir = GO2_XML.parent / "assets"
    materials: dict[str, tuple[float, float, float]] = {}
    meshes: dict[str, Path] = {}
    asset = root.find("asset")
    if asset is not None:
        for material in asset.findall("material"):
            rgba = floats(material.get("rgba"), 4, (0.8, 0.8, 0.8, 1.0))
            materials[material.get("name", "material")] = (float(rgba[0]), float(rgba[1]), float(rgba[2]))
        for mesh in asset.findall("mesh"):
            file_name = mesh.get("file")
            if not file_name:
                continue
            name = mesh.get("name") or Path(file_name).stem
            meshes[name] = asset_dir / file_name

    z_up_to_y_up = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], dtype=np.float64)
    cy, sy = math.cos(yaw), math.sin(yaw)
    yaw_rot = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float64)
    base_offset = np.array(offset, dtype=np.float64)

    def walk_body(elem: ET.Element, parent_rot: np.ndarray, parent_pos: np.ndarray) -> None:
        local_pos = floats(elem.get("pos"), 3, (0.0, 0.0, 0.0))
        local_rot = quat_wxyz_to_matrix(floats(elem.get("quat"), 4, (1.0, 0.0, 0.0, 0.0)))
        body_pos = parent_pos + parent_rot @ local_pos
        joint_rot = np.eye(3)
        for joint in elem.findall("joint"):
            angle = GO2_HOME_JOINTS.get(joint.get("name", ""), 0.0)
            if angle == 0.0:
                continue
            if joint.get("axis"):
                axis = floats(joint.get("axis"), 3, (0.0, 1.0, 0.0))
            elif joint.get("class") == "abduction":
                axis = np.array([1.0, 0.0, 0.0], dtype=np.float64)
            else:
                axis = np.array([0.0, 1.0, 0.0], dtype=np.float64)
            joint_rot = joint_rot @ axis_angle_matrix(axis, angle)
        body_rot = parent_rot @ local_rot @ joint_rot
        for geom in elem.findall("geom"):
            mesh_name = geom.get("mesh")
            if not mesh_name or mesh_name not in meshes:
                continue
            geom_pos = floats(geom.get("pos"), 3, (0.0, 0.0, 0.0))
            geom_rot = quat_wxyz_to_matrix(floats(geom.get("quat"), 4, (1.0, 0.0, 0.0, 0.0)))
            world_pos = body_pos + body_rot @ geom_pos
            world_rot = body_rot @ geom_rot
            chrono_pos = yaw_rot @ (z_up_to_y_up @ (world_pos * scale)) + base_offset
            chrono_rot = yaw_rot @ z_up_to_y_up @ world_rot
            color = materials.get(geom.get("material", ""), (0.78, 0.80, 0.82))
            add_mesh_visual_body(system, meshes[mesh_name], chrono_pos, chrono_rot, color, f"go2:{mesh_name}", scale=scale)
        for child in elem.findall("body"):
            walk_body(child, body_rot, body_pos)

    worldbody = root.find("worldbody")
    if worldbody is None:
        return
    for body in worldbody.findall("body"):
        walk_body(body, np.eye(3), np.zeros(3))


def add_floor(system: chrono.ChSystemNSC, material: chrono.ChContactMaterialNSC) -> None:
    floor = chrono.ChBodyEasyBox(18.0, 0.10, 12.0, 1000.0, True, True, material)
    floor.SetFixed(True)
    floor.SetPos(vec(0.0, -0.055, 0.0))
    floor.GetVisualShape(0).SetColor(chrono.ChColor(0.48, 0.50, 0.50))
    texture = ROOT / "curated" / "textures" / "ambientcg" / "Concrete019" / "Concrete019_1K-JPG_Color.jpg"
    if texture.exists():
        floor.GetVisualShape(0).SetTexture(str(texture), 5, 4)
    system.AddBody(floor)


def add_lane_markings(system: chrono.ChSystemNSC) -> None:
    mat = chrono.ChContactMaterialNSC()
    for z in (-2.7, -0.8, 1.1):
        stripe = chrono.ChBodyEasyBox(13.0, 0.012, 0.055, 1000.0, True, False, mat)
        stripe.SetFixed(True)
        stripe.SetPos(vec(-0.7, 0.012, z))
        stripe.GetVisualShape(0).SetColor(chrono.ChColor(0.95, 0.72, 0.12))
        system.AddBody(stripe)


def add_static_box(
    system: chrono.ChSystemNSC,
    size: tuple[float, float, float],
    pos: tuple[float, float, float],
    color: tuple[float, float, float],
    texture: Path | None = None,
    texture_scale: tuple[float, float] = (1.0, 1.0),
) -> chrono.ChBody:
    mat = chrono.ChContactMaterialNSC()
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False, mat)
    body.SetFixed(True)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(chrono.ChColor(*color))
    if texture and texture.exists():
        body.GetVisualShape(0).SetTexture(str(texture), texture_scale[0], texture_scale[1])
    system.AddBody(body)
    return body


def add_warehouse_rack(system: chrono.ChSystemNSC) -> None:
    steel = (0.08, 0.09, 0.10)
    cardboard = (0.58, 0.43, 0.26)
    x0 = -5.55
    z0 = -0.95
    height = 2.65
    for z in [z0, z0 + 1.45, z0 + 2.90]:
        for x in [x0, x0 + 1.75]:
            add_static_box(system, (0.07, height, 0.07), (x, height / 2, z), steel)
        for y in [0.62, 1.45, 2.28]:
            add_static_box(system, (1.90, 0.07, 0.08), (x0 + 0.87, y, z), steel)
    for level, y in enumerate([0.88, 1.70, 2.52]):
        for i, z in enumerate([z0 + 0.45, z0 + 1.55, z0 + 2.35]):
            add_static_box(system, (0.68, 0.44, 0.52), (x0 + 0.55 + 0.22 * (i % 2), y, z), cardboard)
            add_static_box(system, (0.58, 0.36, 0.46), (x0 + 1.25 - 0.16 * (level % 2), y + 0.02, z + 0.22), cardboard)


def add_loading_bay(system: chrono.ChSystemNSC) -> None:
    brick = ROOT / "curated" / "high_quality" / "polyhaven_obj" / "modular_factory_facade" / "textures" / "modular_factory_facade_brick_diff_1k.jpg"
    garage = ROOT / "curated" / "high_quality" / "polyhaven_obj" / "modular_factory_facade" / "textures" / "modular_factory_facade_garage_diff_1k.jpg"
    metal = ROOT / "curated" / "textures" / "ambientcg" / "Metal032" / "Metal032_1K-JPG_Color.jpg"
    add_static_box(system, (12.4, 3.55, 0.10), (-0.45, 1.78, 5.08), (0.45, 0.33, 0.25), brick, (4.0, 1.6))
    add_static_box(system, (12.8, 0.18, 0.92), (-0.45, 3.62, 4.74), (0.18, 0.19, 0.20), metal, (4.0, 1.0))
    add_static_box(system, (3.2, 0.18, 1.3), (-0.25, 0.09, 2.65), (0.28, 0.29, 0.30))
    add_static_box(system, (3.35, 0.08, 0.18), (-0.25, 0.26, 1.95), (0.12, 0.13, 0.14), metal, (2.0, 1.0))
    for x in [-2.45, -0.45, 1.55]:
        add_static_box(system, (1.45, 1.95, 0.08), (x, 1.05, 5.00), (0.35, 0.25, 0.18), garage, (1.0, 1.2))
    for x in [-1.4, -0.4, 0.6]:
        add_static_box(system, (0.72, 0.32, 0.62), (x, 0.43, 2.48), (0.60, 0.43, 0.24))


def build_scene() -> chrono.ChSystemNSC:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    system.SetNumThreads(2)

    contact = chrono.ChContactMaterialNSC()
    contact.SetFriction(0.62)
    contact.SetRestitution(0.08)
    add_floor(system, contact)
    add_lane_markings(system)
    add_warehouse_rack(system)
    add_loading_bay(system)

    # High-quality industrial props sit on a simple, clean warehouse shell.
    add_asset(system, "street_lamp_01", (-6.0, 1.94, 1.6), scale=1.0, yaw=0.2)
    add_asset(system, "street_lamp_01", (6.3, 1.94, -1.2), scale=1.0, yaw=-0.4)
    add_asset(system, "modular_industrial_pipes_01", (4.85, 0.78, 2.25), scale=0.80, yaw=math.pi / 2)
    add_asset(system, "hand_truck", (-2.60, 0.70, -1.85), scale=1.0, yaw=-0.55)
    add_go2_visual(system, (1.35, 0.04, -2.45), yaw=-0.35, scale=2.0)

    for i, x in enumerate([-5.35, -3.75, 3.25, 4.85]):
        add_asset(system, "concrete_road_barrier", (x, 0.42, -3.55 + 0.18 * (i % 2)), scale=1.0, yaw=0.04 * (-1) ** i)

    add_asset(system, "old_military_crate", (-0.6, 0.16, -2.55), scale=1.0, yaw=0.28, fixed=False, collision=True, density=180.0, material=contact)
    add_asset(system, "old_military_crate", (0.75, 0.16, -2.15), scale=0.82, yaw=-0.18, fixed=False, collision=True, density=180.0, material=contact)
    add_asset(system, "plastic_crate_01", (-1.25, 0.31, -1.92), scale=2.35, yaw=0.22)
    add_asset(system, "plastic_crate_01", (-0.38, 0.31, -1.48), scale=2.35, yaw=-0.42)
    add_asset(system, "plastic_crate_01", (0.52, 0.31, -1.92), scale=2.35, yaw=0.76)

    # Dynamic proxy bodies carry high-quality visual meshes while Chrono handles simple rigid-body contacts.
    crate_specs = [
        (-0.35, 1.45, -1.05, 1.45, 0.18),
        (0.28, 1.95, -0.84, 1.45, -0.32),
        (0.88, 2.35, -1.18, 1.45, 0.46),
        (1.42, 2.90, -0.92, 1.45, -0.64),
    ]
    for x, y, z, scale, yaw in crate_specs:
        body = add_asset(system, "plastic_crate_01", (x, y, z), scale=scale, yaw=yaw, fixed=False, collision=True, density=210.0, material=contact)
        body.SetPosDt(vec(-0.15 + 0.08 * y, 0.0, 0.04))

    for x, z, yaw in [(-1.45, -0.62, 0.18), (1.85, -0.38, -0.45), (2.28, -0.95, 0.22)]:
        add_asset(system, "metal_jerrycan_green", (x, 0.25, z), scale=1.0, yaw=yaw, fixed=False, collision=True, density=420.0, material=contact)

    return system


def run(duration: float, warmup: float, step: float) -> int:
    system = build_scene()
    for _ in range(max(0, int(warmup / step))):
        system.DoStepDynamics(step)

    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1440, 900)
    vis.SetWindowTitle("Chrono Agentic HQ Demo: industrial dock warehouse")
    vis.Initialize()
    vis.AddLogo(chrono.GetChronoDataFile("logo_pychrono_alpha.png"))
    vis.AddSkyBox()
    vis.AddCamera(vec(3.75, 2.05, -4.45), vec(0.20, 0.62, -1.55))
    vis.AddTypicalLights()

    stop_time = system.GetChTime() + duration
    while vis.Run() and system.GetChTime() < stop_time:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=1.8)
    parser.add_argument("--warmup", type=float, default=1.4)
    parser.add_argument("--step", type=float, default=2e-3)
    args = parser.parse_args()
    return run(args.duration, args.warmup, args.step)


if __name__ == "__main__":
    raise SystemExit(main())
