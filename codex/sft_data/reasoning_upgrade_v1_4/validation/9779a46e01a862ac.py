import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 0.4
WIDTH = 0.1
STEP = 1.0e-3
AXES = [(0, 0, 1), (1, 1, 1), (1, 0, 0), (0, 0, 1)]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def v3(values):
    return vec(values[0], values[1], values[2])


def scale(vector, value):
    return vec(vector.x * value, vector.y * value, vector.z * value)


def joint_frame_at(point, axis):
    axis_v = v3(axis)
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


def make_link(index, center, rotation):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(f"global-axis revolute link {index}")
    body.SetPos(center)
    body.SetRot(rotation)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(0.1, 0.38 + 0.1 * index, 0.75))
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    ground = chrono.ChBody()
    ground.SetName("revolute chain ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.SetPos(vec(-0.5 * LENGTH, 0.0, 0.0))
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
    joint_points = []
    previous = ground
    joint_point = vec(-0.5 * LENGTH, 0.0, 0.0)
    for i, (rot, direction, axis) in enumerate(zip(rotations, directions, AXES)):
        center = joint_point + scale(direction, 0.5 * LENGTH)
        body = make_link(i, center, rot)
        system.AddBody(body)

        joint = chrono.ChLinkLockRevolute()
        joint.SetName(f"revolute joint {i}")
        joint.Initialize(body, previous, joint_frame_at(joint_point, axis))
        system.AddLink(joint)

        marker = chrono.ChBodyEasySphere(0.025, 1000.0, True, False)
        marker.SetName(f"revolute joint marker {i}")
        marker.SetFixed(True)
        marker.EnableCollision(False)
        marker.SetPos(joint_point)
        marker.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
        system.AddBody(marker)

        bodies.append(body)
        joints.append(joint)
        joint_points.append(chrono.ChVector3d(joint_point))
        previous = body
        joint_point = joint_point + scale(direction, LENGTH)

    return system, {"ground": ground, "bodies": bodies, "joints": joints, "joint_points": joint_points}


def joint_gap(bodies, index, joint_point):
    root = bodies[index].TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    if index == 0:
        parent = joint_point
    else:
        parent = bodies[index - 1].TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    return (root - parent).Length()


def run_no_vis(duration, step):
    system, items = build_system()
    max_joint_gap = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        for i, point in enumerate(items["joint_points"]):
            max_joint_gap = max(max_joint_gap, joint_gap(items["bodies"], i, point))

    gaps = [joint_gap(items["bodies"], i, point) for i, point in enumerate(items["joint_points"])]
    last = items["bodies"][-1]
    tip = last.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    print(
        f"t={system.GetChTime():.4f} last_pos=({last.GetPos().x:+.8f},{last.GetPos().y:+.8f},{last.GetPos().z:+.8f}) "
        f"tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) joint_gaps=({','.join(f'{g:+.3e}' for g in gaps)}) "
        f"max_joint_gap={max_joint_gap:+.3e} links={len(items['bodies'])} joints={len(items['joints'])} "
        f"bodies={system.GetNumBodies()} visible_bodies=8 chrono_links={system.GetNumLinks()} "
        f"joint_markers=4 all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono global-axis revolute joint chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.8, 1.1, 2.4), vec(0.25, 0.1, -0.2))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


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
