import argparse
import math
import pychrono.core as chrono

LENGTH = 0.4
WIDTH = 0.1
GRAVITY = 9.81
DEFAULT_STEP = 1.0e-3
JOINT_TYPE = "revolute"
AXES = [(0, 0, 1), (1, 1, 1), (1, 0, 0), (0, 0, 1)]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add(a, b):
    return chrono.ChVector3d(a.x + b.x, a.y + b.y, a.z + b.z)


def scale(a, factor):
    return chrono.ChVector3d(a.x * factor, a.y * factor, a.z * factor)


def joint_frame_at(point, axis):
    axis_v = vec(axis[0], axis[1], axis[2])
    axis_v.Normalize()
    z_axis = vec(0.0, 0.0, 1.0)
    dot = max(-1.0, min(1.0, z_axis.Dot(axis_v)))
    cross = z_axis.Cross(axis_v)
    if cross.Length() < 1.0e-12:
        rot = chrono.QUNIT if dot > 0.0 else chrono.QuatFromAngleX(math.pi)
    else:
        cross.Normalize()
        rot = chrono.QuatFromAngleAxis(math.acos(dot), cross)
    return chrono.ChFramed(point, rot)


def add_endpoint_marker(body, local, tint):
    marker = chrono.ChVisualShapeSphere(0.028)
    marker.SetColor(tint)
    body.AddVisualShape(marker, chrono.ChFramed(local))


def make_link(index, center, rotation):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(f"global_axis_revolute_link_{index}")
    body.SetPos(center)
    body.SetRot(rotation)
    body.GetVisualShape(0).SetColor(color(0.10, 0.38 + 0.10 * index, 0.75))
    add_endpoint_marker(body, vec(-0.5 * LENGTH, 0.0, 0.0), color(0.03, 0.03, 0.03))
    add_endpoint_marker(body, vec(0.5 * LENGTH, 0.0, 0.0), color(0.03, 0.03, 0.03))
    return body


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed_root_body")
    ground.SetFixed(True)
    ground.SetPos(vec(-0.5 * LENGTH, 0.0, 0.0))
    ground.EnableCollision(False)
    system.AddBody(ground)

    rotations = [
        chrono.QUNIT,
        chrono.QuatFromAngleY(0.5 * math.pi),
        chrono.QuatFromAngleZ(0.5 * math.pi),
        chrono.QuatFromAngleX(-0.5 * math.pi),
    ]
    directions = [vec(1, 0, 0), vec(0, 0, -1), vec(0, 1, 0), vec(1, 0, 0)]

    bodies = []
    joints = []
    previous = ground
    joint_point = vec(-0.5 * LENGTH, 0.0, 0.0)
    for index, (rotation, direction, axis) in enumerate(zip(rotations, directions, AXES)):
        center = add(joint_point, scale(direction, 0.5 * LENGTH))
        body = make_link(index, center, rotation)
        system.AddBody(body)

        joint = chrono.ChLinkLockRevolute()
        joint.SetName(f"revolute_joint_global_axis_{index}")
        joint.Initialize(body, previous, joint_frame_at(joint_point, axis))
        system.AddLink(joint)

        bodies.append(body)
        joints.append(joint)
        previous = body
        joint_point = add(joint_point, scale(direction, LENGTH))
    return system, {"bodies": bodies, "joints": joints, "axes": AXES}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    last = objects["bodies"][-1]
    tip = last.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    angles = [body.GetRot().GetCardanAnglesXYZ() for body in objects["bodies"]]
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"joint_type={JOINT_TYPE} joint_count={len(objects['joints'])} "
        f"last_position=({last.GetPos().x:+.5f},{last.GetPos().y:+.5f},{last.GetPos().z:+.5f}) "
        f"tip_position=({tip.x:+.5f},{tip.y:+.5f},{tip.z:+.5f}) "
        f"first_angle_z={angles[0].z:+.5f} last_angle_z={angles[-1].z:+.5f}"
    )


if __name__ == "__main__":
    main()
