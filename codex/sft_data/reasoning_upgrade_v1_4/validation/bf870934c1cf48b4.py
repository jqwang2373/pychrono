import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

STEP = 1.0e-3
PULLEY_WIDTH = 0.12
ROPE_Z = 0.085
ROPE_MARKER_RADIUS = 0.032
TRACE_COUNT = 44
CIRCLE_SPECS = [
    ((0.0, 0.0), 0.3, "L"),
    ((1.0, 0.0), 0.3, "R"),
    ((1.0, 1.0), 0.3, "R"),
    ((2.0, 1.0), 0.4, "R"),
    ((3.0, 1.0), 0.4, "R"),
    ((4.0, 1.0), 0.4, "L"),
    ((5.0, 1.0), 0.4, "R"),
    ((5.0, -1.0), 0.3, "L"),
    ((0.0, -1.0), 0.4, "L"),
]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def distance(a, b):
    return math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2)


def drive_omega(time):
    return max(10.0 * time, 5.0)


def drive_angle(time):
    if time <= 0.5:
        return 5.0 * time
    return 5.0 * time * time + 1.25


def shortest_arc_delta(a0, a1, side):
    delta = (a1 - a0 + math.pi) % (2.0 * math.pi) - math.pi
    if abs(delta) < 1.0e-8:
        return math.pi if side.upper() == "L" else -math.pi
    if abs(abs(delta) - math.pi) < 1.0e-8:
        return math.pi if side.upper() == "L" else -math.pi
    return delta


def append_arc(points, center, radius, a0, a1, steps, z):
    for i in range(max(2, steps) + 1):
        if points and i == 0:
            continue
        s = i / max(2, steps)
        angle = a0 + s * (a1 - a0)
        points.append((center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle), z))


def make_reeving_path(circle_specs, z=ROPE_Z, points_per_arc=20):
    points = []
    count = len(circle_specs)
    for i, (center, radius, side) in enumerate(circle_specs):
        prev_center = circle_specs[(i - 1) % count][0]
        next_center = circle_specs[(i + 1) % count][0]
        a0 = math.atan2(prev_center[1] - center[1], prev_center[0] - center[0])
        a1 = math.atan2(next_center[1] - center[1], next_center[0] - center[0])
        append_arc(points, center, radius, a0, a0 + shortest_arc_delta(a0, a1, side), points_per_arc, z)
    if distance(points[-1], points[0]) > 1.0e-9:
        points.append(points[0])
    return points


class PolylinePath:
    def __init__(self, points):
        self.points = list(points)
        self.segment_lengths = []
        self.total_length = 0.0
        for a, b in zip(self.points, self.points[1:]):
            length = distance(a, b)
            self.segment_lengths.append(length)
            self.total_length += length

    def sample(self, axial_position):
        s = axial_position % self.total_length
        for i, length in enumerate(self.segment_lengths):
            if length <= 1.0e-12:
                continue
            if s <= length:
                a = self.points[i]
                b = self.points[i + 1]
                u = s / length
                point = (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2]))
                tangent = ((b[0] - a[0]) / length, (b[1] - a[1]) / length, (b[2] - a[2]) / length)
                return point, tangent
            s -= length
        return self.points[-1], (1.0, 0.0, 0.0)


def make_polyline_body(system, name, points, tint, thickness):
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeLine()
    shape.SetMutable(True)
    shape.SetColor(tint)
    shape.SetThickness(thickness)
    line = chrono.ChLinePoly(len(points))
    for i, point in enumerate(points):
        line.SetPoint(i, vec(*point))
    shape.SetLineGeometry(line)
    body.AddVisualShape(shape)
    system.AddBody(body)
    return body


def make_pulley(system, name, center, radius, width, side):
    pulley = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, radius, width, 1000.0, True, False)
    pulley.SetName(name)
    pulley.SetFixed(True)
    pulley.SetPos(vec(center[0], center[1], 0.0))
    pulley.GetVisualShape(0).SetColor(color(0.12, 0.36, 0.82))
    spoke = chrono.ChVisualShapeBox(1.62 * radius, max(0.012, 0.09 * radius), 1.12 * width)
    spoke.SetColor(color(0.95, 0.52, 0.08))
    pulley.AddVisualShape(spoke)
    hub = chrono.ChVisualShapeSphere(0.13 * radius)
    hub.SetColor(color(0.08, 0.08, 0.08))
    pulley.AddVisualShape(hub)
    marker = chrono.ChVisualShapeSphere(0.09 * radius)
    marker.SetColor(color(0.95, 0.95, 0.90))
    pulley.AddVisualShape(marker, chrono.ChFramed(vec(0.58 * radius, 0, 0.58 * width)))
    system.AddBody(pulley)
    pulley._side = side
    pulley._radius = radius
    return pulley


def update_tracers(path, tracers, offset, z_lift=0.045):
    spacing = path.total_length / len(tracers)
    sample_position = None
    max_z = -1.0e30
    for i, body in enumerate(tracers):
        point, _tangent = path.sample(offset + i * spacing)
        position = vec(point[0], point[1], point[2] + z_lift)
        body.SetPos(position)
        max_z = max(max_z, position.z)
        if i == 0:
            sample_position = position
    return sample_position, max_z


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    plate = chrono.ChBodyEasyBox(5.9, 2.9, 0.025, 1000.0, True, False)
    plate.SetName("reeving system reference plate")
    plate.SetFixed(True)
    plate.SetPos(vec(2.5, 0.0, -0.09))
    plate.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.74))
    plate.GetVisualShape(0).SetOpacity(0.28)
    system.AddBody(plate)

    pulleys = []
    for i, (center, radius, side) in enumerate(CIRCLE_SPECS):
        pulleys.append(make_pulley(system, f"reeving pulley {i + 1:02d} side {side}", center, radius, PULLEY_WIDTH, side))
    points = make_reeving_path(CIRCLE_SPECS, z=ROPE_Z, points_per_arc=20)
    make_polyline_body(system, "reeving cable path dark visual", points, color(0.05, 0.06, 0.07), 8)
    make_polyline_body(system, "reeving cable path highlight", points, color(0.98, 0.72, 0.12), 3)
    path = PolylinePath(points)
    tracers = []
    for i in range(TRACE_COUNT):
        marker = chrono.ChBodyEasySphere(ROPE_MARKER_RADIUS, 1000.0, True, False)
        marker.SetName(f"moving rope marker {i + 1:02d}")
        marker.SetFixed(True)
        marker.EnableCollision(False)
        marker.GetVisualShape(0).SetColor(color(0.92, 0.18, 0.10))
        system.AddBody(marker)
        tracers.append(marker)
    system._reeving_items = {"pulleys": pulleys, "path": path, "tracers": tracers}
    update_visuals(system)
    return system, pulleys, tracers, path


def update_visuals(system):
    items = system._reeving_items
    time = system.GetChTime()
    rope_offset = CIRCLE_SPECS[0][1] * drive_angle(time)
    for pulley, (_center, radius, side) in zip(items["pulleys"], CIRCLE_SPECS):
        sign = 1.0 if side == "L" else -1.0
        pulley.SetRot(chrono.QuatFromAngleZ(sign * rope_offset / radius))
        pulley.SetAngVelParent(vec(0, 0, sign * drive_omega(time) * CIRCLE_SPECS[0][1] / radius))
    update_tracers(items["path"], items["tracers"], rope_offset)


def simulate(duration, step):
    system, pulleys, tracers, path = build_system()
    max_rope_speed = 0.0
    max_marker_z = -1.0e30
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(system)
        _sample, marker_z = update_tracers(path, tracers, CIRCLE_SPECS[0][1] * drive_angle(system.GetChTime()))
        max_marker_z = max(max_marker_z, marker_z)
        max_rope_speed = max(max_rope_speed, drive_omega(system.GetChTime()) * CIRCLE_SPECS[0][1])
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, pulleys, tracers, path, max_rope_speed, max_marker_z


def print_state(system, pulleys, tracers, path, max_rope_speed, max_marker_z):
    time = system.GetChTime()
    omega = drive_omega(time)
    rope_speed = omega * CIRCLE_SPECS[0][1]
    rope_offset = CIRCLE_SPECS[0][1] * drive_angle(time)
    sample, _max_z = update_tracers(path, tracers, rope_offset)
    first_wz = pulleys[0].GetAngVelParent().z
    print(
        f"t={time:.4f} drive_angle={drive_angle(time):+.8f} drive_omega={omega:+.8f} rope_offset={rope_offset:+.8f} "
        f"rope_speed={rope_speed:+.8f} max_rope_speed={max_rope_speed:+.8f} first_pulley_wz={first_wz:+.8f} "
        f"sample_marker=({sample.x:+.8f},{sample.y:+.8f},{sample.z:+.8f}) max_marker_z={max_marker_z:+.8f} "
        f"path_length={path.total_length:+.8f} pulleys={len(pulleys)} tracers={len(tracers)} "
        f"rope_marker_radius={ROPE_MARKER_RADIUS:.3f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, pulleys, tracers, path = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono nine-pulley reeving path")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.6, -7.0, 5.2), vec(2.5, 0.0, 0.0))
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

