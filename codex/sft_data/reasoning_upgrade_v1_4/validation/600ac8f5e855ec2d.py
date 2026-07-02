import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 1.0
WIDTH = 0.065
MASS = 1.0
INERTIA_ZZ = 1.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


LINK_COLORS = [
    color(0.86, 0.18, 0.12),
    color(0.10, 0.42, 0.85),
    color(0.10, 0.62, 0.28),
    color(0.94, 0.64, 0.08),
]


def add_endpoint_visuals(body):
    for x in (-0.5 * LENGTH, 0.5 * LENGTH):
        marker = chrono.ChVisualShapeSphere(0.04)
        marker.SetColor(color(0.06, 0.06, 0.06))
        body.AddVisualShape(marker, chrono.ChFramed(vec(x, 0, 0)))


def make_link(index):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000, True, False)
    body.SetName(f"four-link pendulum body {index + 1}")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, INERTIA_ZZ))
    body.SetPos(vec(index * LENGTH, 0, 0))
    body.GetVisualShape(0).SetColor(LINK_COLORS[index])
    add_endpoint_visuals(body)
    return body


def make_revolute(body_a, body_b, point, name):
    joint = chrono.ChLinkLockRevolute()
    joint.SetName(name)
    joint.Initialize(body_a, body_b, chrono.ChFramed(point, chrono.QUNIT))
    return joint


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    support = chrono.ChBodyEasyBox(0.18, 0.18, 0.08, 1000, True, False)
    support.SetName("fixed four-link support")
    support.SetFixed(True)
    support.SetPos(vec(-0.5 * LENGTH, 0, 0))
    support.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.Add(support)

    reference = chrono.ChBodyEasyBox(4.4, 0.018, 0.018, 1000, True, False)
    reference.SetName("initial horizontal reference line")
    reference.SetFixed(True)
    reference.SetPos(vec(1.5, -0.14, 0))
    reference.GetVisualShape(0).SetColor(color(0.48, 0.48, 0.48))
    system.Add(reference)

    links = [make_link(i) for i in range(4)]
    for body in links:
        system.Add(body)

    joints = [make_revolute(links[0], support, vec(-0.5, 0, 0), "ground revolute")]
    for i in range(3):
        joints.append(make_revolute(links[i + 1], links[i], vec(0.5 + i, 0, 0), f"inter-link revolute {i + 1}"))
    for joint in joints:
        system.Add(joint)
    return system, support, reference, links, joints


def endpoint(body, sign):
    return body.TransformPointLocalToParent(vec(sign * 0.5 * LENGTH, 0, 0))


def body_angle(body):
    left = endpoint(body, -1)
    right = endpoint(body, 1)
    delta = right - left
    return math.atan2(delta.y, delta.x)


def joint_gaps(support, links):
    gaps = [(endpoint(links[0], -1) - support.GetPos()).Length()]
    for i in range(3):
        gaps.append((endpoint(links[i], 1) - endpoint(links[i + 1], -1)).Length())
    return gaps


def simulate(duration, step):
    system, support, reference, links, joints = build_system()
    max_tip_speed = 0.0
    max_joint_gap = 0.0
    max_tip_drop = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        gaps = joint_gaps(support, links)
        tip = endpoint(links[-1], 1)
        max_joint_gap = max(max_joint_gap, *gaps)
        max_tip_speed = max(max_tip_speed, *(body.GetPosDt().Length() for body in links))
        max_tip_drop = max(max_tip_drop, -tip.y)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    gaps = joint_gaps(support, links)
    tip = endpoint(links[-1], 1)
    max_joint_gap = max(max_joint_gap, *gaps)
    max_tip_speed = max(max_tip_speed, *(body.GetPosDt().Length() for body in links))
    max_tip_drop = max(max_tip_drop, -tip.y)
    return system, support, reference, links, joints, max_tip_speed, max_joint_gap, max_tip_drop


def print_state(system, support, reference, links, joints, max_tip_speed, max_joint_gap, max_tip_drop):
    tip = endpoint(links[-1], 1)
    angles = ",".join(f"{body_angle(body):+.6f}" for body in links)
    gaps = ",".join(f"{gap:.3e}" for gap in joint_gaps(support, links))
    speeds = ",".join(f"{body.GetPosDt().Length():+.6f}" for body in links)
    print(
        f"t={system.GetChTime():.4f} tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) "
        f"angles=[{angles}] joint_gaps=[{gaps}] speeds=[{speeds}] "
        f"max_joint_gap={max_joint_gap:.3e} max_tip_speed={max_tip_speed:+.8f} max_tip_drop={max_tip_drop:+.8f} "
        f"links_count=4 mass={MASS:.1f} inertia_zz={INERTIA_ZZ:.1f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, support, reference, links, joints = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono four-link pendulum chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.0, 1.8, 5.8), vec(1.4, -1.0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

