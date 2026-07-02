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


TITLE = "Robot dynamics: quadruped stance legs"
UPPER_L = 0.22
LOWER_L = 0.255
LEG_W = 0.034
FOOT_R = 0.038
HIP_Z = 0.470
HIP_X = 0.24
HIP_Y = 0.145
HIP_TORQUE = 0.04
KNEE_TORQUE = 0.03


LEG_SPECS = {
    "front_left": (HIP_X, HIP_Y, 0.0),
    "front_right": (HIP_X, -HIP_Y, math.pi),
    "rear_left": (-HIP_X, HIP_Y, math.pi),
    "rear_right": (-HIP_X, -HIP_Y, 0.0),
}


def add_leg(system: chrono.ChSystemNSC, trunk: chrono.ChBody, name: str, hip_x: float, hip_y: float, phase: float) -> dict:
    hip = vec(hip_x, hip_y, HIP_Z)
    knee = vec(hip_x, hip_y, HIP_Z - UPPER_L)
    foot = vec(hip_x, hip_y, HIP_Z - UPPER_L - LOWER_L - 0.2 * FOOT_R)

    upper = chrono.ChBodyEasyBox(LEG_W, LEG_W, UPPER_L, 900.0, True, False)
    upper.SetName(f"{name} upper link")
    upper.SetPos(vec(hip_x, hip_y, HIP_Z - 0.5 * UPPER_L))
    set_shape_color(upper, color(0.11, 0.28, 0.77))
    system.AddBody(upper)

    lower = chrono.ChBodyEasyBox(LEG_W * 0.88, LEG_W * 0.88, LOWER_L, 900.0, True, False)
    lower.SetName(f"{name} lower link")
    lower.SetPos(vec(hip_x, hip_y, HIP_Z - UPPER_L - 0.5 * LOWER_L))
    set_shape_color(lower, color(0.82, 0.82, 0.77))
    system.AddBody(lower)

    foot_body = chrono.ChBodyEasySphere(FOOT_R, 1150.0, True, True, material(1.25))
    foot_body.SetName(f"{name} contact foot")
    foot_body.SetPos(foot)
    set_shape_color(foot_body, color(0.035, 0.035, 0.04))
    system.AddBody(foot_body)

    stance_sign = 1.0 if math.cos(phase) >= 0.0 else -1.0

    hip_frame = chrono.ChFramed(hip, chrono.Q_ROTATE_Z_TO_Y)
    hip_joint = chrono.ChLinkLockRevolute()
    hip_joint.Initialize(upper, trunk, hip_frame)
    system.AddLink(hip_joint)

    hip_motor = chrono.ChLinkMotorRotationTorque()
    hip_motor.Initialize(upper, trunk, hip_frame)
    hip_motor.SetTorqueFunction(chrono.ChFunctionConst(stance_sign * HIP_TORQUE))
    system.AddLink(hip_motor)

    knee_frame = chrono.ChFramed(knee, chrono.Q_ROTATE_Z_TO_Y)
    knee_joint = chrono.ChLinkLockRevolute()
    knee_joint.Initialize(lower, upper, knee_frame)
    system.AddLink(knee_joint)

    knee_motor = chrono.ChLinkMotorRotationTorque()
    knee_motor.Initialize(lower, upper, knee_frame)
    knee_motor.SetTorqueFunction(chrono.ChFunctionConst(-stance_sign * KNEE_TORQUE))
    system.AddLink(knee_motor)

    weld_foot = chrono.ChLinkLockLock()
    weld_foot.Initialize(foot_body, lower, chrono.ChFramed(foot))
    system.AddLink(weld_foot)

    hip_marker = chrono.ChBodyEasySphere(0.022, 1000.0, True, False)
    hip_marker.SetName(f"{name} hip marker")
    hip_marker.SetFixed(True)
    hip_marker.SetPos(hip)
    set_shape_color(hip_marker, color(0.95, 0.58, 0.05))
    system.AddBody(hip_marker)

    return {"upper": upper, "lower": lower, "foot": foot_body, "hip_joint": hip_joint, "knee_joint": knee_joint, "hip": hip_motor, "knee": knee_motor}


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = configure_system(gravity=True)
    add_ground(system, "quadruped foot-contact ground", (1.45, 1.05))

    trunk = chrono.ChBodyEasyBox(0.64, 0.30, 0.14, 780.0, True, False)
    trunk.SetName("fixed quadruped trunk")
    trunk.SetFixed(True)
    trunk.SetPos(vec(0.0, 0.0, HIP_Z + 0.105))
    set_shape_color(trunk, color(0.13, 0.48, 0.55))
    system.AddBody(trunk)

    sensor = chrono.ChBodyEasyBox(0.12, 0.16, 0.075, 600.0, True, False)
    sensor.SetName("front perception block")
    sensor.SetFixed(True)
    sensor.SetPos(vec(0.37, 0.0, HIP_Z + 0.145))
    set_shape_color(sensor, color(0.04, 0.04, 0.045))
    system.AddBody(sensor)

    legs = {}
    for name, (hip_x, hip_y, phase) in LEG_SPECS.items():
        legs[name] = add_leg(system, trunk, name, hip_x, hip_y, phase)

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
    feet = [leg["foot"].GetPos() for leg in parts["legs"].values()]
    min_foot_z = min(p.z for p in feet)
    hip_angles = [leg["hip"].GetMotorAngle() for leg in parts["legs"].values()]
    knee_angles = [leg["knee"].GetMotorAngle() for leg in parts["legs"].values()]
    hip_torques = [leg["hip"].GetMotorTorque() for leg in parts["legs"].values()]
    knee_torques = [leg["knee"].GetMotorTorque() for leg in parts["legs"].values()]
    foot_speeds = []
    for leg in parts["legs"].values():
        vel = leg["foot"].GetPosDt()
        foot_speeds.append(math.sqrt(vel.x * vel.x + vel.y * vel.y + vel.z * vel.z))
    print(
        f"t={system.GetChTime():6.3f}  bodies={system.GetNumBodies()}  links={system.GetNumLinks()}  "
        f"contacts={system.GetContactContainer().GetNumContacts()}  min_foot_z={min_foot_z:+.4f}  "
        f"hip_span={max(hip_angles)-min(hip_angles):.4f}  knee_span={max(knee_angles)-min(knee_angles):.4f}  "
        f"tau_span=({max(hip_torques)-min(hip_torques):.3f},{max(knee_torques)-min(knee_torques):.3f})  "
        f"max_foot_speed={max(foot_speeds):.4f}"
    )


def run(duration: float, step: float) -> None:
    system, parts = build_system()
    system._robot_parts = parts
    run_visual(
        system,
        TITLE,
        duration,
        step,
        vec(1.10, -1.75, 0.95),
        vec(0.02, 0.0, 0.36),
        print_state,
        log_interval=0.35,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=1.8)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("Chrono-native dynamics demo: quadruped stance legs with torque-driven hip/knee joints and foot contact")
    if args.no_vis:
        system, parts = simulate(args.duration, args.step)
        print_state(system, parts)
    else:
        run(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
