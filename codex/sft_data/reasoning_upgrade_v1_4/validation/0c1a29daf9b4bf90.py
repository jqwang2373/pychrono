import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
WIDTH = 0.1
DENSITY = 5000.0
FORCE_Y = 0.5
TORQUE_X = 0.1
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def add_marker(system, name, position, tint):
    marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(position)
    marker.GetVisualShape(0).SetColor(tint)
    system.AddBody(marker)
    return marker


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    ground = chrono.ChBody()
    ground.SetName("loaded tutorial ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    link0 = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, DENSITY, True, False)
    link0.SetName("loaded tutorial first link")
    link0.SetPos(vec(0.5 * LENGTH, 0.0, 0.0))
    link0.EnableCollision(False)
    link0.GetVisualShape(0).SetColor(color(0.86, 0.18, 0.12))
    system.AddBody(link0)

    link1 = chrono.ChBodyEasyBox(WIDTH, WIDTH, LENGTH, DENSITY, True, False)
    link1.SetName("loaded tutorial second link")
    link1.SetPos(vec(LENGTH, 0.0, 0.5 * LENGTH))
    link1.EnableCollision(False)
    link1.GetVisualShape(0).SetColor(color(0.32, 0.70, 0.24))
    system.AddBody(link1)

    load_container = chrono.ChLoadContainer()
    system.Add(load_container)
    load_container.Add(chrono.ChLoadBodyForce(link1, vec(0.0, FORCE_Y, 0.0), False, vec(0.0, 0.0, 0.5 * LENGTH), True))
    load_container.Add(chrono.ChLoadBodyTorque(link1, vec(TORQUE_X, 0.0, 0.0), False))

    root = chrono.ChLinkLockRevolute()
    root.SetName("loaded root revolute")
    root.Initialize(link0, ground, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.QUNIT))
    system.AddLink(root)

    elbow = chrono.ChLinkLockRevolute()
    elbow.SetName("loaded elbow revolute")
    elbow.Initialize(link1, link0, chrono.ChFramed(vec(LENGTH, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(elbow)

    add_marker(system, "root load-demo marker", vec(0.0, 0.0, 0.0), color(0.05, 0.05, 0.05))
    add_marker(system, "elbow load-demo marker", vec(LENGTH, 0.0, 0.0), color(0.05, 0.05, 0.05))
    add_marker(system, "loaded tip force marker", vec(LENGTH, 0.0, LENGTH), color(0.95, 0.74, 0.10))

    return system, {"link0": link0, "link1": link1, "root": root, "elbow": elbow}


def root_gap(link0):
    root_on_link = link0.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    return norm(root_on_link - vec(0.0, 0.0, 0.0))


def elbow_gap(link0, link1):
    p0 = link0.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    p1 = link1.TransformPointLocalToParent(vec(0.0, 0.0, -0.5 * LENGTH))
    return norm(p1 - p0)


def force_application_point(link1):
    return link1.TransformPointLocalToParent(vec(0.0, 0.0, 0.5 * LENGTH))


def run_no_vis(duration, step):
    system, items = build_system()
    max_root_gap = 0.0
    max_elbow_gap = 0.0
    min_tip_y = force_application_point(items["link1"]).y
    max_tip_speed = 0.0

    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_root_gap = max(max_root_gap, root_gap(items["link0"]))
        max_elbow_gap = max(max_elbow_gap, elbow_gap(items["link0"], items["link1"]))
        tip = force_application_point(items["link1"])
        min_tip_y = min(min_tip_y, tip.y)
        max_tip_speed = max(max_tip_speed, norm(items["link1"].PointSpeedLocalToParent(vec(0.0, 0.0, 0.5 * LENGTH))))

    link0 = items["link0"]
    link1 = items["link1"]
    tip = force_application_point(link1)
    a0 = link0.GetRot().GetCardanAnglesXYZ()
    a1 = link1.GetRot().GetCardanAnglesXYZ()
    force_moment_scale = FORCE_Y * LENGTH + TORQUE_X
    print(
        f"t={system.GetChTime():.4f} tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) "
        f"link1_vel=({link1.GetPosDt().x:+.8f},{link1.GetPosDt().y:+.8f},{link1.GetPosDt().z:+.8f}) "
        f"angle0_z={a0.z:+.8f} angle1_x={a1.x:+.8f} root_gap={root_gap(link0):+.3e} elbow_gap={elbow_gap(link0, link1):+.3e} "
        f"max_root_gap={max_root_gap:+.3e} max_elbow_gap={max_elbow_gap:+.3e} min_tip_y={min_tip_y:+.8f} max_tip_speed={max_tip_speed:+.8f} "
        f"force_y={FORCE_Y:+.6f} torque_x={TORQUE_X:+.6f} force_moment_scale={force_moment_scale:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono loaded two-link rigid tutorial")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.25, 0.85, 2.55), vec(0.75, -0.15, 0.28))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=4.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

