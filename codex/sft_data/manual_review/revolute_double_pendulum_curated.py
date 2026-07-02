import argparse
import math

import pychrono.core as chrono


LENGTH = 1.0
WIDTH = 0.06
MASS = 1.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_bar(name, position, tint):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 1.0))
    body.SetPos(position)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    for x, radius, marker_color in ((-0.5 * LENGTH, 0.035, color(0.05, 0.05, 0.05)), (0.5 * LENGTH, 0.035, color(0.95, 0.75, 0.08))):
        marker = chrono.ChVisualShapeSphere(radius)
        marker.SetColor(marker_color)
        body.AddVisualShape(marker, chrono.ChFramed(vec(x, 0.0, 0.0)))
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    ground = chrono.ChBody()
    ground.SetName("double pendulum fixed ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    bar0 = make_bar("upper pendulum bar", vec(0.0, 0.0, 0.0), color(0.86, 0.18, 0.12))
    bar1 = make_bar("lower pendulum bar", vec(1.0, 0.0, 0.0), color(0.10, 0.34, 0.85))
    system.AddBody(bar0)
    system.AddBody(bar1)

    root_marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    root_marker.SetName("root pivot marker")
    root_marker.SetFixed(True)
    root_marker.EnableCollision(False)
    root_marker.SetPos(vec(-0.5, 0.0, 0.0))
    root_marker.GetVisualShape(0).SetColor(color(0.06, 0.06, 0.06))
    system.AddBody(root_marker)

    joint_ground = chrono.ChLinkLockRevolute()
    joint_ground.SetName("root revolute")
    joint_ground.Initialize(bar0, ground, chrono.ChFramed(vec(-0.5, 0.0, 0.0)))
    system.AddLink(joint_ground)

    joint_mid = chrono.ChLinkLockRevolute()
    joint_mid.SetName("middle revolute")
    joint_mid.Initialize(bar1, bar0, chrono.ChFramed(vec(0.5, 0.0, 0.0)))
    system.AddLink(joint_mid)
    return system, {"bar0": bar0, "bar1": bar1, "joints": [joint_ground, joint_mid]}


def root_gap(bar0):
    return norm(bar0.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0)) - vec(-0.5, 0.0, 0.0))


def mid_gap(bar0, bar1):
    p0 = bar0.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    p1 = bar1.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    return norm(p1 - p0)


def run_no_vis(duration, step):
    system, items = build_system()
    max_root_gap = 0.0
    max_mid_gap = 0.0
    min_tip_y = items["bar1"].TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0)).y
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_root_gap = max(max_root_gap, root_gap(items["bar0"]))
        max_mid_gap = max(max_mid_gap, mid_gap(items["bar0"], items["bar1"]))
        tip = items["bar1"].TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
        min_tip_y = min(min_tip_y, tip.y)

    bar0 = items["bar0"]
    bar1 = items["bar1"]
    tip = bar1.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    print(
        f"t={system.GetChTime():.4f} bar0=({bar0.GetPos().x:+.8f},{bar0.GetPos().y:+.8f},{bar0.GetPos().z:+.8f}) "
        f"bar1=({bar1.GetPos().x:+.8f},{bar1.GetPos().y:+.8f},{bar1.GetPos().z:+.8f}) tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) "
        f"angle0={bar0.GetRot().GetCardanAnglesXYZ().z:+.8f} angle1={bar1.GetRot().GetCardanAnglesXYZ().z:+.8f} "
        f"root_gap={root_gap(bar0):+.3e} mid_gap={mid_gap(bar0, bar1):+.3e} max_root_gap={max_root_gap:+.3e} max_mid_gap={max_mid_gap:+.3e} "
        f"min_tip_y={min_tip_y:+.8f} mass={MASS:+.6f} length={LENGTH:+.6f} bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono revolute double pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.8, 1.0, 3.0), vec(0.45, -0.35, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
