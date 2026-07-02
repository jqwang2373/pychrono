import argparse
import os
from pathlib import Path

import pychrono.core as chrono


REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_URDF = REPO_ROOT / "codex/cross_sim_ports/assets/urdf/robot_dog_minimal.urdf"
STEP = 1.0e-3
END_TIME = 0.20
HIP_JOINTS = [
    "front_left_hip_joint",
    "front_right_hip_joint",
    "rear_left_hip_joint",
    "rear_right_hip_joint",
]
EXPECTED_BODIES = [
    "base_link",
    "head_link",
    "front_left_leg",
    "front_right_leg",
    "rear_left_leg",
    "rear_right_leg",
    "front_left_foot",
    "front_right_foot",
    "rear_left_foot",
    "rear_right_foot",
]


def import_parsers():
    try:
        import pychrono.parsers as parsers
    except ImportError as exc:
        raise RuntimeError(
            "pychrono.parsers failed to import. In this environment the official "
            "URDF parser needs MKL/urdfdom runtime libraries on LD_LIBRARY_PATH; "
            "use the command in codex/cross_sim_ports/README.md."
        ) from exc
    return parsers


def add_ground(system):
    ground = chrono.ChBodyEasyBox(1.35, 0.85, 0.025, 1000, True, False)
    ground.SetName("URDF import checker ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.SetPos(chrono.ChVector3d(0, 0, 0.02))
    ground.GetVisualShape(0).SetColor(chrono.ChColor(0.70, 0.71, 0.68))
    ground.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(ground)
    return ground


def build_system(urdf_path=DEFAULT_URDF):
    parsers = import_parsers()
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    add_ground(system)

    parser = parsers.ChParserURDF(str(urdf_path))
    parser.SetRootInitPose(
        chrono.ChFramed(chrono.ChVector3d(0, 0, 0.45), chrono.QUNIT)
    )
    parser.SetAllJointsActuationType(parsers.ChParserURDF.ActuationType_POSITION)
    parser.PopulateSystem(system)
    parser.GetRootChBody().SetFixed(True)
    system.Setup()

    stats = {
        "model": parser.GetModelName(),
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "root": parser.GetRootChBody().GetName(),
        "expected_bodies_found": sum(1 for name in EXPECTED_BODIES if parser.GetChBody(name) is not None),
        "hip_motors_found": sum(1 for name in HIP_JOINTS if parser.GetChMotor(name) is not None),
    }
    system._urdf_parser = parser
    system._urdf_stats = stats
    return system, parser, stats


def simulate(duration, step, urdf_path=DEFAULT_URDF):
    system, parser, stats = build_system(urdf_path)
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    return system, parser, stats


def print_state(system, stats):
    root = system._urdf_parser.GetRootChBody()
    pos = root.GetPos()
    print(
        f"model={stats['model']}  root={stats['root']}  bodies={stats['bodies']}  "
        f"links={stats['links']}  expected_bodies_found={stats['expected_bodies_found']}/"
        f"{len(EXPECTED_BODIES)}  hip_motors_found={stats['hip_motors_found']}/"
        f"{len(HIP_JOINTS)}  root_pos=({pos.x:+.4f},{pos.y:+.4f},{pos.z:+.4f})  "
        f"t={system.GetChTime():.3f}"
    )


def run_visual(duration, step, urdf_path=DEFAULT_URDF):
    import pychrono.irrlicht as chronoirr

    system, _, stats = build_system(urdf_path)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("Cross-sim port: ChParserURDF robot dog")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.10, -1.85, 0.98), chrono.ChVector3d(0.02, 0.0, 0.32))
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
    parser.add_argument("--urdf", default=str(DEFAULT_URDF))
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    if "LD_LIBRARY_PATH" not in os.environ:
        print("warning: LD_LIBRARY_PATH is empty; pychrono.parsers may fail in this environment")

    print("Cross-sim semantic port: official ChParserURDF robot-dog import -> PyChrono")
    if args.no_vis:
        system, _, stats = simulate(args.duration, args.step, Path(args.urdf))
        print_state(system, stats)
    else:
        run_visual(args.duration, args.step, Path(args.urdf))


if __name__ == "__main__":
    main()
