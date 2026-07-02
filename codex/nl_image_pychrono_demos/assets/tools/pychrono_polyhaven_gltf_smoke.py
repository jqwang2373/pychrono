from __future__ import annotations

import argparse
import json
from pathlib import Path

import pychrono.core as chrono
import pychrono.irrlicht as chronoirr


ROOT = Path(__file__).resolve().parents[1]
GLTF_MANIFEST = ROOT / "curated" / "high_quality" / "polyhaven" / "manifest.json"
OBJ_MANIFEST = ROOT / "curated" / "high_quality" / "polyhaven_obj" / "manifest.json"


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def add_floor(system: chrono.ChSystemNSC) -> None:
    mat = chrono.ChContactMaterialNSC()
    floor = chrono.ChBodyEasyBox(7.0, 0.08, 5.0, 1000.0, True, False, mat)
    floor.SetFixed(True)
    floor.SetPos(vec(0.0, -0.06, 0.0))
    floor.GetVisualShape(0).SetColor(chrono.ChColor(0.54, 0.56, 0.58))
    texture = ROOT / "curated" / "textures" / "ambientcg" / "Concrete019" / "Concrete019_1K-JPG_Color.jpg"
    if texture.exists():
        floor.GetVisualShape(0).SetTexture(str(texture), 4, 3)
    system.AddBody(floor)


def gltf_asset_paths(asset: str) -> tuple[Path, Path | None]:
    manifest = json.loads(GLTF_MANIFEST.read_text(encoding="utf-8"))
    item = manifest["assets"][asset]
    gltf = ROOT / item["files"]["gltf"]
    diffuse = None
    for rel in item["files"]:
        if rel.endswith("_diff_1k.jpg"):
            diffuse = ROOT / item["files"][rel]
            break
    return gltf, diffuse


def obj_asset_paths(asset: str) -> tuple[Path, Path | None]:
    manifest = json.loads(OBJ_MANIFEST.read_text(encoding="utf-8"))
    item = manifest["assets"][asset]
    obj = ROOT / item["obj"]
    diffuse = None
    tex_dir = obj.parent / "textures"
    if tex_dir.exists():
        textures = sorted(tex_dir.glob("*_diff_1k.jpg"))
        if textures:
            diffuse = textures[0]
    return obj, diffuse


def add_visual_asset(system: chrono.ChSystemNSC, asset: str, mesh_format: str, pos: chrono.ChVector3d, yaw: float = 0.0) -> None:
    mesh_path, diffuse = obj_asset_paths(asset) if mesh_format == "obj" else gltf_asset_paths(asset)
    shape = chrono.ChVisualShapeModelFile()
    shape.SetFilename(str(mesh_path))
    if diffuse and diffuse.exists():
        shape.SetTexture(str(diffuse))
    shape.SetColor(chrono.ChColor(1.0, 1.0, 1.0))

    body = chrono.ChBody()
    body.SetName(asset)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.SetRot(chrono.QuatFromAngleY(yaw))
    body.AddVisualShape(shape)
    system.AddBody(body)


def run(asset: str, mesh_format: str, duration: float) -> int:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    add_floor(system)
    add_visual_asset(system, asset, mesh_format, vec(0, 0, 0), yaw=0.0)

    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1280, 820)
    vis.SetWindowTitle(f"Poly Haven {mesh_format.upper()} smoke: {asset}")
    vis.Initialize()
    vis.AddLogo(chrono.GetChronoDataFile("logo_pychrono_alpha.png"))
    vis.AddSkyBox()
    vis.AddCamera(vec(2.4, 1.8, -3.0), vec(0.0, 0.65, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(1e-3)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--asset", default="hand_truck")
    parser.add_argument("--format", choices=["gltf", "obj"], default="obj")
    parser.add_argument("--duration", type=float, default=8.0)
    args = parser.parse_args()
    return run(args.asset, args.format, args.duration)


if __name__ == "__main__":
    raise SystemExit(main())
