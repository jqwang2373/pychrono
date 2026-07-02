import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "precise"


LENGTH = 1.0
WIDTH = 0.1
DENSITY = 5000.0
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_link(name, position, rotation, tint):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, DENSITY, True, False)
    body.SetName(name)
    body.SetPos(position)
    body.SetRot(rotation)
    body.GetVisualShape(0).SetColor(tint)
    return body


def add_pin(system, position):
    pin = chrono.ChBodyEasySphere(0.065, 1000, True, False)
    pin.SetFixed(True)
    pin.SetPos(position)
    pin.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    system.AddBody(pin)
    return pin


def add_revolute(system, body_a, body_b, position):
    joint = chrono.ChLinkLockRevolute()
    joint.Initialize(body_a, body_b, chrono.ChFramed(position))
    system.AddLink(joint)
    return joint


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0.1, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    left = make_link("left link", chrono.ChVector3d(0, 0.5 * LENGTH, 0), chrono.QuatFromAngleZ(0.5 * math.pi), color(0.85, 0.15, 0.1))
    top = make_link("top link", chrono.ChVector3d(0.5 * LENGTH, LENGTH, 0), chrono.QUNIT, color(0.1, 0.65, 0.25))
    right = make_link("right link", chrono.ChVector3d(LENGTH, 0.5 * LENGTH, 0), chrono.QuatFromAngleZ(-0.5 * math.pi), color(0.12, 0.42, 0.85))
    for body in (left, top, right):
        system.AddBody(body)

    ground_bar = chrono.ChBodyEasyBox(LENGTH + 0.25, 0.05, 0.05, 1000, True, False)
    ground_bar.SetFixed(True)
    ground_bar.SetPos(chrono.ChVector3d(0.5 * LENGTH, -0.04, 0))
    ground_bar.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(ground_bar)

    p0 = chrono.ChVector3d(0, 0, 0)
    p1 = chrono.ChVector3d(0, LENGTH, 0)
    p2 = chrono.ChVector3d(LENGTH, LENGTH, 0)
    p3 = chrono.ChVector3d(LENGTH, 0, 0)
    joints = [
        add_revolute(system, left, ground, p0),
        add_revolute(system, top, left, p1),
        add_revolute(system, right, top, p2),
        add_revolute(system, right, ground, p3),
    ]
    for point in (p0, p1, p2, p3):
        add_pin(system, point)
    return system, {"left": left, "top": top, "right": right, "joints": joints}


def closure_gaps(items):
    left = items["left"]
    top = items["top"]
    right = items["right"]
    left_low = left.TransformPointLocalToParent(chrono.ChVector3d(-0.5 * LENGTH, 0, 0))
    left_high = left.TransformPointLocalToParent(chrono.ChVector3d(0.5 * LENGTH, 0, 0))
    top_left = top.TransformPointLocalToParent(chrono.ChVector3d(-0.5 * LENGTH, 0, 0))
    top_right = top.TransformPointLocalToParent(chrono.ChVector3d(0.5 * LENGTH, 0, 0))
    right_high = right.TransformPointLocalToParent(chrono.ChVector3d(-0.5 * LENGTH, 0, 0))
    right_low = right.TransformPointLocalToParent(chrono.ChVector3d(0.5 * LENGTH, 0, 0))
    return {
        "left_ground": (left_low - chrono.ChVector3d(0, 0, 0)).Length(),
        "left_top": (left_high - top_left).Length(),
        "top_right": (top_right - right_high).Length(),
        "right_ground": (right_low - chrono.ChVector3d(LENGTH, 0, 0)).Length(),
    }


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    top = items["top"]
    pos = top.GetPos()
    gaps = closure_gaps(items)
    max_gap = max(gaps.values())
    print(
        f"t={system.GetChTime():.4f} top=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"links=3 joints={len(items['joints'])} max_pin_gap={max_gap:.8e} "
        f"left_top_gap={gaps['left_top']:.8e} top_right_gap={gaps['top_right']:.8e} bodies={system.GetNumBodies()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono 3D four-bar linkage")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.5, 0.65, 3.0), chrono.ChVector3d(0.5, 0.45, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
