import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"

LENGTH = 1.0
WIDTH = 0.06
MASS = 1.0
GRAVITY = 9.81
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def distance(a, b):
    d = a - b
    return math.sqrt(d.x * d.x + d.y * d.y + d.z * d.z)


def add_marker(body, local, radius, tint):
    marker = chrono.ChVisualShapeSphere(radius)
    marker.SetColor(tint)
    body.AddVisualShape(marker, chrono.ChFramed(local))


def make_bar(name, position, tint):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 1.0))
    body.SetPos(position)
    body.GetVisualShape(0).SetColor(tint)
    add_marker(body, vec(-0.5 * LENGTH, 0, 0), 0.035, color(0.05, 0.05, 0.05))
    add_marker(body, vec(0.5 * LENGTH, 0, 0), 0.035, color(0.05, 0.05, 0.05))
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    ground.EnableCollision(False)
    pivot = chrono.ChVisualShapeSphere(0.045)
    pivot.SetColor(color(0.05, 0.05, 0.05))
    ground.AddVisualShape(pivot, chrono.ChFramed(vec(-0.5 * LENGTH, 0, 0)))
    system.AddBody(ground)

    upper = make_bar("upper bar", vec(0, 0, 0), color(0.86, 0.18, 0.12))
    lower = make_bar("lower bar", vec(1, 0, 0), color(0.10, 0.34, 0.85))
    system.AddBody(upper)
    system.AddBody(lower)

    ground_joint = chrono.ChLinkLockRevolute()
    ground_joint.Initialize(upper, ground, chrono.ChFramed(vec(-0.5 * LENGTH, 0, 0)))
    system.AddLink(ground_joint)

    mid_joint = chrono.ChLinkLockRevolute()
    mid_joint.Initialize(lower, upper, chrono.ChFramed(vec(0.5 * LENGTH, 0, 0)))
    system.AddLink(mid_joint)

    return system, {"upper": upper, "lower": lower, "joints": [ground_joint, mid_joint]}


def diagnostics(system, items):
    upper = items["upper"]
    lower = items["lower"]
    pivot_world = vec(-0.5 * LENGTH, 0, 0)
    upper_left = upper.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0, 0))
    upper_right = upper.TransformPointLocalToParent(vec(0.5 * LENGTH, 0, 0))
    lower_left = lower.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0, 0))
    lower_right = lower.TransformPointLocalToParent(vec(0.5 * LENGTH, 0, 0))
    return {
        "pivot_gap": distance(upper_left, pivot_world),
        "mid_gap": distance(upper_right, lower_left),
        "tip": lower_right,
        "upper_pos": upper.GetPos(),
        "lower_pos": lower.GetPos(),
    }


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    data = diagnostics(system, items)
    tip = data["tip"]
    upper = data["upper_pos"]
    lower = data["lower_pos"]
    print(
        f"t={system.GetChTime():.4f} joint_count={len(items['joints'])} "
        f"pivot_gap={data['pivot_gap']:.3e} mid_gap={data['mid_gap']:.3e} "
        f"upper=({upper.x:+.5f},{upper.y:+.5f},{upper.z:+.5f}) "
        f"lower=({lower.x:+.5f},{lower.y:+.5f},{lower.z:+.5f}) "
        f"tip=({tip.x:+.5f},{tip.y:+.5f},{tip.z:+.5f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono planar revolute double pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.8, 1.0, 3.0), vec(0.45, -0.35, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "two ChLinkLockRevolute joints under gravity", vec(-0.65, 0.45, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
