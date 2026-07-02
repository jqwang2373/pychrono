from __future__ import annotations

import argparse
import math
from pathlib import Path
import sys

import pychrono.core as chrono

sys.path.append(str(Path(__file__).resolve().parent))
from robot_dynamics_common import (  # noqa: E402
    STEP,
    add_ground,
    assert_finite_system,
    color,
    configure_system,
    material,
    run_visual,
    set_shape_color,
    vec,
)


TITLE = "Robot dynamics: compliant quadruped body"
TRUNK_Z = 0.485
HIP_LOCAL_Z = -0.090
HIP_X = 0.245
HIP_Y = 0.155
FOOT_R = 0.045
LEG_REST_LENGTH = 0.375
LEG_STIFFNESS = 1100.0
LEG_DAMPING = 115.0

LEG_SPECS = {
    "front_left": (HIP_X, HIP_Y),
    "front_right": (HIP_X, -HIP_Y),
    "rear_left": (-HIP_X, HIP_Y),
    "rear_right": (-HIP_X, -HIP_Y),
}


def add_sensor(system: chrono.ChSystemNSC, trunk: chrono.ChBody) -> chrono.ChBody:
    sensor = chrono.ChBodyEasyBox(0.12, 0.16, 0.070, 520.0, True, False)
    sensor.SetName("welded perception block")
    sensor.SetPos(vec(0.23, 0.0, TRUNK_Z + 0.095))
    set_shape_color(sensor, color(0.035, 0.035, 0.040))
    system.AddBody(sensor)

    weld = chrono.ChLinkLockLock()
    weld.Initialize(sensor, trunk, chrono.ChFramed(sensor.GetPos()))
    system.AddLink(weld)
    return sensor


def add_compliant_leg(system: chrono.ChSystemNSC, trunk: chrono.ChBody, name: str, hip_x: float, hip_y: float) -> dict:
    hip_local = vec(hip_x, hip_y, HIP_LOCAL_Z)
    foot = chrono.ChBodyEasySphere(FOOT_R, 720.0, True, True, material(1.55))
    foot.SetName(f"{name} contact foot")
    foot.SetPos(vec(hip_x, hip_y, FOOT_R + 0.002))
    set_shape_color(foot, color(0.040, 0.042, 0.048))
    system.AddBody(foot)

    leg = chrono.ChLinkTSDA()
    leg.SetName(f"{name} spring-damper leg")
    leg.Initialize(foot, trunk, True, vec(0.0, 0.0, 0.0), hip_local)
    leg.SetRestLength(LEG_REST_LENGTH)
    leg.SetSpringCoefficient(LEG_STIFFNESS)
    leg.SetDampingCoefficient(LEG_DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.025, 90, 10)
    spring_shape.SetColor(color(0.92, 0.48, 0.08))
    leg.AddVisualShape(spring_shape)
    system.AddLink(leg)

    pad = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.030, 0.012, 600.0, True, False)
    pad.SetName(f"{name} hip visual pad")
    pad.SetPos(trunk.GetPos() + hip_local)
    set_shape_color(pad, color(0.95, 0.61, 0.06))
    system.AddBody(pad)
    weld = chrono.ChLinkLockLock()
    weld.Initialize(pad, trunk, chrono.ChFramed(pad.GetPos()))
    system.AddLink(weld)

    return {"foot": foot, "leg": leg, "hip_pad": pad}


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = configure_system(gravity=True)
    add_ground(system, "compliant quadruped contact ground", (1.65, 1.20))

    trunk = chrono.ChBodyEasyBox(0.58, 0.31, 0.13, 330.0, True, False)
    trunk.SetName("free compliant quadruped trunk")
    trunk.SetPos(vec(0.0, 0.0, TRUNK_Z))
    set_shape_color(trunk, color(0.14, 0.45, 0.68))
    system.AddBody(trunk)
    sensor = add_sensor(system, trunk)

    legs = {}
    for name, (hip_x, hip_y) in LEG_SPECS.items():
        legs[name] = add_compliant_leg(system, trunk, name, hip_x, hip_y)

    return system, {"trunk": trunk, "sensor": sensor, "legs": legs}


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict]:
    system, parts = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    assert_finite_system(system)
    return system, parts


def print_state(system: chrono.ChSystemNSC, parts: dict | None = None) -> None:
    if parts is None:
        parts = getattr(system, "_robot_parts")
    trunk = parts["trunk"]
    pos = trunk.GetPos()
    vel = trunk.GetPosDt()
    feet = [leg["foot"].GetPos() for leg in parts["legs"].values()]
    spring_lengths = [leg["leg"].GetLength() for leg in parts["legs"].values()]
    spring_forces = [leg["leg"].GetForce() for leg in parts["legs"].values()]
    max_foot_speed = 0.0
    for leg in parts["legs"].values():
        v = leg["foot"].GetPosDt()
        max_foot_speed = max(max_foot_speed, math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z))

    print(
        f"t={system.GetChTime():6.3f}  bodies={system.GetNumBodies()}  links={system.GetNumLinks()}  "
        f"contacts={system.GetContactContainer().GetNumContacts()}  "
        f"trunk=({pos.x:+.4f},{pos.y:+.4f},{pos.z:+.4f})  "
        f"trunk_speed=({vel.x:+.3f},{vel.y:+.3f},{vel.z:+.3f})  "
        f"min_foot_z={min(p.z for p in feet):+.4f}  "
        f"leg_L=({min(spring_lengths):.4f},{max(spring_lengths):.4f})  "
        f"leg_F=({min(spring_forces):+.2f},{max(spring_forces):+.2f})  "
        f"max_foot_speed={max_foot_speed:.4f}"
    )


def run(duration: float, step: float) -> None:
    system, parts = build_system()
    system._robot_parts = parts
    run_visual(
        system,
        TITLE,
        duration,
        step,
        vec(1.05, -1.65, 0.88),
        vec(0.0, 0.0, 0.30),
        print_state,
        log_interval=0.35,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.8)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("Chrono-native dynamics demo: free quadruped body with compliant spring-damper legs and foot contact")
    if args.no_vis:
        system, parts = simulate(args.duration, args.step)
        print_state(system, parts)
    else:
        run(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
