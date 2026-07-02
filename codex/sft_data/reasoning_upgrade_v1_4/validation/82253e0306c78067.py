import argparse
import math

import pychrono.core as chrono

LENGTH = 1.0
WIDTH = 0.055
MASS = 1.0
GRAVITY = 9.81
OMEGA = 0.5
DEFAULT_STEP = 1.0e-3
DIAGNOSTICS = ["motor_count", "phi0", "relative_angle", "desired_angles", "angle_errors", "tip_position"]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def desired_angle(sign, time):
    return sign * 0.5 * math.pi * math.sin(OMEGA * math.pi * time)


def desired_angle_function(sign):
    return chrono.ChFunctionSine(sign * 0.5 * math.pi, 0.5 * OMEGA)


def yaw_z(body):
    q = body.GetRot()
    return math.atan2(
        2.0 * (q.e0 * q.e3 + q.e1 * q.e2),
        1.0 - 2.0 * (q.e2 * q.e2 + q.e3 * q.e3),
    )


def add_marker(body, local, tint):
    marker = chrono.ChVisualShapeSphere(0.045)
    marker.SetColor(tint)
    body.AddVisualShape(marker, chrono.ChFramed(local))


def make_link(name, center, tint):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 1.0))
    body.SetPos(center)
    body.GetVisualShape(0).SetColor(tint)
    add_marker(body, vec(-0.5 * LENGTH, 0, 0), color(0.05, 0.05, 0.05))
    add_marker(body, vec(0.5 * LENGTH, 0, 0), color(0.96, 0.82, 0.08))
    return body


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("controlled_double_pendulum_ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    support = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    support.SetName("fixed_support_marker")
    support.SetFixed(True)
    support.SetPos(vec(-0.5, 0.0, 0.0))
    support.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(support)

    upper = make_link("controlled_upper_link", vec(0.0, 0.0, 0.0), color(0.10, 0.35, 0.90))
    lower = make_link("controlled_lower_link", vec(1.0, 0.0, 0.0), color(0.88, 0.16, 0.10))
    system.AddBody(upper)
    system.AddBody(lower)

    motor0 = chrono.ChLinkMotorRotationAngle()
    motor0.SetName("absolute_angle_motor")
    motor0.Initialize(upper, ground, chrono.ChFramed(vec(-0.5, 0.0, 0.0), chrono.QUNIT))
    motor0.SetAngleFunction(desired_angle_function(+1.0))
    system.AddLink(motor0)

    motor1 = chrono.ChLinkMotorRotationAngle()
    motor1.SetName("relative_angle_motor")
    motor1.Initialize(lower, upper, chrono.ChFramed(vec(0.5, 0.0, 0.0), chrono.QUNIT))
    motor1.SetAngleFunction(desired_angle_function(-1.0))
    system.AddLink(motor1)
    return system, {"upper": upper, "lower": lower, "motors": [motor0, motor1]}


def diagnostics(system, objects):
    upper = objects["upper"]
    lower = objects["lower"]
    phi0 = yaw_z(upper)
    phi1 = yaw_z(lower)
    relative = phi1 - phi0
    time = system.GetChTime()
    tip = lower.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    desired0 = desired_angle(+1.0, time)
    desired_relative = desired_angle(-1.0, time)
    return {
        "phi0": phi0,
        "relative": relative,
        "desired0": desired0,
        "desired_relative": desired_relative,
        "error0": phi0 - desired0,
        "error_relative": relative - desired_relative,
        "tip": tip,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    data = diagnostics(system, objects)
    tip = data["tip"]
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"motor_count={len(objects['motors'])} phi0={data['phi0']:+.6f} "
        f"relative_angle={data['relative']:+.6f} "
        f"desired_angles=({data['desired0']:+.6f},{data['desired_relative']:+.6f}) "
        f"angle_errors=({data['error0']:+.3e},{data['error_relative']:+.3e}) "
        f"tip_position=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f})"
    )


if __name__ == "__main__":
    main()
