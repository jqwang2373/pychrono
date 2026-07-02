from __future__ import annotations

import argparse
import copy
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
    run_visual,
    set_shape_color,
    vec,
)


TITLE = "Robot dynamics: Dynamixel 2R arm"
L1 = 0.42
L2 = 0.34
BASE_Z = 0.46
LINK_W = 0.055
SHOULDER_TARGET = -0.65
ELBOW_TARGET = 1.25
SHOULDER_FEEDFORWARD = -7.0
ELBOW_FEEDFORWARD = 0.0
SHOULDER_TORQUE_LIMIT = 20.0
ELBOW_TORQUE_LIMIT = 3.0


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


class JointServoTorque(chrono.ChFunction):
    """PD torque law evaluated by a Chrono torque motor during dynamics."""

    def __init__(self, motor: chrono.ChLinkMotorRotationTorque, target: float, kp: float, kd: float, feedforward: float, limit: float) -> None:
        super().__init__()
        self.motor = motor
        self.target = float(target)
        self.kp = float(kp)
        self.kd = float(kd)
        self.feedforward = float(feedforward)
        self.limit = float(limit)

    def Clone(self):
        return copy.deepcopy(self)

    def GetVal(self, x):
        angle = self.motor.GetMotorAngle()
        speed = self.motor.GetMotorAngleDt()
        tau = self.feedforward + self.kp * (self.target - angle) - self.kd * speed
        return clamp(tau, -self.limit, self.limit)


def add_link(system: chrono.ChSystemNSC, name: str, length: float, center_x: float, tint: chrono.ChColor) -> chrono.ChBody:
    link = chrono.ChBodyEasyBox(length, LINK_W, LINK_W, 650.0, True, False)
    link.SetName(name)
    link.SetPos(vec(center_x, 0.0, BASE_Z))
    set_shape_color(link, tint)
    system.AddBody(link)
    return link


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = configure_system(gravity=True)
    add_ground(system, "2R arm reference floor", (1.35, 0.92))

    base = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.085, 0.12, 900.0, True, False)
    base.SetName("fixed shoulder base")
    base.SetFixed(True)
    base.SetPos(vec(0.0, 0.0, BASE_Z - 0.075))
    set_shape_color(base, color(0.08, 0.09, 0.10))
    system.AddBody(base)

    pedestal = chrono.ChBodyEasyBox(0.22, 0.16, 0.42, 900.0, True, False)
    pedestal.SetName("base pedestal")
    pedestal.SetFixed(True)
    pedestal.SetPos(vec(0.0, 0.0, 0.21))
    set_shape_color(pedestal, color(0.47, 0.48, 0.47), 0.58)
    system.AddBody(pedestal)

    link1 = add_link(system, "upper arm link", L1, 0.5 * L1, color(0.10, 0.32, 0.82))
    link2 = add_link(system, "forearm link", L2, L1 + 0.5 * L2, color(0.88, 0.55, 0.08))

    payload = chrono.ChBodyEasySphere(0.045, 1800.0, True, False)
    payload.SetName("end-effector payload")
    payload.SetPos(vec(L1 + L2, 0.0, BASE_Z))
    set_shape_color(payload, color(0.05, 0.05, 0.05))
    system.AddBody(payload)
    weld_payload = chrono.ChLinkLockLock()
    weld_payload.Initialize(payload, link2, chrono.ChFramed(vec(L1 + L2, 0.0, BASE_Z)))
    system.AddLink(weld_payload)

    shoulder_frame = chrono.ChFramed(vec(0.0, 0.0, BASE_Z), chrono.Q_ROTATE_Z_TO_Y)
    shoulder_joint = chrono.ChLinkLockRevolute()
    shoulder_joint.Initialize(link1, base, shoulder_frame)
    system.AddLink(shoulder_joint)

    shoulder = chrono.ChLinkMotorRotationTorque()
    shoulder.Initialize(link1, base, shoulder_frame)
    system.AddLink(shoulder)

    elbow_frame = chrono.ChFramed(vec(L1, 0.0, BASE_Z), chrono.Q_ROTATE_Z_TO_Y)
    elbow_joint = chrono.ChLinkLockRevolute()
    elbow_joint.Initialize(link2, link1, elbow_frame)
    system.AddLink(elbow_joint)

    elbow = chrono.ChLinkMotorRotationTorque()
    elbow.Initialize(link2, link1, elbow_frame)
    system.AddLink(elbow)

    shoulder_law = JointServoTorque(shoulder, SHOULDER_TARGET, kp=9.0, kd=1.15, feedforward=SHOULDER_FEEDFORWARD, limit=SHOULDER_TORQUE_LIMIT)
    elbow_law = JointServoTorque(elbow, ELBOW_TARGET, kp=4.2, kd=0.55, feedforward=ELBOW_FEEDFORWARD, limit=ELBOW_TORQUE_LIMIT)
    shoulder.SetTorqueFunction(shoulder_law)
    elbow.SetTorqueFunction(elbow_law)

    return system, {
        "base": base,
        "link1": link1,
        "link2": link2,
        "payload": payload,
        "shoulder_joint": shoulder_joint,
        "elbow_joint": elbow_joint,
        "shoulder": shoulder,
        "elbow": elbow,
        "torque_laws": (shoulder_law, elbow_law),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict]:
    system, parts = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    assert_finite_system(system)
    return system, parts


def tip_position(parts: dict) -> chrono.ChVector3d:
    link2 = parts["link2"]
    return link2.GetPos() + link2.GetRot().Rotate(vec(0.5 * L2, 0.0, 0.0))


def print_state(system: chrono.ChSystemNSC, parts: dict | None = None) -> None:
    if parts is None:
        parts = getattr(system, "_robot_parts")
    tip = tip_position(parts)
    payload = parts["payload"]
    print(
        f"t={system.GetChTime():6.3f}  bodies={system.GetNumBodies()}  links={system.GetNumLinks()}  "
        f"shoulder={parts['shoulder'].GetMotorAngle():+.4f}/{SHOULDER_TARGET:+.2f}  "
        f"elbow={parts['elbow'].GetMotorAngle():+.4f}/{ELBOW_TARGET:+.2f}  "
        f"servo_tau=({parts['shoulder'].GetMotorTorque():+.3f},{parts['elbow'].GetMotorTorque():+.3f})  "
        f"tip=({tip.x:+.4f},{tip.y:+.4f},{tip.z:+.4f})  payload_z={payload.GetPos().z:+.4f}"
    )


def run(duration: float, step: float) -> None:
    system, parts = build_system()
    system._robot_parts = parts
    run_visual(
        system,
        TITLE,
        duration,
        step,
        vec(1.05, -1.65, 1.02),
        vec(0.38, 0.0, 0.42),
        print_state,
        log_interval=0.35,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("Chrono-native dynamics demo: Dynamixel-style 2R arm with PD torque motors and payload dynamics")
    if args.no_vis:
        system, parts = simulate(args.duration, args.step)
        print_state(system, parts)
    else:
        run(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
