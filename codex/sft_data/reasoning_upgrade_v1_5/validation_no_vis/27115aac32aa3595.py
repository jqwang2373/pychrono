import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"

LENGTH = 1.0
WIDTH = 0.055
MASS = 1.0
GRAVITY = 9.81
OMEGA = 0.5
DEFAULT_STEP = 1.0e-3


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


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetName("controlled double pendulum ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    support = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    support.SetName("fixed support marker")
    support.SetFixed(True)
    support.SetPos(vec(-0.5, 0, 0))
    support.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(support)

    plate = chrono.ChBodyEasyBox(2.4, 2.4, 0.025, 1000.0, True, False)
    plate.SetName("planar motion reference plate")
    plate.SetFixed(True)
    plate.SetPos(vec(0.45, -0.75, -0.11))
    plate.GetVisualShape(0).SetColor(color(0.80, 0.80, 0.76))
    plate.GetVisualShape(0).SetOpacity(0.28)
    system.AddBody(plate)

    upper = make_link("controlled upper link", vec(0, 0, 0), color(0.10, 0.35, 0.90))
    lower = make_link("controlled lower link", vec(1, 0, 0), color(0.88, 0.16, 0.10))
    system.AddBody(upper)
    system.AddBody(lower)

    motor0 = chrono.ChLinkMotorRotationAngle()
    motor0.SetName("absolute angle motor")
    motor0.Initialize(upper, ground, chrono.ChFramed(vec(-0.5, 0, 0), chrono.QUNIT))
    motor0.SetAngleFunction(desired_angle_function(+1.0))
    system.AddLink(motor0)

    motor1 = chrono.ChLinkMotorRotationAngle()
    motor1.SetName("relative angle motor")
    motor1.Initialize(lower, upper, chrono.ChFramed(vec(0.5, 0, 0), chrono.QUNIT))
    motor1.SetAngleFunction(desired_angle_function(-1.0))
    system.AddLink(motor1)

    return system, {"upper": upper, "lower": lower, "motors": [motor0, motor1]}


def diagnostics(system, items):
    upper = items["upper"]
    lower = items["lower"]
    phi0 = yaw_z(upper)
    phi1 = yaw_z(lower)
    rel = phi1 - phi0
    t = system.GetChTime()
    tip = lower.TransformPointLocalToParent(vec(0.5 * LENGTH, 0, 0))
    return {
        "phi0": phi0,
        "relative": rel,
        "desired0": desired_angle(+1.0, t),
        "desired_relative": desired_angle(-1.0, t),
        "tip": tip,
    }


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    data = diagnostics(system, items)
    tip = data["tip"]
    print(
        f"t={system.GetChTime():.4f} motor_count={len(items['motors'])} "
        f"phi0={data['phi0']:+.6f} rel={data['relative']:+.6f} "
        f"desired=({data['desired0']:+.6f},{data['desired_relative']:+.6f}) "
        f"errors=({data['phi0'] - data['desired0']:+.3e},{data['relative'] - data['desired_relative']:+.3e}) "
        f"tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono controlled double pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.7, 0.8, 3.3), vec(0.45, -0.75, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "two ChLinkMotorRotationAngle joints track sinusoidal targets", vec(-0.7, 0.45, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=5.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
