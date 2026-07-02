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


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


LINK_COLORS = [
    color(0.86, 0.18, 0.12),
    color(0.10, 0.38, 0.85),
    color(0.10, 0.62, 0.28),
    color(0.94, 0.64, 0.08),
]


def add_endpoint_visuals(body):
    for x, tint in ((-0.5 * LENGTH, color(0.05, 0.05, 0.05)), (0.5 * LENGTH, color(0.95, 0.95, 0.95))):
        marker = chrono.ChVisualShapeSphere(0.038)
        marker.SetColor(tint)
        body.AddVisualShape(marker, chrono.ChFramed(vec(x, 0.0, 0.0)))


def make_link(index):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(f"four-link pendulum bar {index}")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, INERTIA_ZZ))
    body.SetPos(vec(index * LENGTH, 0.0, 0.0))
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(LINK_COLORS[index])
    add_endpoint_visuals(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    support = chrono.ChBodyEasyBox(0.18, 0.18, 0.08, 1000.0, True, False)
    support.SetName("fixed four-link support")
    support.SetFixed(True)
    support.EnableCollision(False)
    support.SetPos(vec(-0.5 * LENGTH, 0.0, 0.0))
    support.GetVisualShape(0).SetColor(color(0.06, 0.06, 0.06))
    system.AddBody(support)

    reference = chrono.ChBodyEasyBox(4.4, 0.018, 0.018, 1000.0, True, False)
    reference.SetName("horizontal initial reference line")
    reference.SetFixed(True)
    reference.EnableCollision(False)
    reference.SetPos(vec(1.5, -0.14, 0.0))
    reference.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(reference)

    links = [make_link(i) for i in range(4)]
    for body in links:
        system.AddBody(body)

    joints = []
    root = chrono.ChLinkLockRevolute()
    root.SetName("four-link root revolute")
    root.Initialize(links[0], support, chrono.ChFramed(vec(-0.5 * LENGTH, 0.0, 0.0)))
    joints.append(root)
    for i in range(3):
        joint = chrono.ChLinkLockRevolute()
        joint.SetName(f"four-link internal revolute {i}")
        joint.Initialize(links[i + 1], links[i], chrono.ChFramed(vec(0.5 * LENGTH + i * LENGTH, 0.0, 0.0)))
        joints.append(joint)
    for joint in joints:
        system.AddLink(joint)

    return system, {"support": support, "links": links, "joints": joints}


def joint_world_points(links, joint_index):
    if joint_index == 0:
        return links[0].TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0)), vec(-0.5 * LENGTH, 0.0, 0.0)
    parent = links[joint_index - 1]
    child = links[joint_index]
    return (
        child.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0)),
        parent.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0)),
    )


def joint_gaps(links):
    gaps = []
    for i in range(4):
        p_child, p_parent = joint_world_points(links, i)
        gaps.append(norm(p_child - p_parent))
    return gaps


def chain_tip(links):
    return links[-1].TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))


def run_no_vis(duration, step):
    system, items = build_system()
    max_gap = 0.0
    min_tip_y = chain_tip(items["links"]).y
    max_tip_speed = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        gaps = joint_gaps(items["links"])
        max_gap = max(max_gap, max(gaps))
        tip = chain_tip(items["links"])
        min_tip_y = min(min_tip_y, tip.y)
        max_tip_speed = max(max_tip_speed, norm(items["links"][-1].PointSpeedLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))))

    links = items["links"]
    tip = chain_tip(links)
    gaps = joint_gaps(links)
    angles = [body.GetRot().GetCardanAnglesXYZ().z for body in links]
    print(
        f"t={system.GetChTime():.4f} tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) "
        f"angles=({angles[0]:+.8f},{angles[1]:+.8f},{angles[2]:+.8f},{angles[3]:+.8f}) "
        f"joint_gaps=({gaps[0]:+.3e},{gaps[1]:+.3e},{gaps[2]:+.3e},{gaps[3]:+.3e}) max_joint_gap={max_gap:+.3e} "
        f"min_tip_y={min_tip_y:+.8f} max_tip_speed={max_tip_speed:+.8f} link_count={len(links)} joint_count={len(items['joints'])} "
        f"mass={MASS:+.6f} length={LENGTH:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono four-link revolute pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.0, 1.8, 5.8), vec(1.4, -1.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=6.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

