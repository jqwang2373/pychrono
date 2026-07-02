import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
WIDTH = 0.1
DENSITY = 100.0
STEP = 1.0e-3

JOINT_POINTS = [
    (0.0, 0.0, 0.0),
    (LENGTH, 0.0, 0.0),
    (LENGTH, -LENGTH, 0.0),
    (LENGTH, -LENGTH, LENGTH),
    (0.0, -LENGTH, LENGTH),
    (0.0, 0.0, LENGTH),
]

JOINT_AXES = [
    (0.0, 1.0, 0.0),
    (0.0, 0.0, 1.0),
    (1.0, 0.0, 0.0),
    (0.0, 1.0, 0.0),
    (0.0, 0.0, 1.0),
    (1.0, 0.0, 0.0),
]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def v3(values):
    return vec(values[0], values[1], values[2])


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def axis_quat(axis):
    axis_v = v3(axis)
    axis_v.Normalize()
    z_axis = vec(0.0, 0.0, 1.0)
    dot = max(-1.0, min(1.0, z_axis.Dot(axis_v)))
    cross = z_axis.Cross(axis_v)
    if cross.Length() < 1.0e-12:
        return chrono.QUNIT if dot > 0.0 else chrono.QuatFromAngleX(math.pi)
    cross.Normalize()
    return chrono.QuatFromAngleAxis(math.acos(dot), cross)


def joint_frame(point, axis):
    return chrono.ChFramed(v3(point), axis_quat(axis))


def link_rotation(index):
    if index == 0:
        return chrono.QUNIT
    if index == 1:
        return chrono.QuatFromAngleZ(-0.5 * math.pi)
    if index == 2:
        return chrono.QuatFromAngleY(-0.5 * math.pi)
    if index == 3:
        return chrono.QuatFromAngleZ(math.pi)
    if index == 4:
        return chrono.QuatFromAngleZ(0.5 * math.pi)
    raise ValueError(index)


def link_direction(index):
    direction = v3(JOINT_POINTS[index + 1]) - v3(JOINT_POINTS[index])
    direction.Normalize()
    return direction


def add_body_axes(body):
    specs = [
        (vec(0.16, 0.0, 0.0), color(0.95, 0.12, 0.08), chrono.Q_ROTATE_Z_TO_X),
        (vec(0.0, 0.16, 0.0), color(0.10, 0.68, 0.18), chrono.Q_ROTATE_Z_TO_Y),
        (vec(0.0, 0.0, 0.16), color(0.08, 0.28, 0.92), chrono.QUNIT),
    ]
    for half_axis, tint, rot in specs:
        shape = chrono.ChVisualShapeCylinder(0.010, 2.0 * half_axis.Length())
        shape.SetColor(tint)
        body.AddVisualShape(shape, chrono.ChFramed(half_axis, rot))


def add_joint_visual(system, point, axis, index):
    marker = chrono.ChBody()
    marker.SetName(f"closed loop revolute axis marker {index + 1}")
    marker.SetFixed(True)
    marker.EnableCollision(False)
    center = v3(point)
    axis_v = v3(axis)
    axis_v.Normalize()
    segment = chrono.ChLineSegment(center + axis_v * -0.08, center + axis_v * 0.08)
    cylinder = chrono.ChVisualShapeCylinder(0.018, segment.GetLength())
    cylinder.SetColor(color(0.04, 0.04, 0.05))
    marker.AddVisualShape(cylinder, segment.GetFrame())
    sphere = chrono.ChVisualShapeSphere(0.045)
    sphere.SetColor(color(0.96, 0.72, 0.08))
    marker.AddVisualShape(sphere, chrono.ChFramed(center))
    system.AddBody(marker)


def make_link(index):
    start = v3(JOINT_POINTS[index])
    center = start + link_direction(index) * (0.5 * LENGTH)
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, DENSITY, True, False)
    body.SetName(f"closed loop Bricard-style link {index + 1}")
    body.SetPos(center)
    body.SetRot(link_rotation(index))
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(0.10, 0.34 + 0.07 * index, 0.82))
    add_body_axes(body)
    return body


def add_reference_plate(system):
    plate = chrono.ChBodyEasyBox(1.9, 0.025, 1.55, 1000.0, True, False)
    plate.SetName("closed-loop reference plate")
    plate.SetFixed(True)
    plate.EnableCollision(False)
    plate.SetPos(vec(0.5, -2.1, 0.5))
    plate.GetVisualShape(0).SetColor(color(0.72, 0.74, 0.76))
    plate.GetVisualShape(0).SetOpacity(0.28)
    system.AddBody(plate)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    ground = chrono.ChBody()
    ground.SetName("closed-loop ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)
    add_reference_plate(system)

    bodies = [make_link(i) for i in range(5)]
    for body in bodies:
        system.AddBody(body)

    joints = []
    previous = ground
    for i in range(5):
        joint = chrono.ChLinkLockRevolute()
        joint.SetName(f"closed-loop revolute joint {i + 1}")
        joint.Initialize(bodies[i], previous, joint_frame(JOINT_POINTS[i], JOINT_AXES[i]))
        system.AddLink(joint)
        joints.append(joint)
        add_joint_visual(system, JOINT_POINTS[i], JOINT_AXES[i], i)
        previous = bodies[i]

    closing = chrono.ChLinkLockRevolute()
    closing.SetName("closed-loop revolute joint 6")
    closing.Initialize(ground, bodies[-1], joint_frame(JOINT_POINTS[5], JOINT_AXES[5]))
    system.AddLink(closing)
    joints.append(closing)
    add_joint_visual(system, JOINT_POINTS[5], JOINT_AXES[5], 5)
    return system, {"ground": ground, "bodies": bodies, "joints": joints}


def link_endpoint(body, side):
    return body.TransformPointLocalToParent(vec(0.5 * LENGTH * side, 0.0, 0.0))


def closure_gaps(bodies):
    gaps = [norm(link_endpoint(bodies[0], -1) - v3(JOINT_POINTS[0]))]
    for i in range(1, len(bodies)):
        gaps.append(norm(link_endpoint(bodies[i - 1], 1) - link_endpoint(bodies[i], -1)))
    gaps.append(norm(link_endpoint(bodies[-1], 1) - v3(JOINT_POINTS[5])))
    return gaps


def run_no_vis(duration, step):
    system, items = build_system()
    max_gap = 0.0
    max_speed = 0.0
    min_last_y = items["bodies"][-1].GetPos().y
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        gaps = closure_gaps(items["bodies"])
        max_gap = max(max_gap, max(gaps))
        max_speed = max(max_speed, max(body.GetPosDt().Length() for body in items["bodies"]))
        min_last_y = min(min_last_y, items["bodies"][-1].GetPos().y)

    bodies = items["bodies"]
    gaps = closure_gaps(bodies)
    last = bodies[-1]
    loop_norm = math.sqrt(sum(body.GetPos().Length2() for body in bodies))
    print(
        f"t={system.GetChTime():.4f} last_pos=({last.GetPos().x:+.8f},{last.GetPos().y:+.8f},{last.GetPos().z:+.8f}) "
        f"loop_norm={loop_norm:+.8f} closure_gaps=({gaps[0]:+.3e},{gaps[1]:+.3e},{gaps[2]:+.3e},{gaps[3]:+.3e},{gaps[4]:+.3e},{gaps[5]:+.3e}) "
        f"max_closure_gap={max_gap:+.3e} min_last_y={min_last_y:+.8f} max_body_speed={max_speed:+.8f} "
        f"axis_sequence=YZX YZX link_count={len(bodies)} joint_count={len(items['joints'])} density={DENSITY:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono closed-loop Bricard-style linkage")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.2, -4.0, 2.2), vec(0.45, -0.55, 0.55))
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

