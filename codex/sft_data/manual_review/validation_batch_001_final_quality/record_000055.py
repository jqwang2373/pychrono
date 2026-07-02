import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"

LENGTH = 0.4
WIDTH = 0.1
GRAVITY = 9.81
DEFAULT_STEP = 1.0e-3
JOINT_TYPE = "revolute"


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add(a, b):
    return chrono.ChVector3d(a.x + b.x, a.y + b.y, a.z + b.z)


def scale(a, s):
    return chrono.ChVector3d(a.x * s, a.y * s, a.z * s)


def joint_frame_at(point, axis):
    axis_v = vec(axis[0], axis[1], axis[2])
    axis_v.Normalize()
    z_axis = vec(0, 0, 1)
    dot = max(-1.0, min(1.0, z_axis.Dot(axis_v)))
    cross = z_axis.Cross(axis_v)
    if cross.Length() < 1e-12:
        rot = chrono.QUNIT if dot > 0 else chrono.QuatFromAngleX(math.pi)
    else:
        cross.Normalize()
        rot = chrono.QuatFromAngleAxis(math.acos(dot), cross)
    return chrono.ChFramed(point, rot)


def add_marker(body, local, tint):
    marker = chrono.ChVisualShapeSphere(0.028)
    marker.SetColor(tint)
    body.AddVisualShape(marker, chrono.ChFramed(local))


def make_link(index, center, rotation):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(f"revolute link {index}")
    body.SetPos(center)
    body.SetRot(rotation)
    body.GetVisualShape(0).SetColor(color(0.10, 0.38 + 0.10 * index, 0.75))
    add_marker(body, vec(-0.5 * LENGTH, 0, 0), color(0.03, 0.03, 0.03))
    add_marker(body, vec(0.5 * LENGTH, 0, 0), color(0.03, 0.03, 0.03))
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    ground.SetPos(vec(-0.5 * LENGTH, 0, 0))
    ground.EnableCollision(False)
    system.AddBody(ground)

    rotations = [chrono.QUNIT, chrono.QuatFromAngleY(0.5 * math.pi), chrono.QuatFromAngleZ(0.5 * math.pi), chrono.QuatFromAngleX(-0.5 * math.pi)]
    directions = [vec(1, 0, 0), vec(0, 0, -1), vec(0, 1, 0), vec(1, 0, 0)]
    axes = [(0, 0, 1), (1, 1, 1), (1, 0, 0), (0, 0, 1)]

    bodies = []
    joints = []
    previous = ground
    joint_point = vec(-0.5 * LENGTH, 0, 0)
    for i, (rot, direction, axis) in enumerate(zip(rotations, directions, axes)):
        center = add(joint_point, scale(direction, 0.5 * LENGTH))
        body = make_link(i, center, rot)
        system.AddBody(body)
        joint = chrono.ChLinkLockRevolute()
        joint.Initialize(body, previous, joint_frame_at(joint_point, axis))
        system.AddLink(joint)
        bodies.append(body)
        joints.append(joint)
        previous = body
        joint_point = add(joint_point, scale(direction, LENGTH))
    return system, {"bodies": bodies, "joints": joints, "axes": axes}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    last = items["bodies"][-1]
    tip = last.TransformPointLocalToParent(vec(0.5 * LENGTH, 0, 0))
    angles = [body.GetRot().GetCardanAnglesXYZ() for body in items["bodies"]]
    print(
        f"t={system.GetChTime():.4f} joint_type={JOINT_TYPE} joint_count={len(items['joints'])} "
        f"last_pos=({last.GetPos().x:+.5f},{last.GetPos().y:+.5f},{last.GetPos().z:+.5f}) "
        f"tip=({tip.x:+.5f},{tip.y:+.5f},{tip.z:+.5f}) "
        f"first_angle_z={angles[0].z:+.5f} last_angle_z={angles[-1].z:+.5f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono four-link revolute joint chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.8, 1.1, 2.4), vec(0.25, 0.1, -0.2))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "four ChLinkLockRevolute joints with global axes", vec(-0.45, 0.55, 0), color(0.05, 0.05, 0.05))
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
