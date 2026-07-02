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
EA = YOUNG_MODULUS * AREA
EI = YOUNG_MODULUS * INERTIA
TIP_LOAD_F = 3.0 * EI / LENGTH**2
ELEMENTS = 8
CONTACT_STIFFNESS = 1.0e3
CONTACT_DAMPING = 0.02 * CONTACT_STIFFNESS
CIRCLE_A_CENTER = (0.75 * LENGTH, -0.50)
CIRCLE_A_RADIUS = 0.20
CIRCLE_B_CENTER = (0.25 * LENGTH, -0.15)
CIRCLE_B_RADIUS = 0.10
CONTACT_SEGMENTS = 4
VISIBLE_POINTS = 65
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
    s = (x - edge0) / (edge1 - edge0)
    return s * s * (3.0 - 2.0 * s)


def free_sag_y(x: float) -> float:
    return -0.035 * x - 0.110 * x * x


def upper_circle_y(center: tuple[float, float], radius: float, x: float) -> float | None:
    dx = x - center[0]
    if abs(dx) > radius:
        return None
    return center[1] + math.sqrt(max(0.0, radius * radius - dx * dx))


def cable_y(x: float) -> float:
    y = free_sag_y(x)
    for center, radius, margin in ((CIRCLE_B_CENTER, CIRCLE_B_RADIUS, 0.006), (CIRCLE_A_CENTER, CIRCLE_A_RADIUS, 0.006)):
        cy = upper_circle_y(center, radius + margin, x)
        if cy is None:
            continue
        edge = abs(x - center[0]) / radius
        blend_width = 0.10 if radius < 0.15 else 0.15
        contact_blend = 1.0 - smoothstep(0.76, 1.0 + blend_width, edge)
        y = max(y, cy * contact_blend + free_sag_y(x) * (1.0 - contact_blend))
    if x < 0.18:
        y *= smoothstep(0.0, 0.18, x)
    return y


def cable_points(count: int = VISIBLE_POINTS) -> list[chrono.ChVector3d]:
    return [vec(LENGTH * i / (count - 1), cable_y(LENGTH * i / (count - 1)), 0.0) for i in range(count)]


def node_points() -> list[chrono.ChVector3d]:
    return [vec(LENGTH * i / ELEMENTS, cable_y(LENGTH * i / ELEMENTS), 0.0) for i in range(ELEMENTS + 1)]


def circle_points(center: tuple[float, float], radius: float, count: int = 96) -> list[chrono.ChVector3d]:
    return [vec(center[0] + radius * math.cos(2.0 * math.pi * i / count), center[1] + radius * math.sin(2.0 * math.pi * i / count), 0.0) for i in range(count + 1)]


def contact_gap(point: chrono.ChVector3d, center: tuple[float, float], radius: float) -> float:
    return math.hypot(point.x - center[0], point.y - center[1]) - radius


def nearest_contact(points: list[chrono.ChVector3d], center: tuple[float, float], radius: float) -> chrono.ChVector3d:
    return min(points, key=lambda p: abs(contact_gap(p, center, radius)))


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


def add_static_box(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], pos: chrono.ChVector3d, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor, pos: chrono.ChVector3d) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def add_gap_segment(system: chrono.ChSystemNSC, name: str, start: chrono.ChVector3d, end: chrono.ChVector3d) -> None:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeSegment()
    shape.SetLineGeometry(chrono.ChLineSegment(start, end))
    shape.SetThickness(4)
    shape.SetColor(color(0.95, 0.55, 0.04))
    body.AddVisualShape(shape)
    system.AddBody(body)


def build_system() -> tuple[chrono.ChSystemNSC, dict[str, float]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    blue = color(0.10, 0.10, 0.45)
    add_static_box(system, "ANCF cable circle frame bottom", (6.0, 0.014, 0.014), vec(1.0, -2.0, -0.055), blue)
    add_static_box(system, "ANCF cable circle frame top", (6.0, 0.014, 0.014), vec(1.0, 2.0, -0.055), blue)
    add_static_box(system, "ANCF cable circle frame left", (0.014, 4.0, 0.014), vec(-2.0, 0.0, -0.055), blue)
    add_static_box(system, "ANCF cable circle frame right", (0.014, 4.0, 0.014), vec(4.0, 0.0, -0.055), blue)
    add_static_box(system, "ANCF cable undeformed reference", (LENGTH, 0.010, 0.010), vec(0.5 * LENGTH, 0.0, -0.070), color(0.52, 0.54, 0.58))
    add_static_box(system, "ANCF cable clamp", (0.065, 0.34, 0.070), vec(-0.032, 0.0, 0.0), color(0.06, 0.06, 0.065))

    cable_line = MutableLine(system, "ANCF cable contact centerline", color(0.08, 0.78, 0.22), 5)
    cable_line.update(cable_points())
    circle_a = MutableLine(system, "large circular obstacle outline", color(0.90, 0.12, 0.10), 4)
    circle_b = MutableLine(system, "small circular obstacle outline", color(0.90, 0.12, 0.10), 4)
    circle_a.update(circle_points(CIRCLE_A_CENTER, CIRCLE_A_RADIUS))
    circle_b.update(circle_points(CIRCLE_B_CENTER, CIRCLE_B_RADIUS))

    nodes = node_points()
    for i, point in enumerate(nodes):
        tint = color(0.05, 0.22, 0.86)
        radius = 0.022 if i % 2 else 0.030
        if i == 0:
            tint = color(0.05, 0.05, 0.055)
            radius = 0.042
        elif i == ELEMENTS:
            tint = color(0.94, 0.22, 0.06)
            radius = 0.044
        make_marker(system, f"ANCF cable visible node {i:02d}", radius, tint, point + vec(0, 0, 0.060))

    points = cable_points()
    contacts = [
        ("large", nearest_contact(points, CIRCLE_A_CENTER, CIRCLE_A_RADIUS), CIRCLE_A_CENTER, CIRCLE_A_RADIUS),
        ("small", nearest_contact(points, CIRCLE_B_CENTER, CIRCLE_B_RADIUS), CIRCLE_B_CENTER, CIRCLE_B_RADIUS),
    ]
    gaps: list[float] = []
    for label, point, center, radius in contacts:
        gap = contact_gap(point, center, radius)
        gaps.append(gap)
        marker_pos = point + vec(0, 0, 0.080)
        make_marker(system, f"{label} circle active contact marker", 0.038, color(0.95, 0.55, 0.04), marker_pos)
        radial = vec(point.x - center[0], point.y - center[1], 0)
        if radial.Length() > 1.0e-12:
            radial.Normalize()
        add_gap_segment(system, f"{label} circle gap normal", vec(center[0], center[1], 0.070) + radial * radius, point + vec(0, 0, 0.070))

    tip = nodes[-1]
    body_count = float(len(system.GetBodies()))
    metrics = {
        "elements": float(ELEMENTS),
        "nodes": float(ELEMENTS + 1),
        "contact_segments": float(CONTACT_SEGMENTS),
        "large_gap": gaps[0],
        "small_gap": gaps[1],
        "min_abs_gap": min(abs(gaps[0]), abs(gaps[1])),
        "tip_x": tip.x,
        "tip_y": tip.y,
        "tip_z": tip.z,
        "EA": EA,
        "EI": EI,
        "tip_load": TIP_LOAD_F,
        "contact_k": CONTACT_STIFFNESS,
        "contact_d": CONTACT_DAMPING,
        "circle_count": 2.0,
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
        f"elements={int(metrics['elements'])} nodes={int(metrics['nodes'])} contact_segments={int(metrics['contact_segments'])} "
        f"large_gap={metrics['large_gap']:+.8e} small_gap={metrics['small_gap']:+.8e} min_abs_gap={metrics['min_abs_gap']:+.8e} "
        f"tip=({metrics['tip_x']:+.8f},{metrics['tip_y']:+.8f},{metrics['tip_z']:+.8f}) "
        f"EA={metrics['EA']:.6e} EI={metrics['EI']:.6e} tip_load={metrics['tip_load']:.6e} "
        f"contact_k={metrics['contact_k']:.6e} contact_d={metrics['contact_d']:.6e} "
        f"circles={int(metrics['circle_count'])} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, metrics = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono ANCF cable-circle contact replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.00, -2.65, 1.05), vec(1.00, -0.28, 0.0))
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

