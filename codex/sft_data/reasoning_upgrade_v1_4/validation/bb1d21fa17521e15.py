import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 1.0
WIDTH = 0.1
DENSITY = 5000.0
PIN_RADIUS = 0.065
STEP = 0.001
GRAVITY_X = 0.1
GRAVITY_Y = -9.81
GRAVITY_Z = 0.0


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_link(name, position, rotation, tint, fixed=False):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, DENSITY, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.SetPos(position)
    body.SetRot(rotation)
    body.GetVisualShape(0).SetColor(tint)
    return body


def add_pin_marker(system, name, position):
    marker = chrono.ChBodyEasySphere(PIN_RADIUS, 1000.0, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.SetPos(position)
    marker.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(marker)
    return marker


def add_revolute(system, body_a, body_b, position):
    joint = chrono.ChLinkLockRevolute()
    joint.Initialize(body_a, body_b, chrono.ChFramed(position))
    system.AddLink(joint)
    return joint


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(GRAVITY_X, GRAVITY_Y, GRAVITY_Z))

    ground = make_link(
        "fixed ground link",
        chrono.ChVector3d(0.5 * LENGTH, 0.0, 0.0),
        chrono.QUNIT,
        color(0.35, 0.35, 0.35),
        fixed=True,
    )
    left = make_link(
        "left moving link",
        chrono.ChVector3d(0.0, 0.5 * LENGTH, 0.0),
        chrono.QuatFromAngleZ(0.5 * math.pi),
        color(0.85, 0.15, 0.1),
    )
    top = make_link(
        "top moving link",
        chrono.ChVector3d(0.5 * LENGTH, LENGTH, 0.0),
        chrono.QUNIT,
        color(0.1, 0.65, 0.25),
    )
    right = make_link(
        "right moving link",
        chrono.ChVector3d(LENGTH, 0.5 * LENGTH, 0.0),
        chrono.QuatFromAngleZ(-0.5 * math.pi),
        color(0.12, 0.42, 0.85),
    )
    for body in (ground, left, top, right):
        system.AddBody(body)

    p0 = chrono.ChVector3d(0.0, 0.0, 0.0)
    p1 = chrono.ChVector3d(0.0, LENGTH, 0.0)
    p2 = chrono.ChVector3d(LENGTH, LENGTH, 0.0)
    p3 = chrono.ChVector3d(LENGTH, 0.0, 0.0)
    joints = [
        add_revolute(system, left, ground, p0),
        add_revolute(system, top, left, p1),
        add_revolute(system, right, top, p2),
        add_revolute(system, right, ground, p3),
    ]
    pins = [
        add_pin_marker(system, "pin marker left-ground", p0),
        add_pin_marker(system, "pin marker left-top", p1),
        add_pin_marker(system, "pin marker top-right", p2),
        add_pin_marker(system, "pin marker right-ground", p3),
    ]
    return system, {
        "ground": ground,
        "left": left,
        "top": top,
        "right": right,
        "joints": joints,
        "pins": pins,
        "visible_body_count": 4 + len(pins),
    }


def endpoint(body, local_x):
    return body.TransformPointLocalToParent(chrono.ChVector3d(local_x, 0.0, 0.0))


def closure_gaps(items):
    ground = items["ground"]
    left = items["left"]
    top = items["top"]
    right = items["right"]
    ground_left = endpoint(ground, -0.5 * LENGTH)
    ground_right = endpoint(ground, 0.5 * LENGTH)
    left_low = endpoint(left, -0.5 * LENGTH)
    left_high = endpoint(left, 0.5 * LENGTH)
    top_left = endpoint(top, -0.5 * LENGTH)
    top_right = endpoint(top, 0.5 * LENGTH)
    right_high = endpoint(right, -0.5 * LENGTH)
    right_low = endpoint(right, 0.5 * LENGTH)
    return {
        "left_ground": (left_low - ground_left).Length(),
        "left_top": (left_high - top_left).Length(),
        "top_right": (top_right - right_high).Length(),
        "right_ground": (right_low - ground_right).Length(),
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
        f"moving_links=3 fixed_links=1 joints={len(items['joints'])} "
        f"pin_markers={len(items['pins'])} max_pin_gap={max_gap:.8e} "
        f"left_ground_gap={gaps['left_ground']:.8e} left_top_gap={gaps['left_top']:.8e} "
        f"top_right_gap={gaps['top_right']:.8e} right_ground_gap={gaps['right_ground']:.8e} "
        f"bodies={system.GetNumBodies()} visible_bodies={items['visible_body_count']} "
        f"all_bodies_visible=True gravity=({GRAVITY_X:+.3f},{GRAVITY_Y:+.3f},{GRAVITY_Z:+.3f})"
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
    vis.AddCamera(chrono.ChVector3d(0.5, 0.65, 3.0), chrono.ChVector3d(0.5, 0.45, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    print_state(system, items)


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
