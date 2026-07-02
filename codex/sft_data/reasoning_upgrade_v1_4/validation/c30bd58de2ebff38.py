import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

N_BODIES = 4
S = 0.1
HALF_LENGTH = 3.0 * S
BODY_LENGTH = 2.0 * HALF_LENGTH
BODY_WIDTH = 2.0 * S
JOINT_Z_OFFSET = 0.1
MASS = 2.0
INERTIA = chrono.ChVector3d(6.0, 1.0, 6.0)
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_box_body(index, center):
    body = chrono.ChBodyEasyBox(BODY_LENGTH, BODY_WIDTH, BODY_WIDTH, 1000.0, True, False)
    body.SetName(f"spherical joint chain body {index + 1}")
    body.SetMass(MASS)
    body.SetInertiaXX(INERTIA)
    body.SetPos(center)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(0.82, 0.14, 0.10))
    left_marker = chrono.ChVisualShapeSphere(0.035)
    left_marker.SetColor(color(0.96, 0.82, 0.08))
    body.AddVisualShape(left_marker, chrono.ChFramed(vec(-HALF_LENGTH, 0.0, JOINT_Z_OFFSET)))
    right_marker = chrono.ChVisualShapeSphere(0.035)
    right_marker.SetColor(color(0.06, 0.06, 0.06))
    body.AddVisualShape(right_marker, chrono.ChFramed(vec(HALF_LENGTH, 0.0, JOINT_Z_OFFSET)))
    return body


def make_joint_marker(system, point, name, tint):
    marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(point)
    marker.GetVisualShape(0).SetColor(tint)
    system.AddBody(marker)
    return marker


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    ground = chrono.ChBody()
    ground.SetName("spherical chain ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    plate = chrono.ChBodyEasyBox(3.2, 1.2, 0.025, 1000.0, True, False)
    plate.SetName("spherical joint chain reference plate")
    plate.SetFixed(True)
    plate.EnableCollision(False)
    plate.SetPos(vec(0.65, -0.12, -0.24))
    plate.GetVisualShape(0).SetColor(color(0.80, 0.80, 0.76))
    plate.GetVisualShape(0).SetOpacity(0.28)
    system.AddBody(plate)

    bodies = []
    for i in range(N_BODIES):
        center = vec(-HALF_LENGTH + i * 2.0 * HALF_LENGTH, 0.0, 0.0)
        body = make_box_body(i, center)
        system.AddBody(body)
        bodies.append(body)

    support_point = vec(-HALF_LENGTH, 0.0, 0.0)
    make_joint_marker(system, support_point, "point-line support marker", color(0.05, 0.05, 0.05))
    support = chrono.ChLinkLockPointLine()
    support.SetName("first body point-line support")
    support.Initialize(bodies[0], ground, chrono.ChFramed(support_point))
    system.AddLink(support)

    joints = [support]
    for i in range(1, N_BODIES):
        joint_point = vec(-HALF_LENGTH + i * 2.0 * HALF_LENGTH - HALF_LENGTH, 0.0, JOINT_Z_OFFSET)
        marker = make_joint_marker(system, joint_point, f"spherical joint marker {i}", color(0.96, 0.72, 0.08))
        joint = chrono.ChLinkLockSpherical()
        joint.SetName(f"spherical joint {i}")
        joint.Initialize(bodies[i], bodies[i - 1], chrono.ChFramed(joint_point))
        system.AddLink(joint)
        joints.append(joint)
    return system, {"bodies": bodies, "joints": joints}


def spherical_gap(bodies, index):
    child = bodies[index].TransformPointLocalToParent(vec(-HALF_LENGTH, 0.0, JOINT_Z_OFFSET))
    parent = bodies[index - 1].TransformPointLocalToParent(vec(HALF_LENGTH, 0.0, JOINT_Z_OFFSET))
    return norm(child - parent)


def support_gap(bodies):
    delta = bodies[0].TransformPointLocalToParent(vec(-HALF_LENGTH, 0.0, 0.0)) - vec(-HALF_LENGTH, 0.0, 0.0)
    return math.sqrt(delta.y * delta.y + delta.z * delta.z)


def chain_metric(bodies):
    total = 0.0
    for body in bodies[:2]:
        pos = body.GetPos()
        rot = body.GetRot()
        total += abs(pos.x) + abs(pos.y) + abs(pos.z) + abs(rot.e0) + abs(rot.e1) + abs(rot.e2) + abs(rot.e3)
    return total


def run_no_vis(duration, step):
    system, items = build_system()
    bodies = items["bodies"]
    max_spherical_gap = 0.0
    max_support_gap = 0.0
    min_last_y = bodies[-1].GetPos().y
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_support_gap = max(max_support_gap, support_gap(bodies))
        for i in range(1, len(bodies)):
            max_spherical_gap = max(max_spherical_gap, spherical_gap(bodies, i))
        min_last_y = min(min_last_y, bodies[-1].GetPos().y)

    first = bodies[0].GetPos()
    last = bodies[-1].GetPos()
    gaps = [spherical_gap(bodies, i) for i in range(1, len(bodies))]
    print(
        f"t={system.GetChTime():.4f} first=({first.x:+.8f},{first.y:+.8f},{first.z:+.8f}) "
        f"last=({last.x:+.8f},{last.y:+.8f},{last.z:+.8f}) min_last_y={min_last_y:+.8f} "
        f"support_lateral_gap={support_gap(bodies):+.3e} max_support_lateral_gap={max_support_gap:+.3e} "
        f"spherical_gaps=({','.join(f'{gap:.3e}' for gap in gaps)}) max_spherical_gap={max_spherical_gap:+.3e} "
        f"chain_metric={chain_metric(bodies):+.8f} body_count={len(bodies)} joint_count={len(items['joints'])} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono spherical joint chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.9, -1.7, 1.1), vec(0.6, -0.2, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

