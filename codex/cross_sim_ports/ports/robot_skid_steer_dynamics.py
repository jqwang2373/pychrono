from __future__ import annotations

import argparse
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
    quat_yaw,
    run_visual,
    set_shape_color,
    vec,
)


TITLE = "Robot dynamics: skid-steer mobile base"
WHEEL_R = 0.105
WHEEL_W = 0.055
HALF_TRACK = 0.22
HALF_WHEELBASE = 0.21
LEFT_WHEEL_TORQUE = -0.82
RIGHT_WHEEL_TORQUE = -0.18


def add_wheel(system: chrono.ChSystemNSC, name: str, x: float, y: float, chassis: chrono.ChBody, torque: float) -> tuple[chrono.ChBody, chrono.ChLinkMotorRotationTorque]:
    wheel = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, WHEEL_R, WHEEL_W, 850.0, True, True, material(1.25))
    wheel.SetName(name)
    wheel.SetPos(vec(x, y, WHEEL_R + 0.006))
    set_shape_color(wheel, color(0.06, 0.07, 0.08))
    system.AddBody(wheel)

    stripe = chrono.ChVisualShapeBox(0.018, WHEEL_W * 1.08, WHEEL_R * 1.55)
    stripe.SetColor(color(0.90, 0.42, 0.08))
    wheel.AddVisualShape(stripe)

    wheel_frame = chrono.ChFramed(vec(x, y, WHEEL_R + 0.006), chrono.Q_ROTATE_Z_TO_Y)
    hinge = chrono.ChLinkLockRevolute()
    hinge.Initialize(wheel, chassis, wheel_frame)
    system.AddLink(hinge)

    motor = chrono.ChLinkMotorRotationTorque()
    motor.Initialize(wheel, chassis, wheel_frame)
    motor.SetTorqueFunction(chrono.ChFunctionConst(torque))
    system.AddLink(motor)
    return wheel, motor


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = configure_system(gravity=True)
    add_ground(system, "skid-steer contact ground", (5.5, 2.2))

    chassis = chrono.ChBodyEasyBox(0.58, 0.36, 0.13, 580.0, True, False)
    chassis.SetName("skid-steer chassis")
    chassis.SetPos(vec(0.0, 0.0, WHEEL_R + 0.12))
    set_shape_color(chassis, color(0.12, 0.42, 0.73))
    system.AddBody(chassis)

    mast = chrono.ChBodyEasyBox(0.10, 0.12, 0.24, 360.0, True, False)
    mast.SetName("sensor mast")
    mast.SetPos(vec(0.14, 0.0, WHEEL_R + 0.29))
    set_shape_color(mast, color(0.03, 0.03, 0.035))
    system.AddBody(mast)
    mast_weld = chrono.ChLinkLockLock()
    mast_weld.Initialize(mast, chassis, chrono.ChFramed(mast.GetPos()))
    system.AddLink(mast_weld)

    wheels = {}
    motors = {}
    for side, y, torque in (("left", HALF_TRACK, LEFT_WHEEL_TORQUE), ("right", -HALF_TRACK, RIGHT_WHEEL_TORQUE)):
        for axle, x in (("front", HALF_WHEELBASE), ("rear", -HALF_WHEELBASE)):
            wheel, motor = add_wheel(system, f"{side} {axle} torque-driven wheel", x, y, chassis, torque)
            wheels[f"{side}_{axle}"] = wheel
            motors[f"{side}_{axle}"] = motor

    return system, {"chassis": chassis, "mast": mast, "wheels": wheels, "motors": motors}


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict]:
    system, parts = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    assert_finite_system(system)
    return system, parts


def print_state(system: chrono.ChSystemNSC, parts: dict | None = None) -> None:
    if parts is None:
        parts = getattr(system, "_robot_parts")
    chassis = parts["chassis"]
    pos = chassis.GetPos()
    vel = chassis.GetPosDt()
    yaw = quat_yaw(chassis.GetRot())
    left_tau = 0.5 * (parts["motors"]["left_front"].GetMotorTorque() + parts["motors"]["left_rear"].GetMotorTorque())
    right_tau = 0.5 * (parts["motors"]["right_front"].GetMotorTorque() + parts["motors"]["right_rear"].GetMotorTorque())
    print(
        f"t={system.GetChTime():6.3f}  bodies={system.GetNumBodies()}  links={system.GetNumLinks()}  "
        f"contacts={system.GetContactContainer().GetNumContacts()}  "
        f"chassis=({pos.x:+.4f},{pos.y:+.4f},{pos.z:+.4f})  "
        f"speed=({vel.x:+.3f},{vel.y:+.3f},{vel.z:+.3f})  yaw={yaw:+.4f}  "
        f"tau_lr=({left_tau:+.3f},{right_tau:+.3f})"
    )


def run(duration: float, step: float) -> None:
    system, parts = build_system()
    system._robot_parts = parts
    run_visual(
        system,
        TITLE,
        duration,
        step,
        vec(1.45, -2.15, 0.95),
        vec(0.22, 0.0, 0.18),
        print_state,
        log_interval=0.35,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=2.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("Chrono-native dynamics demo: skid-steer robot with wheel torque motors and contact")
    if args.no_vis:
        system, parts = simulate(args.duration, args.step)
        print_state(system, parts)
    else:
        run(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
