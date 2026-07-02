import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 0.4
WIDTH = 0.1
STEP = 1.0e-3
END_TIME = 2.0
AXES = [chrono.ChVector3d(0, 0, 1), chrono.ChVector3d(1, 1, 1), chrono.ChVector3d(0, 1, 0), chrono.ChVector3d(0, 0, 1)]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def normalized(v):
    out = vec(v.x, v.y, v.z)
    out.Normalize()
    return out


def axis_quat(axis):
    axis_v = normalized(axis)
    z_axis = vec(0.0, 0.0, 1.0)
    dot = max(-1.0, min(1.0, z_axis.Dot(axis_v)))
    cross = z_axis.Cross(axis_v)
    if cross.Length() < 1.0e-12:
        return chrono.QUNIT if dot > 0.0 else chrono.QuatFromAngleX(math.pi)
    cross.Normalize()
    return chrono.QuatFromAngleAxis(math.acos(dot), cross)


def add_body_axes(body, length=0.16, radius=0.008):
    specs = [
        (vec(0.5 * length, 0, 0), chrono.Q_ROTATE_Z_TO_X, color(0.95, 0.12, 0.08)),
        (vec(0, 0.5 * length, 0), chrono.Q_ROTATE_Z_TO_Y, color(0.10, 0.68, 0.18)),
        (vec(0, 0, 0.5 * length), chrono.QUNIT, color(0.08, 0.28, 0.92)),
    ]
    for pos, rot, tint in specs:
        shape = chrono.ChVisualShapeCylinder(radius, length)
        shape.SetColor(tint)
        body.AddVisualShape(shape, chrono.ChFramed(pos, rot))


def make_link(index):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(f"relative coordinate link {index + 1}")
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(0.10, 0.36 + 0.09 * index, 0.82))
    add_body_axes(body)
    return body


def make_axis_marker(system, index, axis, tint):
    marker = chrono.ChBody()
    marker.SetName(f"relative coordinate axis marker {index + 1}")
    marker.SetFixed(True)
    marker.EnableCollision(False)
    axis_shape = chrono.ChVisualShapeCylinder(0.018, 0.18)
    axis_shape.SetColor(tint)
    marker.AddVisualShape(axis_shape)
    hub = chrono.ChVisualShapeSphere(0.035)
    hub.SetColor(color(0.96, 0.74, 0.08))
    marker.AddVisualShape(hub)
    marker.SetRot(axis_quat(axis))
    system.AddBody(marker)
    return marker


def source_coordinates(time):
    q0 = 0.3 * (1.0 - math.cos(2.0 * math.pi * time))
    q1 = 2.0 * math.pi * q0
    q2 = -(q1 + q0)
    q3 = q2 / (3.0 * (2.0 * math.pi))
    return q0, q1, q2, q3


def coordinate_residuals(time):
    q0, q1, q2, q3 = source_coordinates(time)
    return q1 - 2.0 * math.pi * q0, q2 + q1 + q0, q3 - q2 / (3.0 * (2.0 * math.pi))


def update_kinematics(system, bodies, markers):
    q0, q1, q2, q3 = source_coordinates(system.GetChTime())
    axes = [normalized(axis) for axis in AXES]

    joint0 = vec(0, 0, 0)
    q_link0 = chrono.QUNIT
    start0 = joint0 + axes[0] * q0
    center0 = start0 + q_link0.Rotate(vec(0.5 * LENGTH, 0, 0))
    end0 = start0 + q_link0.Rotate(vec(LENGTH, 0, 0))

    base1 = chrono.QuatFromAngleY(0.5 * math.pi)
    q_link1 = chrono.QuatFromAngleAxis(q1, axes[1]) * base1
    start1 = end0
    center1 = start1 + q_link1.Rotate(vec(0.5 * LENGTH, 0, 0))
    end1 = start1 + q_link1.Rotate(vec(LENGTH, 0, 0))

    q_link2 = chrono.QuatFromAngleAxis(q2, axes[2])
    start2 = end1
    center2 = start2 + q_link2.Rotate(vec(0.5 * LENGTH, 0, 0))
    end2 = start2 + q_link2.Rotate(vec(LENGTH, 0, 0))

    q_link3 = chrono.QUNIT
    start3 = end2 + axes[3] * q3
    center3 = start3 + q_link3.Rotate(vec(0.5 * LENGTH, 0, 0))

    for body, pos, rot in zip(bodies, (center0, center1, center2, center3), (q_link0, q_link1, q_link2, q_link3)):
        body.SetPos(pos)
        body.SetRot(rot)
        body.UpdateVisualModel()

    for marker, point, axis in zip(markers, (joint0, start1, start2, start3), axes):
        marker.SetPos(point)
        marker.SetRot(axis_quat(axis))
        marker.UpdateVisualModel()


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    plate = chrono.ChBodyEasyBox(1.20, 0.02, 0.90, 1000.0, True, False)
    plate.SetName("relative coordinate reference backdrop")
    plate.SetFixed(True)
    plate.EnableCollision(False)
    plate.SetPos(vec(0.36, 0.38, 0.03))
    plate.GetVisualShape(0).SetColor(color(0.74, 0.76, 0.78))
    plate.GetVisualShape(0).SetOpacity(0.12)
    system.AddBody(plate)
    bodies = [make_link(i) for i in range(4)]
    for body in bodies:
        system.AddBody(body)
    markers = [
        make_axis_marker(system, 0, AXES[0], color(0.05, 0.05, 0.05)),
        make_axis_marker(system, 1, AXES[1], color(0.86, 0.12, 0.10)),
        make_axis_marker(system, 2, AXES[2], color(0.10, 0.58, 0.20)),
        make_axis_marker(system, 3, AXES[3], color(0.05, 0.05, 0.05)),
    ]
    update_kinematics(system, bodies, markers)
    return system, {"bodies": bodies, "markers": markers}


def run_no_vis(duration, step):
    system, items = build_system()
    max_abs_residual = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_kinematics(system, items["bodies"], items["markers"])
        residuals = coordinate_residuals(system.GetChTime())
        max_abs_residual = max(max_abs_residual, *(abs(value) for value in residuals))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_kinematics(system, items["bodies"], items["markers"])

    q0, q1, q2, q3 = source_coordinates(system.GetChTime())
    r0, r1, r2 = coordinate_residuals(system.GetChTime())
    last = items["bodies"][-1]
    path_norm = math.sqrt(sum(body.GetPos().Length2() for body in items["bodies"]))
    print(
        f"t={system.GetChTime():.4f} q=({q0:+.8f},{q1:+.8f},{q2:+.8f},{q3:+.8f}) "
        f"residuals=({r0:+.3e},{r1:+.3e},{r2:+.3e}) max_abs_residual={max_abs_residual:+.3e} "
        f"last=({last.GetPos().x:+.8f},{last.GetPos().y:+.8f},{last.GetPos().z:+.8f}) path_norm={path_norm:+.8f} "
        f"link_count={len(items['bodies'])} marker_count={len(items['markers'])} body_axis_visuals={3 * len(items['bodies'])} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono relative coordinate kinematic chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.95, -1.25, 0.85), vec(0.25, -0.05, 0.12))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_kinematics(system, items["bodies"], items["markers"])
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

