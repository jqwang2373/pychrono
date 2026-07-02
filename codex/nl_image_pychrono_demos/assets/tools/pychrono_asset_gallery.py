from __future__ import annotations

import argparse
from pathlib import Path

import pychrono.core as chrono
import pychrono.irrlicht as chronoirr


ROOT = Path(__file__).resolve().parents[1]

FALLBACK_COLORS = {
    "furniture-kit": (0.58, 0.42, 0.28),
    "food-kit": (0.90, 0.36, 0.16),
    "factory-kit": (0.72, 0.74, 0.78),
    "car-kit": (0.08, 0.32, 0.76),
    "modular-space-kit": (0.28, 0.36, 0.46),
    "pirate-kit": (0.52, 0.32, 0.16),
}

MODEL_COLORS = {
    "kitchenFridgeLarge": (0.86, 0.94, 0.96),
    "kitchenStove": (0.16, 0.18, 0.20),
    "kitchenCabinet": (0.55, 0.34, 0.18),
    "kitchenMicrowave": (0.48, 0.52, 0.56),
    "table": (0.55, 0.34, 0.18),
    "chair": (0.08, 0.48, 0.70),
    "toaster": (0.78, 0.80, 0.78),
    "apple": (0.86, 0.05, 0.04),
    "banana": (0.95, 0.76, 0.10),
    "bread": (0.70, 0.42, 0.16),
    "carton": (0.82, 0.62, 0.34),
    "donut": (0.56, 0.28, 0.12),
    "conveyor-long": (0.12, 0.16, 0.18),
    "conveyor-corner": (0.12, 0.16, 0.18),
    "crane": (0.95, 0.70, 0.08),
    "crane-magnet": (0.08, 0.08, 0.08),
    "machine": (0.22, 0.58, 0.66),
    "robot-arm-a": (0.90, 0.90, 0.86),
    "robot-arm-b": (0.90, 0.90, 0.86),
    "box-large": (0.64, 0.42, 0.20),
    "box-wide": (0.64, 0.42, 0.20),
    "ship-large": (0.48, 0.27, 0.12),
    "structure-platform-dock": (0.48, 0.30, 0.14),
    "crate": (0.50, 0.28, 0.12),
    "barrel": (0.42, 0.22, 0.10),
    "sedan": (0.05, 0.28, 0.75),
    "suv": (0.10, 0.45, 0.26),
    "truck": (0.78, 0.10, 0.08),
    "delivery": (0.95, 0.68, 0.08),
    "room-large": (0.36, 0.43, 0.52),
    "corridor": (0.38, 0.46, 0.56),
    "gate": (0.28, 0.34, 0.44),
}

GALLERIES = {
    "kitchen_food": [
        ("furniture-kit", "kitchenFridgeLarge", 0.80),
        ("furniture-kit", "kitchenStove", 0.90),
        ("furniture-kit", "kitchenCabinet", 0.90),
        ("furniture-kit", "kitchenMicrowave", 0.90),
        ("furniture-kit", "table", 0.95),
        ("furniture-kit", "chair", 0.90),
        ("furniture-kit", "toaster", 1.10),
        ("food-kit", "apple", 1.30),
        ("food-kit", "banana", 1.30),
        ("food-kit", "bread", 1.20),
        ("food-kit", "carton", 1.05),
        ("food-kit", "donut", 1.25),
    ],
    "warehouse_factory": [
        ("factory-kit", "conveyor-long", 1.05),
        ("factory-kit", "conveyor-corner", 1.05),
        ("factory-kit", "crane", 1.00),
        ("factory-kit", "crane-magnet", 1.00),
        ("factory-kit", "machine", 1.00),
        ("factory-kit", "robot-arm-a", 1.15),
        ("factory-kit", "robot-arm-b", 1.15),
        ("factory-kit", "box-large", 1.00),
        ("factory-kit", "box-wide", 1.00),
        ("factory-kit", "pipe-large-long", 1.00),
        ("factory-kit", "scanner-high", 1.00),
        ("factory-kit", "screen-flat", 1.00),
    ],
    "dock_vehicle_space": [
        ("pirate-kit", "ship-large", 0.70),
        ("pirate-kit", "structure-platform-dock", 0.95),
        ("pirate-kit", "crate", 1.05),
        ("pirate-kit", "barrel", 1.10),
        ("car-kit", "sedan", 0.85),
        ("car-kit", "suv", 0.85),
        ("car-kit", "truck", 0.85),
        ("car-kit", "delivery", 0.85),
        ("modular-space-kit", "room-large", 0.75),
        ("modular-space-kit", "corridor", 0.80),
        ("modular-space-kit", "gate", 0.85),
        ("modular-space-kit", "cables", 1.00),
    ],
}


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def add_mesh_body(system: chrono.ChSystemNSC, pack: str, model: str, scale: float, pos: chrono.ChVector3d) -> None:
    model_dir = ROOT / "curated" / "kenney" / pack / model
    obj = model_dir / f"{model}.obj"
    if not obj.exists():
        raise FileNotFoundError(obj)
    shape = chrono.ChVisualShapeModelFile()
    shape.SetFilename(str(obj))
    shape.SetScale(vec(scale, scale, scale))
    texture = model_dir / "Textures" / "colormap.png"
    if texture.exists():
        shape.SetTexture(str(texture))
    rgb = MODEL_COLORS.get(model, FALLBACK_COLORS.get(pack, (0.70, 0.72, 0.74)))
    shape.SetColor(chrono.ChColor(*rgb))

    body = chrono.ChBody()
    body.SetName(f"{pack}:{model}")
    body.SetFixed(True)
    body.SetPos(pos)
    body.AddVisualShape(shape)
    system.AddBody(body)


def add_floor(system: chrono.ChSystemNSC, gallery: str) -> None:
    mat = chrono.ChContactMaterialNSC()
    floor = chrono.ChBodyEasyBox(14.5, 0.08, 10.0, 1000, True, False, mat)
    floor.SetFixed(True)
    floor.SetPos(vec(0, -0.06, 0))
    floor.GetVisualShape(0).SetColor(chrono.ChColor(0.46, 0.50, 0.52))
    texture = ROOT / "curated" / "textures" / "ambientcg" / "Concrete019" / "Concrete019_1K-JPG_Color.jpg"
    if texture.exists():
        floor.GetVisualShape(0).SetTexture(str(texture), 5, 4)
    system.AddBody(floor)

    if gallery == "warehouse_factory":
        strip = chrono.ChBodyEasyBox(10.8, 0.02, 0.12, 1000, True, False, mat)
        strip.SetFixed(True)
        strip.SetPos(vec(0, 0.01, -3.0))
        strip.GetVisualShape(0).SetColor(chrono.ChColor(0.94, 0.68, 0.10))
        system.AddBody(strip)


def build_system(gallery: str) -> chrono.ChSystemNSC:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    add_floor(system, gallery)
    entries = GALLERIES[gallery]
    cols = 3
    spacing_x = 2.65
    spacing_z = 2.25
    gallery_scale = {"kitchen_food": 2.0, "warehouse_factory": 1.75, "dock_vehicle_space": 1.55}[gallery]
    for i, (pack, model, scale) in enumerate(entries):
        row = i // cols
        col = i % cols
        x = (col - 1.0) * spacing_x
        z = (row - 1.5) * spacing_z
        add_mesh_body(system, pack, model, scale * gallery_scale, vec(x, 0.02, z))
    return system


def run_gallery(gallery: str, duration: float) -> int:
    system = build_system(gallery)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1280, 820)
    vis.SetWindowTitle(f"Chrono asset gallery: {gallery}")
    vis.Initialize()
    vis.AddLogo(chrono.GetChronoDataFile("logo_pychrono_alpha.png"))
    vis.AddSkyBox()
    vis.AddCamera(vec(4.8, 5.2, -6.2), vec(0.0, 0.45, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(1e-3)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("gallery", choices=sorted(GALLERIES))
    parser.add_argument("--duration", type=float, default=10.0)
    args = parser.parse_args()
    return run_gallery(args.gallery, args.duration)


if __name__ == "__main__":
    raise SystemExit(main())
