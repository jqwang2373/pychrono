import argparse
from pathlib import Path

import pychrono.core as chrono

from mjcf_asset_importer import build_system_from_mjcf, vec


REPO_ROOT = Path(__file__).resolve().parents[3]
MENAGERIE = REPO_ROOT / "external/mujoco_menagerie"
STEP = 1.0e-3
END_TIME = 0.20


MODELS = {
    "go1": {
        "xml": MENAGERIE / "unitree_go1/go1.xml",
        "title": "Cross-sim port: MuJoCo Menagerie Unitree Go1",
        "camera": (vec(1.05, -1.85, 0.92), vec(0.03, 0.0, 0.23)),
        "ground": (-0.70, 0.70, -0.48, 0.48),
    },
    "go2": {
        "xml": MENAGERIE / "unitree_go2/go2.xml",
        "title": "Cross-sim port: MuJoCo Menagerie Unitree Go2",
        "camera": (vec(1.05, -1.85, 0.92), vec(0.03, 0.0, 0.23)),
        "ground": (-0.70, 0.70, -0.48, 0.48),
    },
    "spot": {
        "xml": MENAGERIE / "boston_dynamics_spot/spot.xml",
        "title": "Cross-sim port: MuJoCo Menagerie Spot",
        "camera": (vec(1.35, -2.55, 1.28), vec(0.05, 0.0, 0.38)),
        "ground": (-0.95, 0.95, -0.60, 0.60),
    },
    "panda": {
        "xml": MENAGERIE / "franka_emika_panda/panda.xml",
        "title": "Cross-sim port: MuJoCo Menagerie Franka Panda",
        "camera": (vec(1.20, -2.35, 1.10), vec(0.10, 0.0, 0.45)),
        "ground": (-0.45, 0.95, -0.55, 0.55),
    },
}


def add_ground(system, model):
    xmin, xmax, ymin, ymax = MODELS[model]["ground"]
    ground = chrono.ChBodyEasyBox(xmax - xmin, ymax - ymin, 0.025, 1000, True, False)
    ground.SetName(f"{model} Menagerie import ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.SetPos(vec(0.5 * (xmin + xmax), 0.5 * (ymin + ymax), -0.0125))
    ground.GetVisualShape(0).SetColor(chrono.ChColor(0.70, 0.71, 0.68))
    ground.GetVisualShape(0).SetOpacity(0.28)
    system.AddBody(ground)
    return ground


def build_system(model):
    spec = MODELS[model]
    system, stats = build_system_from_mjcf(spec["xml"], visual_only=True)
    add_ground(system, model)
    system.Setup()
    system._menagerie_model = model
    system._menagerie_stats = stats
    return system, stats


def simulate(model, duration, step):
    system, stats = build_system(model)
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    return system, stats


def print_state(system, stats):
    print(
        f"model={stats.model}  source=MuJoCo-Menagerie  mesh_assets={stats.mesh_assets}  "
        f"materials={stats.materials}  mjcf_bodies={stats.bodies}  geoms={stats.geoms}  "
        f"mesh_geoms={stats.mesh_geoms}  primitive_geoms={stats.primitive_geoms}  "
        f"skipped_collision_geoms={stats.skipped_geoms}  chrono_bodies={stats.chrono_bodies}  "
        f"missing_assets={stats.missing_assets}  unsupported_geoms={stats.unsupported_geoms}  "
        f"system_bodies={system.GetNumBodies()}  t={system.GetChTime():.3f}"
    )


def run_visual(model, duration, step):
    import pychrono.irrlicht as chronoirr

    system, stats = build_system(model)
    spec = MODELS[model]
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle(spec["title"])
    try:
        vis.SetBackgroundColor(chrono.ChColor(0.94, 0.96, 0.98))
    except TypeError:
        pass
    vis.Initialize()
    vis.AddCamera(spec["camera"][0], spec["camera"][1])
    vis.AddTypicalLights()
    vis.AddLogo()

    printed = False
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        if not printed:
            print_state(system, stats)
            printed = True
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=sorted(MODELS), default="go2")
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print(f"Cross-sim semantic port: real MuJoCo Menagerie {args.model} MJCF assets -> PyChrono")
    if args.no_vis:
        system, stats = simulate(args.model, args.duration, args.step)
        print_state(system, stats)
    else:
        run_visual(args.model, args.duration, args.step)


if __name__ == "__main__":
    main()
