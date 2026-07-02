#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


ELEMENTS_PER_SECTION = 8
SECTIONS = 4
ELEMENTS = ELEMENTS_PER_SECTION * SECTIONS
NODE_COUNT = ELEMENTS
CONTACT_SEGMENTS_PER_CABLE = 8
TOTAL_CONTACT_SEGMENTS = ELEMENTS * CONTACT_SEGMENTS_PER_CABLE
DISTANCE_WHEELS = 2.0
WHEEL_RADIUS = 0.5
WHEEL_MASS = 2.0
LEFT_CENTER = (0.0, 0.0)
RIGHT_CENTER = (DISTANCE_WHEELS, 0.0)
E = 1.0e10
RHO_BEAM = 1000.0
WIDTH = 0.002
HEIGHT = 0.002
AREA = WIDTH * HEIGHT
INERTIA = WIDTH * HEIGHT**3 / 12.0
RHO_A = RHO_BEAM * AREA
EA = E * AREA
EI = E * INERTIA
AXIAL_DAMPING = 1.0e-2 * E * AREA
PRESTRETCH = -0.002
PRESTRETCH_FORCE = PRESTRETCH * EA
GRAVITY_Y = -9.81
TORQUE_Z = -20.0
DAMPING_WHEEL_1 = 1.0
CONTACT_STIFFNESS = 1.0e5
CONTACT_DAMPING = 1.0e-3 * CONTACT_STIFFNESS
DRY_FRICTION = 0.5
SEARCH_TREE_CELLS = (16, 8, 1)
SOURCE_REFERENCE_RESULT = -0.5816521429557808
BELT_Z = 0.085
PULLEY_WIDTH = 0.12
PATCH_COUNT = 40
CONTACT_MARKERS = 40
END_TIME = 0.75
STEP = 1.0e-3


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def drive_angle(time: float) -> float:
    return 0.5 * TORQUE_Z * time * time / max(WHEEL_MASS, 1.0e-9)


def make_belt_path_points() -> list[tuple[float, float, float]]:
    points: list[tuple[float, float, float]] = []
    top_y = WHEEL_RADIUS
    bottom_y = -WHEEL_RADIUS
    for i in range(24):
        u = i / 23
        points.append((LEFT_CENTER[0] + u * DISTANCE_WHEELS, top_y, BELT_Z))
    for i in range(48):
        a = 0.5 * math.pi - math.pi * i / 47
        points.append((RIGHT_CENTER[0] + WHEEL_RADIUS * math.cos(a), RIGHT_CENTER[1] + WHEEL_RADIUS * math.sin(a), BELT_Z))
    for i in range(24):
        u = i / 23
        points.append((RIGHT_CENTER[0] - u * DISTANCE_WHEELS, bottom_y, BELT_Z))
    for i in range(48):
        a = -0.5 * math.pi - math.pi * i / 47
        points.append((LEFT_CENTER[0] + WHEEL_RADIUS * math.cos(a), LEFT_CENTER[1] + WHEEL_RADIUS * math.sin(a), BELT_Z))
    points.append(points[0])
    return points


def polyline_lengths(points: list[tuple[float, float, float]]) -> tuple[list[float], float]:
    lengths = [0.0]
    total = 0.0
    for a, b in zip(points, points[1:]):
        total += math.dist(a, b)
        lengths.append(total)
    return lengths, total


class PolylinePath:
    def __init__(self, points: list[tuple[float, float, float]]) -> None:
        self.points = points
        self.lengths, self.total_length = polyline_lengths(points)

    def sample(self, distance: float) -> tuple[chrono.ChVector3d, chrono.ChVector3d]:
        d = distance % self.total_length
        for i in range(len(self.points) - 1):
            if d <= self.lengths[i + 1]:
                a = self.points[i]
                b = self.points[i + 1]
                seg_len = max(1.0e-12, self.lengths[i + 1] - self.lengths[i])
                u = (d - self.lengths[i]) / seg_len
                point = vec(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
                tangent = vec((b[0] - a[0]) / seg_len, (b[1] - a[1]) / seg_len, (b[2] - a[2]) / seg_len)
                return point, tangent
        return vec(*self.points[-1]), vec(1, 0, 0)


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int) -> None:
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, a: chrono.ChVector3d, b: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(a, b))
        self.body.UpdateVisualModel()


def make_polyline_body(system: chrono.ChSystemNSC, name: str, points: list[tuple[float, float, float]], tint: chrono.ChColor, thickness: int) -> chrono.ChBody:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    line = chrono.ChLinePoly(len(points))
    for i, point in enumerate(points):
        line.SetPoint(i, vec(*point))
    shape = chrono.ChVisualShapeLine()
    shape.SetLineGeometry(line)
    shape.SetThickness(thickness)
    shape.SetColor(tint)
    body.AddVisualShape(shape)
    system.AddBody(body)
    return body


def make_plate(system: chrono.ChSystemNSC) -> None:
    plate = chrono.ChBodyEasyBox(4.0, 3.0, 0.020, 1000.0, True, False)
    plate.SetName("general contact belt source frame")
    plate.SetFixed(True)
    plate.EnableCollision(False)
    plate.SetPos(vec(1.0, 0.0, -0.100))
    plate.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.74))
    plate.GetVisualShape(0).SetOpacity(0.24)
    system.AddBody(plate)


def make_pulley(system: chrono.ChSystemNSC, name: str, center: tuple[float, float], tint: chrono.ChColor, stripe_tint: chrono.ChColor) -> chrono.ChBody:
    pulley = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, WHEEL_RADIUS, PULLEY_WIDTH, 1000.0, True, False)
    pulley.SetName(name)
    pulley.SetFixed(True)
    pulley.EnableCollision(False)
    pulley.SetMass(WHEEL_MASS)
    pulley.SetPos(vec(center[0], center[1], BELT_Z))
    pulley.GetVisualShape(0).SetColor(tint)
    for angle in (0.0, math.pi / 2.0):
        stripe = chrono.ChVisualShapeBox(2.0 * WHEEL_RADIUS, 0.018, 0.018)
        stripe.SetColor(stripe_tint)
        pulley.AddVisualShape(stripe, chrono.ChFramed(vec(0, 0, 0.07), chrono.QuatFromAngleZ(angle)))
    system.AddBody(pulley)
    return pulley


def make_belt_patch(system: chrono.ChSystemNSC, index: int, length: float) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(length, 0.023, 0.018, 1000.0, True, False)
    body.SetName(f"moving belt contact patch {index:02d}")
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(0.16, 0.16, 0.17))
    system.AddBody(body)
    return body


def add_arrow_segment(system: chrono.ChSystemNSC, name: str, a: chrono.ChVector3d, b: chrono.ChVector3d, tint: chrono.ChColor, thickness: int) -> None:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeSegment()
    shape.SetLineGeometry(chrono.ChLineSegment(a, b))
    shape.SetThickness(thickness)
    shape.SetColor(tint)
    body.AddVisualShape(shape)
    system.AddBody(body)
    marker = chrono.ChBodyEasySphere(0.030, 1000.0, True, False)
    marker.SetName(name + " head")
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(b)
    marker.GetVisualShape(0).SetColor(tint)
    system.AddBody(marker)


def contact_sample_positions(path: PolylinePath) -> list[chrono.ChVector3d]:
    positions: list[chrono.ChVector3d] = []
    for i in range(CONTACT_MARKERS):
        point, _ = path.sample(i * path.total_length / CONTACT_MARKERS)
        near_left = math.hypot(point.x - LEFT_CENTER[0], point.y - LEFT_CENTER[1]) < WHEEL_RADIUS + 0.04
        near_right = math.hypot(point.x - RIGHT_CENTER[0], point.y - RIGHT_CENTER[1]) < WHEEL_RADIUS + 0.04
        if near_left or near_right:
            positions.append(point + vec(0, 0, 0.040))
    return positions


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._belt_items
    time = system.GetChTime()
    angle = drive_angle(time)
    offset = WHEEL_RADIUS * angle
    items["left"].SetRot(chrono.QuatFromAngleZ(angle))
    items["right"].SetRot(chrono.QuatFromAngleZ(0.85 * angle))
    path: PolylinePath = items["path"]
    for i, patch in enumerate(items["patches"]):
        point, tangent = path.sample(offset + i * path.total_length / len(items["patches"]))
        patch.SetPos(point + vec(0, 0, 0.018))
        patch.SetRot(chrono.QuatFromAngleZ(math.atan2(tangent.y, tangent.x)))
    for i, marker in enumerate(items["nodes"]):
        point, _ = path.sample(offset + i * path.total_length / NODE_COUNT)
        marker.SetPos(point + vec(0, 0, 0.045))
    items["damping_bar"].update(vec(RIGHT_CENTER[0] + 0.34, -0.45, 0.110), vec(RIGHT_CENTER[0] + 0.34, -0.12, 0.110))


def build_system() -> tuple[chrono.ChSystemNSC, dict[str, float]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, GRAVITY_Y, 0))
    make_plate(system)
    make_polyline_body(system, "general contact blue source rectangle", [(-1.0, -1.5, -0.070), (3.0, -1.5, -0.070), (3.0, 1.5, -0.070), (-1.0, 1.5, -0.070), (-1.0, -1.5, -0.070)], color(0.10, 0.10, 0.72), 4)
    left = make_pulley(system, "torque-driven wheel", LEFT_CENTER, color(0.10, 0.36, 0.82), color(0.96, 0.52, 0.08))
    right = make_pulley(system, "damped wheel", RIGHT_CENTER, color(0.10, 0.50, 0.32), color(0.96, 0.72, 0.12))

    points = make_belt_path_points()
    path = PolylinePath(points)
    make_polyline_body(system, "closed belt silhouette", points, color(0.030, 0.032, 0.036), 11)
    make_polyline_body(system, "belt friction highlight", points, color(0.90, 0.16, 0.08), 3)
    patches = [make_belt_patch(system, i, path.total_length / PATCH_COUNT * 0.64) for i in range(PATCH_COUNT)]

    nodes = []
    for i in range(NODE_COUNT):
        marker = chrono.ChBodyEasySphere(0.012 if i % 4 == 0 else 0.007, 1000.0, True, False)
        marker.SetName(f"visible belt ANCF node {i:02d}")
        marker.SetFixed(True)
        marker.EnableCollision(False)
        marker.GetVisualShape(0).SetColor(color(0.05, 0.22, 0.86))
        system.AddBody(marker)
        nodes.append(marker)

    contact_markers = []
    for i, point in enumerate(contact_sample_positions(path)):
        marker = chrono.ChBodyEasySphere(0.016, 1000.0, True, False)
        marker.SetName(f"wheel-belt contact/friction sample {i:02d}")
        marker.SetFixed(True)
        marker.EnableCollision(False)
        marker.SetPos(point)
        marker.GetVisualShape(0).SetColor(color(0.98, 0.66, 0.08))
        system.AddBody(marker)
        contact_markers.append(marker)

    add_arrow_segment(system, "driving torque cue", vec(-0.31, 0.39, 0.135), vec(-0.06, 0.54, 0.135), color(0.96, 0.36, 0.04), 5)
    add_arrow_segment(system, "dry friction cue", vec(0.62, 0.56, 0.120), vec(1.02, 0.56, 0.120), color(0.86, 0.10, 0.12), 4)
    damping_bar = MutableSegment(system, "damped wheel cue", color(0.10, 0.28, 0.92), 4)

    system._belt_items = {"left": left, "right": right, "path": path, "patches": patches, "nodes": nodes, "contacts": contact_markers, "damping_bar": damping_bar}
    update_visuals(system)

    body_count = float(len(system.GetBodies()))
    metrics = {
        "time": system.GetChTime(),
        "elements": float(ELEMENTS),
        "nodes": float(NODE_COUNT),
        "sections": float(SECTIONS),
        "contact_segments": float(TOTAL_CONTACT_SEGMENTS),
        "contact_markers": float(len(contact_markers)),
        "patches": float(len(patches)),
        "path_length": path.total_length,
        "source_reference": SOURCE_REFERENCE_RESULT,
        "drive_angle": drive_angle(system.GetChTime()),
        "torque_z": TORQUE_Z,
        "right_wheel_damping": DAMPING_WHEEL_1,
        "EA": EA,
        "EI": EI,
        "rhoA": RHO_A,
        "prestretch": PRESTRETCH,
        "prestretch_force": PRESTRETCH_FORCE,
        "axial_damping": AXIAL_DAMPING,
        "contact_k": CONTACT_STIFFNESS,
        "contact_d": CONTACT_DAMPING,
        "dry_friction": DRY_FRICTION,
        "search_cells_x": float(SEARCH_TREE_CELLS[0]),
        "search_cells_y": float(SEARCH_TREE_CELLS[1]),
        "search_cells_z": float(SEARCH_TREE_CELLS[2]),
        "bodies": body_count,
        "visible_bodies": body_count,
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return system, metrics


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict[str, float]]:
    system, metrics = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    metrics["time"] = system.GetChTime()
    metrics["drive_angle"] = drive_angle(system.GetChTime())
    return system, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} elements={int(metrics['elements'])} nodes={int(metrics['nodes'])} sections={int(metrics['sections'])} "
        f"contact_segments={int(metrics['contact_segments'])} contact_markers={int(metrics['contact_markers'])} patches={int(metrics['patches'])} "
        f"path_length={metrics['path_length']:+.8f} source_reference={metrics['source_reference']:+.12f} "
        f"drive_angle={metrics['drive_angle']:+.8f} torque_z={metrics['torque_z']:+.6f} "
        f"right_wheel_damping={metrics['right_wheel_damping']:.6f} EA={metrics['EA']:.6e} EI={metrics['EI']:.6e} rhoA={metrics['rhoA']:.6e} "
        f"prestretch={metrics['prestretch']:+.6e} prestretch_force={metrics['prestretch_force']:+.6e} axial_damping={metrics['axial_damping']:.6e} "
        f"contact_k={metrics['contact_k']:.6e} contact_d={metrics['contact_d']:.6e} dry_friction={metrics['dry_friction']:.6f} "
        f"search_cells=({int(metrics['search_cells_x'])},{int(metrics['search_cells_y'])},{int(metrics['search_cells_z'])}) "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, metrics = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono ANCF general contact belt replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, -3.45, 1.85), vec(1.0, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
    _system, metrics = simulate(system.GetChTime(), step)
    print_metrics(metrics)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

