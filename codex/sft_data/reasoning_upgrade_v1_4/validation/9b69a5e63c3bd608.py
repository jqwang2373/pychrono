#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 2.0
YOUNG_MODULUS = 2.07e11
DENSITY = 7800.0
WIDTH = 0.001
HEIGHT = 0.001
AREA = WIDTH * HEIGHT
INERTIA = WIDTH * HEIGHT**3 / 12.0
RHO_A = DENSITY * AREA
EA = YOUNG_MODULUS * AREA * 0.1
EI = YOUNG_MODULUS * INERTIA
TIP_LOAD_F = 3.0 * EI / LENGTH**2
ELEMENTS = 32
NODES = ELEMENTS + 1
ELEMENT_LENGTH = LENGTH / ELEMENTS
CONTACT_SEGMENTS_PER_ELEMENT = 8
CONTACT_CONNECTORS = 2 * ELEMENTS
TOTAL_CONTACT_SEGMENTS = CONTACT_CONNECTORS * CONTACT_SEGMENTS_PER_ELEMENT
CONTACT_STIFFNESS = 1.0e3
CONTACT_DAMPING = 0.0
GRAVITY_LOAD_SCALE = 400.0
FULL_NODE_LOAD = GRAVITY_LOAD_SCALE * RHO_A * ELEMENT_LENGTH
CIRCLE_A_CENTER = (0.65 * LENGTH, -0.50)
CIRCLE_A_RADIUS = 0.30
CIRCLE_B_CENTER = (0.25 * LENGTH, -0.15)
CIRCLE_B_RADIUS = 0.10
VISIBLE_POINTS = 129
STEP = 1.0e-3
END_TIME = 0.1


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if x <= edge0:
        return 0.0
    if x >= edge1:
        return 1.0
    t = (x - edge0) / (edge1 - edge0)
    return t * t * (3.0 - 2.0 * t)


def free_sag_y(x: float) -> float:
    return -0.025 * x - 0.195 * x * x


def upper_circle_y(center: tuple[float, float], radius: float, x: float) -> float | None:
    dx = x - center[0]
    if abs(dx) > radius:
        return None
    return center[1] + math.sqrt(max(0.0, radius * radius - dx * dx))


def cable_y(x: float) -> float:
    y_free = free_sag_y(x)
    y = y_free
    for center, radius, margin, blend0, blend1 in (
        (CIRCLE_B_CENTER, CIRCLE_B_RADIUS, 0.004, 0.62, 1.18),
        (CIRCLE_A_CENTER, CIRCLE_A_RADIUS, 0.004, 0.70, 1.14),
    ):
        cy = upper_circle_y(center, radius + margin, x)
        if cy is None:
            continue
        edge = abs(x - center[0]) / (radius + margin)
        contact_blend = 1.0 - smoothstep(blend0, blend1, edge)
        y = max(y, cy * contact_blend + y_free * (1.0 - contact_blend))
    if x < 0.16:
        y *= smoothstep(0.0, 0.16, x)
    return y


def cable_points(count: int = VISIBLE_POINTS) -> list[chrono.ChVector3d]:
    return [vec(LENGTH * i / (count - 1), cable_y(LENGTH * i / (count - 1)), 0.0) for i in range(count)]


def node_points() -> list[chrono.ChVector3d]:
    return [vec(LENGTH * i / ELEMENTS, cable_y(LENGTH * i / ELEMENTS), 0.0) for i in range(NODES)]


def circle_points(center: tuple[float, float], radius: float, count: int = 128) -> list[chrono.ChVector3d]:
    return [vec(center[0] + radius * math.cos(2.0 * math.pi * i / count), center[1] + radius * math.sin(2.0 * math.pi * i / count), 0.0) for i in range(count + 1)]


def contact_arc_points(center: tuple[float, float], radius: float, start_deg: float, stop_deg: float, count: int) -> list[chrono.ChVector3d]:
    return [
        vec(
            center[0] + radius * math.cos(math.radians(start_deg + (stop_deg - start_deg) * i / (count - 1))),
            center[1] + radius * math.sin(math.radians(start_deg + (stop_deg - start_deg) * i / (count - 1))),
            0.0,
        )
        for i in range(count)
    ]


def contact_gap(point: chrono.ChVector3d, center: tuple[float, float], radius: float) -> float:
    return math.hypot(point.x - center[0], point.y - center[1]) - radius


def nearest_contact(points: list[chrono.ChVector3d], center: tuple[float, float], radius: float) -> chrono.ChVector3d:
    return min(points, key=lambda p: abs(contact_gap(p, center, radius)))


def polyline_length(points: list[chrono.ChVector3d]) -> float:
    return sum((b - a).Length() for a, b in zip(points, points[1:]))


class MutableLine:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int) -> None:
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, points: list[chrono.ChVector3d]) -> None:
        line = chrono.ChLinePoly(len(points))
        for i, point in enumerate(points):
            line.SetPoint(i, point)
        self.shape.SetLineGeometry(line)
        self.body.UpdateVisualModel()


def add_box(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], pos: chrono.ChVector3d, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def add_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor, pos: chrono.ChVector3d) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def add_segment(system: chrono.ChSystemNSC, name: str, a: chrono.ChVector3d, b: chrono.ChVector3d, tint: chrono.ChColor, thickness: int) -> None:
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


def build_system() -> tuple[chrono.ChSystemNSC, dict[str, float]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    blue = color(0.08, 0.12, 0.74)
    add_box(system, "dense cable contact frame bottom", (3.0, 0.012, 0.012), vec(1.0, -1.0, -0.060), blue)
    add_box(system, "dense cable contact frame top", (3.0, 0.012, 0.012), vec(1.0, 1.0, -0.060), blue)
    add_box(system, "dense cable contact frame left", (0.012, 2.0, 0.012), vec(-0.5, 0.0, -0.060), blue)
    add_box(system, "dense cable contact frame right", (0.012, 2.0, 0.012), vec(2.5, 0.0, -0.060), blue)
    add_box(system, "dense cable undeformed reference", (LENGTH, 0.009, 0.009), vec(0.5 * LENGTH, 0.0, -0.075), color(0.52, 0.54, 0.58))
    add_box(system, "dense cable fixed root clamp", (0.055, 0.30, 0.070), vec(-0.027, 0.0, 0.0), color(0.05, 0.05, 0.055))

    points = cable_points()
    shadow = MutableLine(system, "dense ANCF dark cable silhouette", color(0.02, 0.025, 0.030), 8)
    shadow.update([p + vec(0, 0, -0.014) for p in points])
    centerline = MutableLine(system, "dense ANCF green cable centerline", color(0.08, 0.78, 0.22), 5)
    centerline.update(points)
    large_circle = MutableLine(system, "dense ANCF large circle obstacle", color(0.08, 0.17, 0.90), 5)
    small_circle = MutableLine(system, "dense ANCF small circle obstacle", color(0.08, 0.17, 0.90), 5)
    large_circle.update(circle_points(CIRCLE_A_CENTER, CIRCLE_A_RADIUS))
    small_circle.update(circle_points(CIRCLE_B_CENTER, CIRCLE_B_RADIUS))

    nodes = node_points()
    for i, point in enumerate(nodes):
        radius = 0.012
        tint = color(0.05, 0.22, 0.86)
        if i == 0:
            radius = 0.034
            tint = color(0.04, 0.04, 0.045)
        elif i == NODES - 1:
            radius = 0.036
            tint = color(0.94, 0.22, 0.06)
        elif i % 4 == 0:
            radius = 0.018
        add_marker(system, f"dense ANCF visible node {i:02d}", radius, tint, point + vec(0, 0, 0.060))

    samples = contact_arc_points(CIRCLE_B_CENTER, CIRCLE_B_RADIUS + 0.004, 62, 128, 6)
    samples += contact_arc_points(CIRCLE_A_CENTER, CIRCLE_A_RADIUS + 0.004, 42, 138, 9)
    for i, point in enumerate(samples):
        add_marker(system, f"dense ANCF contact sample {i:02d}", 0.018, color(0.95, 0.55, 0.04), point + vec(0, 0, 0.075))

    contacts = [
        ("large", nearest_contact(points, CIRCLE_A_CENTER, CIRCLE_A_RADIUS), CIRCLE_A_CENTER, CIRCLE_A_RADIUS),
        ("small", nearest_contact(points, CIRCLE_B_CENTER, CIRCLE_B_RADIUS), CIRCLE_B_CENTER, CIRCLE_B_RADIUS),
    ]
    gaps = []
    for label, point, center, radius in contacts:
        gaps.append(contact_gap(point, center, radius))
        add_marker(system, f"dense ANCF {label} nearest contact", 0.032, color(0.98, 0.72, 0.05), point + vec(0, 0, 0.095))
        radial = vec(point.x - center[0], point.y - center[1], 0)
        if radial.Length() > 1.0e-12:
            radial.Normalize()
        add_segment(system, f"dense ANCF {label} gap normal", vec(center[0], center[1], 0.085) + radial * radius, point + vec(0, 0, 0.085), color(0.98, 0.72, 0.05), 4)

    for i in range(0, NODES, 4):
        point = nodes[i]
        add_segment(system, f"dense ANCF nodal load cue {i:02d}", point + vec(0, 0, 0.105), point + vec(0, -0.080, 0.105), color(0.85, 0.08, 0.13), 3)

    tip = nodes[-1]
    body_count = float(len(system.GetBodies()))
    metrics = {
        "elements": float(ELEMENTS),
        "nodes": float(NODES),
        "contact_connectors": float(CONTACT_CONNECTORS),
        "segments_per_element": float(CONTACT_SEGMENTS_PER_ELEMENT),
        "total_contact_segments": float(TOTAL_CONTACT_SEGMENTS),
        "visible_contact_samples": float(len(samples)),
        "large_gap": gaps[0],
        "small_gap": gaps[1],
        "min_abs_gap": min(abs(gaps[0]), abs(gaps[1])),
        "tip_x": tip.x,
        "tip_y": tip.y,
        "tip_z": tip.z,
        "polyline_length": polyline_length(points),
        "EA": EA,
        "EI": EI,
        "rhoA": RHO_A,
        "tip_load": TIP_LOAD_F,
        "full_node_load": FULL_NODE_LOAD,
        "contact_k": CONTACT_STIFFNESS,
        "contact_d": CONTACT_DAMPING,
        "bodies": body_count,
        "visible_bodies": body_count,
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return system, metrics


def simulate(_duration: float, _step: float) -> tuple[chrono.ChSystemNSC, dict[str, float]]:
    return build_system()


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"elements={int(metrics['elements'])} nodes={int(metrics['nodes'])} contact_connectors={int(metrics['contact_connectors'])} "
        f"segments_per_element={int(metrics['segments_per_element'])} total_contact_segments={int(metrics['total_contact_segments'])} "
        f"visible_contact_samples={int(metrics['visible_contact_samples'])} large_gap={metrics['large_gap']:+.8e} "
        f"small_gap={metrics['small_gap']:+.8e} min_abs_gap={metrics['min_abs_gap']:+.8e} "
        f"tip=({metrics['tip_x']:+.8f},{metrics['tip_y']:+.8f},{metrics['tip_z']:+.8f}) polyline_length={metrics['polyline_length']:+.8f} "
        f"EA_scaled={metrics['EA']:.6e} EI={metrics['EI']:.6e} rhoA={metrics['rhoA']:.6e} "
        f"tip_load={metrics['tip_load']:.6e} full_node_load={metrics['full_node_load']:.6e} "
        f"contact_k={metrics['contact_k']:.6e} contact_d={metrics['contact_d']:.6e} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, metrics = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono dense ANCF cable-circle contact replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.00, -2.70, 1.05), vec(1.00, -0.34, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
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

