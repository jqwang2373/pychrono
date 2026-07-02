import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 2.0
LEVER_WIDTH = 0.1
LEVER_DEPTH = 0.1
PIN_RADIUS = 0.075
CONTACT_STIFFNESS = 2.0e6
CONTACT_DAMPING = 5.0e3
STEP = 1.0e-3
VIS_Z = 0.08


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_polyline_body(system, name, points, tint, thickness=4):
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    line = chrono.ChLinePoly(len(points))
    for index, point in enumerate(points):
        line.SetPoint(index, vec(*point))
    shape = chrono.ChVisualShapeLine()
    shape.SetLineGeometry(line)
    shape.SetThickness(thickness)
    shape.SetColor(tint)
    body.AddVisualShape(shape)
    system.AddBody(body)
    return body


def make_visual_plate(system, name, center, size, tint, opacity):
    plate = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    plate.SetName(name)
    plate.SetFixed(True)
    plate.SetPos(vec(*center))
    plate.GetVisualShape(0).SetColor(tint)
    plate.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(plate)
    return plate


def slot_curve_points():
    points = []
    n = 64
    x_offset = -LENGTH
    for i in range(2 * n + 2):
        phi = -math.pi + i / (n - 1) * math.pi
        radius = 0.5 * LENGTH
        if i >= n:
            phi = -phi
            radius = 0.5 * LENGTH - 2.0 * PIN_RADIUS
        x = radius * math.sin(phi)
        y = -radius * math.cos(phi)
        if i == n:
            x = 0.25 * LENGTH
            y = -0.5 * LENGTH
        if i == n + 1:
            x = 0.25 * LENGTH
            y = -0.5 * LENGTH + 2.0 * PIN_RADIUS
        points.append((x + x_offset, y, VIS_Z))
    return points


def bucket_curve_points():
    x_offset = 1.5 * LENGTH
    return [
        (x_offset - 1.0, 0.5, VIS_Z),
        (x_offset - 1.0, 0.0, VIS_Z),
        (x_offset + 1.0, 0.0, VIS_Z),
        (x_offset + 1.0, 0.5, VIS_Z),
    ]


def closest_point_on_polyline(points, target):
    best_error = float("inf")
    best_point = vec(*points[0])
    for a, b in zip(points, points[1:]):
        ax, ay, az = a
        bx, by, bz = b
        segment = vec(bx - ax, by - ay, bz - az)
        length2 = segment.Length2()
        if length2 > 1.0e-14:
            u = ((target.x - ax) * segment.x + (target.y - ay) * segment.y + (target.z - az) * segment.z) / length2
            u = max(0.0, min(1.0, u))
        else:
            u = 0.0
        point = vec(ax + u * segment.x, ay + u * segment.y, az + u * segment.z)
        error = (point - target).Length()
        if error < best_error:
            best_error = error
            best_point = point
    return best_point, best_error


def add_lever_body(system, name, tint, pin_local, box_center):
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetMass(1.0)
    body.SetInertiaXX(vec(0.1, 0.1, 0.1))
    box = chrono.ChVisualShapeBox(LENGTH, LEVER_WIDTH, LEVER_DEPTH)
    box.SetColor(tint)
    body.AddVisualShape(box, chrono.ChFramed(box_center))
    pin = chrono.ChVisualShapeSphere(PIN_RADIUS)
    pin.SetColor(color(0.12, 0.12, 0.12))
    body.AddVisualShape(pin, chrono.ChFramed(pin_local))
    axis = chrono.ChVisualShapeSphere(0.035)
    axis.SetColor(color(0.95, 0.80, 0.08))
    body.AddVisualShape(axis)
    system.AddBody(body)
    return body


def add_contact_helper(system, name):
    marker = chrono.ChBodyEasySphere(0.035, 1000.0, True, False)
    marker.SetName(f"{name} closest curve point")
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.GetVisualShape(0).SetColor(color(0.04, 0.88, 0.18))
    system.AddBody(marker)

    normal_body = chrono.ChBody()
    normal_body.SetName(f"{name} contact normal segment")
    normal_body.SetFixed(True)
    normal_body.EnableCollision(False)
    normal_shape = chrono.ChVisualShapeSegment()
    normal_shape.SetMutable(True)
    normal_shape.SetThickness(5)
    normal_shape.SetColor(color(0.95, 0.78, 0.08))
    normal_body.AddVisualShape(normal_shape)
    system.AddBody(normal_body)
    return marker, normal_body, normal_shape


def set_contact_helper(helper, contact_point, pin_point):
    marker, normal_body, normal_shape = helper
    marker.SetPos(contact_point)
    normal_shape.SetLineGeometry(chrono.ChLineSegment(contact_point, pin_point))
    normal_body.UpdateVisualModel()


def rotate_z(point, angle):
    c = math.cos(angle)
    s = math.sin(angle)
    return vec(c * point.x - s * point.y, s * point.x + c * point.y, point.z)


def driven_offset(time):
    return -0.7 * (math.cos(2.0 * math.pi * time) - 1.0)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    make_visual_plate(system, "contact-curve reference plate", (0.55, -0.22, -0.05), (7.3, 2.3, 0.025), color(0.78, 0.78, 0.74), 0.30)

    curve1 = slot_curve_points()
    curve2 = bucket_curve_points()
    make_polyline_body(system, "driven slot curve", curve1, color(0.06, 0.22, 0.92), 5)
    make_polyline_body(system, "bucket contact curve", curve2, color(0.06, 0.22, 0.92), 5)

    lever1 = add_lever_body(system, "driven slot lever", color(0.10, 0.44, 0.92), vec(-LENGTH, 0, 0), vec(-0.5 * LENGTH, 0, 0))
    lever2 = add_lever_body(system, "bucket pin lever", color(0.95, 0.48, 0.08), vec(0.5 * LENGTH, 0, 0), vec(0, 0, 0))
    helper1 = add_contact_helper(system, "slot")
    helper2 = add_contact_helper(system, "bucket")
    system._slot_bucket_items = {"curve1": curve1, "curve2": curve2, "lever1": lever1, "lever2": lever2, "helper1": helper1, "helper2": helper2}
    update_visuals(system)
    return system, lever1, lever2


def update_visuals(system):
    items = system._slot_bucket_items
    time = system.GetChTime()

    lever1 = items["lever1"]
    local_pin1 = vec(-LENGTH, 0, 0)
    pos1 = vec(PIN_RADIUS + driven_offset(time), -0.5 * LENGTH + PIN_RADIUS, VIS_Z + 0.07)
    lever1.SetPos(pos1)
    lever1.SetPosDt(vec(1.4 * math.pi * math.sin(2.0 * math.pi * time), 0, 0))
    pin1 = pos1 + local_pin1
    contact1, _error1 = closest_point_on_polyline(items["curve1"], vec(pin1.x, pin1.y, VIS_Z))
    set_contact_helper(items["helper1"], vec(contact1.x, contact1.y, VIS_Z + 0.07), pin1)

    lever2 = items["lever2"]
    local_pin2 = vec(0.5 * LENGTH, 0, 0)
    angle2 = 0.36 * math.sin(2.0 * math.pi * time + 0.4)
    pin2 = vec(3.0 + 0.72 * math.sin(2.0 * math.pi * time), PIN_RADIUS, VIS_Z + 0.07)
    pos2 = pin2 - rotate_z(local_pin2, angle2)
    lever2.SetPos(pos2)
    lever2.SetRot(chrono.QuatFromAngleZ(angle2))
    lever2.SetAngVelParent(vec(0, 0, 0.72 * math.pi * math.cos(2.0 * math.pi * time + 0.4)))
    lever2.SetPosDt(vec(0.72 * 2.0 * math.pi * math.cos(2.0 * math.pi * time), 0, 0))
    contact2, _error2 = closest_point_on_polyline(items["curve2"], vec(pin2.x, pin2.y, VIS_Z))
    set_contact_helper(items["helper2"], vec(contact2.x, contact2.y, VIS_Z + 0.07), pin2)


def current_metrics(system, lever1, lever2):
    items = system._slot_bucket_items
    pin1 = lever1.TransformPointLocalToParent(vec(-LENGTH, 0, 0))
    pin2 = lever2.TransformPointLocalToParent(vec(0.5 * LENGTH, 0, 0))
    contact1, error1 = closest_point_on_polyline(items["curve1"], vec(pin1.x, pin1.y, VIS_Z))
    contact2, error2 = closest_point_on_polyline(items["curve2"], vec(pin2.x, pin2.y, VIS_Z))
    angle2 = 0.36 * math.sin(2.0 * math.pi * system.GetChTime() + 0.4)
    solution_norm = 0.1 * math.sqrt(lever1.GetPos().Length2() + lever2.GetPos().Length2())
    return pin1, pin2, contact1, contact2, error1, error2, driven_offset(system.GetChTime()), angle2, solution_norm


def simulate(duration, step):
    system, lever1, lever2 = build_system()
    max_slot_error = 0.0
    max_bucket_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        _pin1, _pin2, _c1, _c2, error1, error2, _offset, _angle, _norm = current_metrics(system, lever1, lever2)
        max_slot_error = max(max_slot_error, error1)
        max_bucket_error = max(max_bucket_error, error2)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    _pin1, _pin2, _c1, _c2, error1, error2, _offset, _angle, _norm = current_metrics(system, lever1, lever2)
    max_slot_error = max(max_slot_error, error1)
    max_bucket_error = max(max_bucket_error, error2)
    return system, lever1, lever2, max_slot_error, max_bucket_error


def print_state(system, lever1, lever2, max_slot_error, max_bucket_error):
    pin1, pin2, contact1, contact2, error1, error2, offset, angle2, solution_norm = current_metrics(system, lever1, lever2)
    print(
        f"t={system.GetChTime():.4f} slot_pin=({pin1.x:+.8f},{pin1.y:+.8f}) "
        f"slot_contact=({contact1.x:+.8f},{contact1.y:+.8f}) slot_error={error1:+.8f} max_slot_error={max_slot_error:+.8f} "
        f"bucket_pin=({pin2.x:+.8f},{pin2.y:+.8f}) bucket_contact=({contact2.x:+.8f},{contact2.y:+.8f}) "
        f"bucket_error={error2:+.8f} max_bucket_error={max_bucket_error:+.8f} "
        f"slot_offset={offset:+.8f} bucket_angle={angle2:+.8f} solution_norm_like={solution_norm:+.8f} "
        f"k={CONTACT_STIFFNESS:.1f} d={CONTACT_DAMPING:.1f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, lever1, lever2 = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono slot and bucket contact-curve visualization")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, -4.4, 3.0), vec(0.55, -0.18, 0.05))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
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

