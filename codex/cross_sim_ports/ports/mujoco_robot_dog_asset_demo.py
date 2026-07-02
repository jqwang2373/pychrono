import argparse
from pathlib import Path

import pychrono.core as chrono

from mjcf_asset_importer import build_system_from_mjcf, vec


REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_MJCF = REPO_ROOT / "codex/cross_sim_ports/assets/mujoco_robot_dog_demo.xml"
STEP = 1.0e-3
END_TIME = 0.25


def build_system(xml_path=DEFAULT_MJCF):
    system, stats = build_system_from_mjcf(xml_path)
    system._mjcf_import_stats = stats
    return system, stats


def simulate(duration, step, xml_path=DEFAULT_MJCF):
    system, stats = build_system(xml_path)
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    return system, stats


def print_state(system, stats):
    print(
        f"model={stats.model}  mesh_assets={stats.mesh_assets}  materials={stats.materials}  "
        f"mjcf_bodies={stats.bodies}  geoms={stats.geoms}  mesh_geoms={stats.mesh_geoms}  "
        f"primitive_geoms={stats.primitive_geoms}  chrono_bodies={stats.chrono_bodies}  "
        f"missing_assets={stats.missing_assets}  unsupported_geoms={stats.unsupported_geoms}  "
        f"t={system.GetChTime():.3f}"
    )


def run_visual(duration, step, xml_path=DEFAULT_MJCF):
    import pychrono.irrlicht as chronoirr

    system, stats = build_system(xml_path)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("Cross-sim port: MJCF robot dog asset import")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.18, -1.85, 0.94), vec(0.06, 0.0, 0.38))
    vis.AddTypicalLights()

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
    parser.add_argument("--mjcf", default=str(DEFAULT_MJCF))
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("Cross-sim semantic port: MuJoCo robot-dog MJCF asset import -> PyChrono")
    if args.no_vis:
        system, stats = simulate(args.duration, args.step, Path(args.mjcf))
        print_state(system, stats)
    else:
        run_visual(args.duration, args.step, Path(args.mjcf))


if __name__ == "__main__":
    main()
