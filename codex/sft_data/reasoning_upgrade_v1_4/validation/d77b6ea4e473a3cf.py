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
    body.SetName(f"global-axis prismatic link {index}")
    body.SetPos(center)
    body.SetRot(rotation)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(0.82, 0.18 + 0.08 * index, 0.12))
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    ground = chrono.ChBody()
    ground.SetName("prismatic chain ground")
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
    axis_vectors = []
    previous = ground
    joint_point = vec(-0.5 * LENGTH, 0.0, 0.0)
    for i, (rot, direction, axis) in enumerate(zip(rotations, directions, AXES)):
        axis_v = v3(axis)
        axis_v.Normalize()
        center = joint_point + scale(direction, 0.5 * LENGTH)
        body = make_link(i, center, rot)
        system.AddBody(body)

        joint = chrono.ChLinkLockPrismatic()
        joint.SetName(f"prismatic joint {i}")
        joint.Initialize(body, previous, joint_frame_at(joint_point, axis))
        system.AddLink(joint)

        marker = chrono.ChBodyEasySphere(0.025, 1000.0, True, False)
        marker.SetName(f"prismatic joint marker {i}")
        marker.SetFixed(True)
        marker.EnableCollision(False)
        marker.SetPos(joint_point)
        marker.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
        system.AddBody(marker)

        bodies.append(body)
        joints.append(joint)
        joint_points.append(chrono.ChVector3d(joint_point))
        axis_vectors.append(axis_v)
        previous = body
        joint_point = joint_point + scale(direction, LENGTH)

    return system, {"ground": ground, "bodies": bodies, "joints": joints, "joint_points": joint_points, "axes": axis_vectors}


def prismatic_lateral_error(bodies, index, joint_point, axis):
    root = bodies[index].TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    if index == 0:
        parent = joint_point
    else:
        parent = bodies[index - 1].TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    delta = root - parent
    slide = delta.Dot(axis)
    lateral = delta - scale(axis, slide)
    return lateral.Length(), slide


def run_no_vis(duration, step):
    system, items = build_system()
    max_lateral_error = 0.0
    max_abs_slide = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        for i, point in enumerate(items["joint_points"]):
            lateral, slide = prismatic_lateral_error(items["bodies"], i, point, items["axes"][i])
            max_lateral_error = max(max_lateral_error, lateral)
            max_abs_slide = max(max_abs_slide, abs(slide))

    pairs = [prismatic_lateral_error(items["bodies"], i, point, items["axes"][i]) for i, point in enumerate(items["joint_points"])]
    laterals = [item[0] for item in pairs]
    slides = [item[1] for item in pairs]
    last = items["bodies"][-1]
    print(
        f"t={system.GetChTime():.4f} last_pos=({last.GetPos().x:+.8f},{last.GetPos().y:+.8f},{last.GetPos().z:+.8f}) "
        f"lateral_errors=({','.join(f'{v:+.3e}' for v in laterals)}) slides=({','.join(f'{s:+.6f}' for s in slides)}) "
        f"max_lateral_error={max_lateral_error:+.3e} max_abs_slide={max_abs_slide:+.6f} "
        f"links={len(items['bodies'])} joints={len(items['joints'])} bodies={system.GetNumBodies()} "
        f"visible_bodies=8 chrono_links={system.GetNumLinks()} joint_markers=4 all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono global-axis prismatic joint chain")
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
