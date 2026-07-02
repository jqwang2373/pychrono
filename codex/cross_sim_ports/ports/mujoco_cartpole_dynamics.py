from __future__ import annotations

import argparse
import copy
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
    run_visual,
    set_shape_color,
    vec,
)


TITLE = "MuJoCo-style dynamics: cart-pole"
CART_Z = 0.18
PIVOT_Z = 0.72
POLE_L = 0.86
INITIAL_ANGLE = -2.15


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


class SwingUpTorque(chrono.ChFunction):
    """Bounded hinge torque law for a cart-pole dynamics reconstruction."""

    def __init__(self, motor: chrono.ChLinkMotorRotationTorque) -> None:
        super().__init__()
        self.motor = motor

    def Clone(self):
        return copy.deepcopy(self)

    def GetVal(self, x):
        angle = self.motor.GetMotorAngle()
        rate = self.motor.GetMotorAngleDt()
        # The motor angle is relative to the initial MJCF-style pose; the target
        # rotates the pole toward upright while damping high angular velocity.
        feed = 1.5 * math.sin(5.4 * x) * math.exp(-0.7 * x)
        tau = 8.0 * (2.10 - angle) - 1.10 * rate + feed
        return clamp(tau, -18.0, 18.0)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = configure_system(gravity=True)
    ground = add_ground(system, "cart-pole rail ground", (3.6, 0.9))

    rail_a = chrono.ChBodyEasyBox(3.2, 0.035, 0.035, 1000.0, True, False)
    rail_a.SetName("front rail visual")
    rail_a.SetFixed(True)
    rail_a.SetPos(vec(0.0, -0.18, 0.10))
    set_shape_color(rail_a, color(0.10, 0.11, 0.12))
    system.AddBody(rail_a)

    rail_b = chrono.ChBodyEasyBox(3.2, 0.035, 0.035, 1000.0, True, False)
    rail_b.SetName("rear rail visual")
    rail_b.SetFixed(True)
    rail_b.SetPos(vec(0.0, 0.18, 0.10))
    set_shape_color(rail_b, color(0.10, 0.11, 0.12))
    system.AddBody(rail_b)

    cart = chrono.ChBodyEasyBox(0.38, 0.28, 0.15, 650.0, True, False)
    cart.SetName("prismatic cart body")
    cart.SetPos(vec(0.0, 0.0, CART_Z))
    set_shape_color(cart, color(0.12, 0.32, 0.78))
    system.AddBody(cart)

    slider = chrono.ChLinkLockPrismatic()
    slider.Initialize(cart, ground, chrono.ChFramed(vec(0.0, 0.0, CART_Z), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    pole_rot = chrono.QuatFromAngleY(INITIAL_ANGLE)
    pivot = vec(0.0, 0.0, PIVOT_Z)
    pole_center = pivot + pole_rot.Rotate(vec(0.0, 0.0, 0.5 * POLE_L))
    pole = chrono.ChBodyEasyBox(0.045, 0.045, POLE_L, 560.0, True, False)
    pole.SetName("revolute pole body")
    pole.SetPos(pole_center)
    pole.SetRot(pole_rot)
    set_shape_color(pole, color(0.90, 0.42, 0.10))
    system.AddBody(pole)

    tip = chrono.ChBodyEasySphere(0.055, 900.0, True, False)
    tip.SetName("pole tip mass")
    tip.SetPos(pivot + pole_rot.Rotate(vec(0.0, 0.0, POLE_L)))
    set_shape_color(tip, color(0.72, 0.06, 0.05))
    system.AddBody(tip)
    tip_weld = chrono.ChLinkLockLock()
    tip_weld.Initialize(tip, pole, chrono.ChFramed(tip.GetPos()))
    system.AddLink(tip_weld)

    hinge_frame = chrono.ChFramed(pivot, chrono.Q_ROTATE_Z_TO_Y)
    hinge = chrono.ChLinkLockRevolute()
    hinge.Initialize(pole, cart, hinge_frame)
    system.AddLink(hinge)

    motor = chrono.ChLinkMotorRotationTorque()
    motor.Initialize(pole, cart, hinge_frame)
    law = SwingUpTorque(motor)
    motor.SetTorqueFunction(law)
    system.AddLink(motor)

    return system, {
        "ground": ground,
        "cart": cart,
        "pole": pole,
        "tip": tip,
        "slider": slider,
        "hinge": hinge,
        "motor": motor,
        "law": law,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict]:
    system, parts = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    assert_finite_system(system)
    return system, parts


def pole_angle(parts: dict) -> float:
    axis = parts["pole"].GetRot().Rotate(vec(0.0, 0.0, 1.0))
    return math.atan2(axis.x, axis.z)


def pivot_gap(parts: dict) -> float:
    cart_pivot = parts["cart"].GetPos() + vec(0.0, 0.0, PIVOT_Z - CART_Z)
    pole_bottom = parts["pole"].GetPos() + parts["pole"].GetRot().Rotate(vec(0.0, 0.0, -0.5 * POLE_L))
    delta = cart_pivot - pole_bottom
    return math.sqrt(delta.x * delta.x + delta.y * delta.y + delta.z * delta.z)


def print_state(system: chrono.ChSystemNSC, parts: dict | None = None) -> None:
    if parts is None:
        parts = getattr(system, "_robot_parts")
    cart = parts["cart"]
    tip = parts["tip"]
    angle = pole_angle(parts)
    print(
        f"t={system.GetChTime():6.3f}  bodies={system.GetNumBodies()}  links={system.GetNumLinks()}  "
        f"cart_x={cart.GetPos().x:+.4f}  cart_vx={cart.GetPosDt().x:+.4f}  "
        f"pole_angle={angle:+.4f}  tip_z={tip.GetPos().z:+.4f}  "
        f"hinge_tau={parts['motor'].GetMotorTorque():+.3f}  pivot_gap={pivot_gap(parts):.3e}"
    )


def run(duration: float, step: float) -> None:
    system, parts = build_system()
    system._robot_parts = parts
    run_visual(
        system,
        TITLE,
        duration,
        step,
        vec(1.8, -3.0, 1.25),
        vec(0.0, 0.0, 0.35),
        print_state,
        log_interval=0.35,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=1.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("MuJoCo-style semantic dynamics port: cart-pole -> PyChrono bodies, joints, and hinge torque")
    if args.no_vis:
        system, parts = simulate(args.duration, args.step)
        print_state(system, parts)
    else:
        run(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
