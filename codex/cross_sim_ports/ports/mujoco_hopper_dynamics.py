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


TITLE = "MuJoCo-style dynamics: guided hopper"
HIP_Z = 0.86
UPPER_L = 0.36
LOWER_L = 0.36
LEG_W = 0.048
FOOT_R = 0.055
HIP_TORQUE = 0.18
KNEE_TORQUE = -0.13


def add_box_link(system: chrono.ChSystemNSC, name: str, length: float, pos: chrono.ChVector3d, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(LEG_W, LEG_W, length, 780.0, True, False)
    body.SetName(name)
    body.SetPos(pos)
    set_shape_color(body, tint)
    system.AddBody(body)
    return body


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = configure_system(gravity=True)
    ground = add_ground(system, "hopper contact ground", (1.4, 0.9))

    torso = chrono.ChBodyEasyBox(0.22, 0.18, 0.34, 650.0, True, False)
    torso.SetName("guided hopper torso")
    torso.SetPos(vec(0.0, 0.0, HIP_Z + 0.18))
    set_shape_color(torso, color(0.14, 0.50, 0.32))
    system.AddBody(torso)

    guide = chrono.ChLinkLockPrismatic()
    guide.Initialize(torso, ground, chrono.ChFramed(torso.GetPos()))
    system.AddLink(guide)

    support = chrono.ChLinkTSDA()
    support.Initialize(torso, ground, False, torso.GetPos(), vec(0.0, 0.0, 1.42))
    support.SetSpringCoefficient(650.0)
    support.SetDampingCoefficient(34.0)
    support.SetRestLength(0.24)
    system.AddLink(support)

    hip = vec(0.0, 0.0, HIP_Z)
    knee = vec(0.10, 0.0, HIP_Z - UPPER_L)
    ankle = vec(-0.02, 0.0, HIP_Z - UPPER_L - LOWER_L)
    foot_pos = ankle + vec(0.08, 0.0, -0.03)

    upper_center = (hip + knee) * 0.5
    lower_center = (knee + ankle) * 0.5
    upper = add_box_link(system, "hopper upper leg", UPPER_L, upper_center, color(0.13, 0.30, 0.78))
    lower = add_box_link(system, "hopper lower leg", LOWER_L, lower_center, color(0.82, 0.82, 0.76))
    foot = chrono.ChBodyEasySphere(FOOT_R, 1100.0, True, True, material(1.35))
    foot.SetName("hopper contact foot")
    foot.SetPos(foot_pos)
    set_shape_color(foot, color(0.05, 0.05, 0.055))
    system.AddBody(foot)

    upper.SetRot(chrono.QuatFromAngleY(-0.27))
    lower.SetRot(chrono.QuatFromAngleY(0.23))

    hip_frame = chrono.ChFramed(hip, chrono.Q_ROTATE_Z_TO_Y)
    hip_joint = chrono.ChLinkLockRevolute()
    hip_joint.Initialize(upper, torso, hip_frame)
    system.AddLink(hip_joint)
    hip_motor = chrono.ChLinkMotorRotationTorque()
    hip_motor.Initialize(upper, torso, hip_frame)
    hip_motor.SetTorqueFunction(chrono.ChFunctionConst(HIP_TORQUE))
    system.AddLink(hip_motor)

    knee_frame = chrono.ChFramed(knee, chrono.Q_ROTATE_Z_TO_Y)
    knee_joint = chrono.ChLinkLockRevolute()
    knee_joint.Initialize(lower, upper, knee_frame)
    system.AddLink(knee_joint)
    knee_motor = chrono.ChLinkMotorRotationTorque()
    knee_motor.Initialize(lower, upper, knee_frame)
    knee_motor.SetTorqueFunction(chrono.ChFunctionConst(KNEE_TORQUE))
    system.AddLink(knee_motor)

    foot_weld = chrono.ChLinkLockLock()
    foot_weld.Initialize(foot, lower, chrono.ChFramed(foot_pos))
    system.AddLink(foot_weld)

    return system, {
        "ground": ground,
        "torso": torso,
        "upper": upper,
        "lower": lower,
        "foot": foot,
        "guide": guide,
        "support": support,
        "hip_motor": hip_motor,
        "knee_motor": knee_motor,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict]:
    system, parts = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    assert_finite_system(system)
    return system, parts


def print_state(system: chrono.ChSystemNSC, parts: dict | None = None) -> None:
    if parts is None:
        parts = getattr(system, "_robot_parts")
    torso = parts["torso"]
    foot = parts["foot"]
    print(
        f"t={system.GetChTime():6.3f}  bodies={system.GetNumBodies()}  links={system.GetNumLinks()}  "
        f"contacts={system.GetContactContainer().GetNumContacts()}  "
        f"torso_z={torso.GetPos().z:+.4f}  torso_vz={torso.GetPosDt().z:+.4f}  "
        f"foot_z={foot.GetPos().z:+.4f}  hip={parts['hip_motor'].GetMotorAngle():+.4f}  "
        f"knee={parts['knee_motor'].GetMotorAngle():+.4f}  "
        f"tau=({parts['hip_motor'].GetMotorTorque():+.3f},{parts['knee_motor'].GetMotorTorque():+.3f})  "
        f"support_L={parts['support'].GetLength():.4f}"
    )


def run(duration: float, step: float) -> None:
    system, parts = build_system()
    system._robot_parts = parts
    run_visual(
        system,
        TITLE,
        duration,
        step,
        vec(1.2, -2.25, 1.25),
        vec(0.0, 0.0, 0.45),
        print_state,
        log_interval=0.35,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.8)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("MuJoCo-style semantic dynamics port: guided hopper -> PyChrono joints, torque motors, and foot contact")
    if args.no_vis:
        system, parts = simulate(args.duration, args.step)
        print_state(system, parts)
    else:
        run(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
