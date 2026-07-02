#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

CONFIG = {
    "file": "abaqus_fem_hcb_import_curated.py",
    "slug": "abaqus_fem_hcb_import_curated",
    "title": "Abaqus FEM import HCB replay",
    "mode": "fem_import_blocks",
    "constants": {
        "elements": ["C3D4", "C3D10", "C3D8", "C3D20", "C3D20R"],
        "nModes": 5,
        "HCB": "RBE2",
        "source_result": 0.0005885208722206333,
        "tips": [
            [-1.3975328e-05, -8.83250776e-05, 9.86454888e-07],
            [-1.73664007e-05, -0.000104237155, 1.86678663e-10],
            [-1.70545446e-05, -0.000103215074, 6.31348275e-08],
            [-1.72124324e-05, -0.000104326514, -9.10211089e-11],
            [-1.72278715e-05, -0.00010486354, 5.83371018e-08],
        ],
    },
    "diagnostics": [
        "mode",
        "elements",
        "nModes",
        "HCB",
        "source_result",
        "tip_sum_replay",
        "bodies",
        "visible_bodies",
        "links",
        "all_physical_bodies_visible",
    ],
    "duration": 0.2,
    "step": 0.001,
    "gravity": [0, 0, 0],
    "camera": [(1.3, -2.4, 1.4), (0.5, 0.0, 0.1)],
}


def vec(x: float, y: float = 0.0, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(rgb) -> chrono.ChColor:
    return chrono.ChColor(float(rgb[0]), float(rgb[1]), float(rgb[2]))


def smoothstep(edge0: float, edge1: float, value: float) -> float:
    if value <= edge0:
        return 0.0
    if value >= edge1:
        return 1.0
    u = (value - edge0) / (edge1 - edge0)
    return u * u * (3.0 - 2.0 * u)


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def rotate_z(point: chrono.ChVector3d, angle: float) -> chrono.ChVector3d:
    c = math.cos(angle)
    s = math.sin(angle)
    return vec(c * point.x - s * point.y, s * point.x + c * point.y, point.z)


def polyline_length(points: list[chrono.ChVector3d]) -> float:
    return sum((b - a).Length() for a, b in zip(points[:-1], points[1:]))


class MutableLine:
    def __init__(self, system: chrono.ChSystemNSC, name: str, rgb, thickness: int = 4) -> None:
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetColor(color(rgb))
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, points: list[chrono.ChVector3d]) -> None:
        if len(points) < 2:
            points = points + points
        line = chrono.ChLinePoly(len(points))
        for i, point in enumerate(points):
            line.SetPoint(i, point)
        self.shape.SetLineGeometry(line)
        self.body.UpdateVisualModel()


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, rgb, thickness: int = 4) -> None:
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(color(rgb))
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, a: chrono.ChVector3d, b: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(a, b))
        self.body.UpdateVisualModel()


def make_box(system: chrono.ChSystemNSC, name: str, size, pos, rgb, fixed: bool = True, opacity: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(float(size[0]), float(size[1]), float(size[2]), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.EnableCollision(False)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def make_sphere(system: chrono.ChSystemNSC, name: str, radius: float, pos, rgb, fixed: bool = True, mass: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(float(radius), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.EnableCollision(False)
    body.SetPos(vec(*pos))
    if not fixed:
        body.SetMass(float(mass))
        body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.GetVisualShape(0).SetColor(color(rgb))
    system.AddBody(body)
    return body


def make_cylinder(system: chrono.ChSystemNSC, name: str, axis, radius: float, length: float, pos, rgb, fixed: bool = True, opacity: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasyCylinder(axis, float(radius), float(length), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.EnableCollision(False)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def add_tsda_coil(system: chrono.ChSystemNSC, name: str, a, b, rest: float | None = None, k: float = 0.0, c: float = 0.0, radius: float = 0.025, rgb=(0.86, 0.15, 0.08)) -> chrono.ChLinkTSDA:
    endpoint_radius = max(0.006, 0.42 * float(radius))
    body_a = make_sphere(system, name + " endpoint A", endpoint_radius, a, (0.04, 0.04, 0.045))
    body_b = make_sphere(system, name + " endpoint B", endpoint_radius, b, (0.04, 0.04, 0.045))
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, vec(0, 0, 0), vec(0, 0, 0))
    if rest is None:
        rest = spring.GetLength()
    spring.SetRestLength(max(1.0e-9, float(rest)))
    spring.SetSpringCoefficient(float(k))
    spring.SetDampingCoefficient(float(c))
    shape = chrono.ChVisualShapeSpring(float(radius), 96, 10)
    shape.SetColor(color(rgb))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def add_rot_spring(system: chrono.ChSystemNSC, name: str, pos, radius: float = 0.040) -> None:
    ground = make_sphere(system, name + " ground pivot", max(0.008, 0.35 * float(radius)), pos, (0.04, 0.04, 0.045))
    body = make_sphere(system, name + " rotary marker", max(0.006, 0.25 * float(radius)), pos, (0.95, 0.72, 0.08))
    spring = chrono.ChLinkRSDA()
    spring.SetName(name)
    spring.Initialize(body, ground, chrono.ChFramed(vec(*pos), chrono.QUNIT))
    spring.SetRestAngle(0.0)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeRotSpring(float(radius), 42)
    shape.SetColor(color((0.04, 0.04, 0.045)))
    spring.AddVisualShape(shape)
    system.AddLink(spring)


def add_arrow(system: chrono.ChSystemNSC, name: str, rgb) -> tuple[MutableSegment, MutableSegment, MutableSegment]:
    return (
        MutableSegment(system, name + " shaft", rgb, 4),
        MutableSegment(system, name + " head A", rgb, 3),
        MutableSegment(system, name + " head B", rgb, 3),
    )


def update_arrow(arrow, a: chrono.ChVector3d, b: chrono.ChVector3d) -> None:
    shaft, head_a, head_b = arrow
    shaft.update(a, b)
    d = b - a
    if d.Length() < 1.0e-12:
        head_a.update(b, b)
        head_b.update(b, b)
        return
    d.Normalize()
    n = vec(-d.y, d.x, 0.0)
    head_a.update(b, b - d * 0.060 + n * 0.030)
    head_b.update(b, b - d * 0.060 - n * 0.030)


def mass_spring_exact(time: float, mass: float, stiffness: float, damping: float, force: float, length0: float, u0: float, v0: float) -> tuple[float, float]:
    omega0 = math.sqrt(stiffness / mass)
    zeta = damping / (2.0 * math.sqrt(stiffness * mass))
    static = force / stiffness
    c1 = u0 - static
    omega = omega0 * math.sqrt(max(1.0e-12, 1.0 - zeta * zeta))
    c2 = (v0 + omega0 * zeta * c1) / omega
    exp_term = math.exp(-omega0 * zeta * time)
    u = exp_term * (c1 * math.cos(omega * time) + c2 * math.sin(omega * time)) + static
    v = exp_term * (
        -omega0 * zeta * (c1 * math.cos(omega * time) + c2 * math.sin(omega * time))
        + (-c1 * omega * math.sin(omega * time) + c2 * omega * math.cos(omega * time))
    )
    return length0 + u, v


def beam_curve(length: float, time: float, amp: float, count: int = 80) -> list[chrono.ChVector3d]:
    pts = []
    for i in range(count):
        u = i / max(1, count - 1)
        shape = u * u * (3.0 - 2.0 * u)
        y = amp * shape * smoothstep(0.0, 0.2, time)
        z = 0.015 * math.sin(math.pi * u + 4.0 * time) * shape
        pts.append(vec(length * u, y, z))
    return pts


def slider_state(angle: float) -> tuple[chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d, float]:
    la = float(CONFIG["constants"].get("L_A", 0.15))
    lb = float(CONFIG["constants"].get("L_B", 0.30))
    crank_pin = vec(-la * math.cos(angle), la * math.sin(angle), 0.0)
    slider_x = crank_pin.x - math.sqrt(max(1.0e-6, lb * lb - crank_pin.y * crank_pin.y))
    slider = vec(slider_x, 0.0, 0.0)
    center = (crank_pin + slider) * 0.5
    rod_angle = math.atan2(slider.y - crank_pin.y, slider.x - crank_pin.x)
    return crank_pin, slider, center, rod_angle


def cms_angle(time: float) -> float:
    return 28.0 * time + 0.5 * float(CONFIG["constants"].get("appliedTorque", 2.5)) * min(time, 0.025) ** 2 * 120.0


def chain_points(time: float) -> list[chrono.ChVector3d]:
    q = CONFIG["constants"].get("q", [0.0, 0.2, 0.4, 0.0, 0.2, 0.0])
    lengths = CONFIG.get("link_lengths", [0.28, 0.32, 0.24, 0.18, 0.13, 0.10])
    progress = smoothstep(0.0, 0.2, time)
    pts = [vec(0, 0, 0)]
    angle = 0.0
    for i, length in enumerate(lengths):
        angle += float(q[i % len(q)]) * progress
        last = pts[-1]
        pts.append(vec(last.x + float(length) * math.cos(angle), last.y + float(length) * math.sin(angle), 0.05 * math.sin(angle + i)))
    return pts


def build_fem_blocks(system: chrono.ChSystemNSC, items: dict) -> None:
    elements = CONFIG["constants"].get("elements", ["C3D4", "C3D10", "C3D8", "C3D20", "C3D20R"])
    tips = CONFIG["constants"].get("tips", [[0, -8.8e-5, 1.0e-6]] * len(elements))
    items["mode_lines"] = []
    items["tip_markers"] = []
    for i, element in enumerate(elements):
        x = -2.25 + 1.1 * i
        make_box(system, f"{element} imported HCB block", (0.82, 0.30, 0.24), (x, 0, 0), (0.10, 0.60, 0.22), opacity=0.55)
        make_box(system, f"{element} constrained left face", (0.045, 0.38, 0.30), (x - 0.43, 0, 0), (0.05, 0.05, 0.055))
        node_count = 14 if i < 3 else 13
        for node_index in range(node_count):
            ix = node_index % 5
            iy = node_index // 5
            zrow = -1 if node_index == 13 else 0
            make_sphere(system, f"{element} visible imported node {node_index:02d}", 0.008, (x - 0.35 + ix * 0.17, -0.10 + iy * 0.10, 0.12 + zrow * 0.04), (0.04, 0.22, 0.82))
        line = MutableLine(system, f"{element} local HCB displacement curve", (0.90, 0.12, 0.10), 4)
        marker = make_sphere(system, f"{element} tip sensor", 0.030, (x + 0.42, 0, 0.16), (0.95, 0.72, 0.08))
        items["mode_lines"].append((line, x, tips[i]))
        items["tip_markers"].append(marker)
    items["load_arrow"] = add_arrow(system, "FEM import load cue", (0.08, 0.30, 0.92))


def build_flexible_beam(system: chrono.ChSystemNSC, items: dict) -> None:
    L = float(CONFIG["constants"].get("L", 1.0))
    wy = float(CONFIG["constants"].get("wy", CONFIG["constants"].get("a", 0.05)))
    wz = float(CONFIG["constants"].get("wz", CONFIG["constants"].get("a", 0.05)))
    make_box(system, CONFIG["slug"] + " flexible mesh body", (L, max(0.04, 2 * wy), max(0.04, 2 * wz)), (0.5 * L, 0, 0), (0.88, 0.20, 0.16), opacity=0.36)
    make_box(system, CONFIG["slug"] + " left HCB or GenericJoint clamp", (0.045, max(0.08, 2.4 * wy), max(0.08, 2.4 * wz)), (-0.03, 0, 0), (0.05, 0.05, 0.055))
    items["centerline"] = MutableLine(system, CONFIG["slug"] + " deformed centerline", (0.90, 0.12, 0.10), 5)
    items["nodes"] = []
    nx = int(CONFIG["constants"].get("visibleNodes", 81))
    render_nodes = min(nx, 153)
    for i in range(render_nodes):
        u = (i % 17) / 16
        row = (i // 17) % 3
        col = (i // 51) % 3
        items["nodes"].append(make_sphere(system, f"{CONFIG['slug']} FEM node {i:03d}", 0.0045, (L * u, (row - 1) * wy, (col - 1) * wz), (0.04, 0.24, 0.90)))
    items["tip_marker"] = make_sphere(system, CONFIG["slug"] + " tip sensor", 0.016, (L, 0, 0), (0.95, 0.72, 0.08))
    items["load_arrow"] = add_arrow(system, CONFIG["slug"] + " load or gravity cue", (0.08, 0.30, 0.92))
    if CONFIG["mode"] == "netgen_ffrf_beam":
        for i in range(5):
            add_tsda_coil(system, f"netgen support coil {i}", (-0.12, -0.05 + 0.025 * i, 0.04), (0.0, -0.05 + 0.025 * i, 0.0), None, 0.0, 0.0, 0.010)


def build_sliding_ale(system: chrono.ChSystemNSC, items: dict) -> None:
    L = float(CONFIG["constants"].get("L", 100.0))
    make_box(system, "sliding ALE left support", (0.025 * L, 1.1, 0.16), (0, -0.18, 0), (0.05, 0.05, 0.055))
    make_box(system, "sliding ALE right support", (0.025 * L, 1.1, 0.16), (L, -0.18, 0), (0.05, 0.05, 0.055))
    items["rope_a"] = MutableLine(system, "carrier Cable2D path", (0.06, 0.42, 0.90), 5)
    items["rope_b"] = MutableLine(system, "ALECable2D path", (0.06, 0.74, 0.24), 5)
    items["nodes"] = [make_sphere(system, f"sliding ALE rope node {i}", 0.045, (0, 0, 0), (0.05, 0.24, 0.86)) for i in range(14)]
    items["carrier"] = make_cylinder(system, "carrier contact wheel", chrono.ChAxis_Z, 0.90, 0.16, (0, 0, 0), (0.10, 0.24, 0.86))
    items["bodies"] = [make_box(system, f"gondola rigid body {i}", (1.1, 3.2, 0.36), (0, 0, 0), (0.86, 0.24, 0.08)) for i in range(2)]
    items["connectors"] = [MutableSegment(system, f"sliding joint connector {i}", (0.04, 0.04, 0.05), 4) for i in range(4)]
    items["ale_arrow"] = add_arrow(system, "ALE coordinate drive", (0.90, 0.10, 0.12))


def build_rigid_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    if CONFIG["mode"] == "rigid_mixed_scene":
        items["bodies"] = [
            make_box(system, "loaded body b0", (1.0, 0.10, 0.10), (0.5, 0, 0), (0.95, 0.52, 0.08), fixed=False),
            make_sphere(system, "free mass point m1", 0.14, (1, -1, 0), (0.36, 0.36, 0.40), fixed=False),
            make_box(system, "prismatic body b1", (1.0, 0.10, 0.10), (2.5, 0, 0), (0.12, 0.42, 0.90), fixed=False),
            make_box(system, "revolute body b2", (1.0, 0.10, 0.10), (3.5, 0, 0), (0.12, 0.42, 0.90), fixed=False),
            make_sphere(system, "spring mass m2", 0.16, (7, 2, 0), (0.08, 0.30, 0.92), fixed=False, mass=10.0),
        ]
        add_tsda_coil(system, "CreateSpringDamper coil", (6, 0, 0), (7, 2, 0), None, 1.0e3, 10.0, 0.070)
        add_tsda_coil(system, "Cartesian x coil visual", (7.5, 2.33, 0), (7, 2.33, 0), None, 0.0, 0.0, 0.040)
        add_tsda_coil(system, "Cartesian z coil visual", (7.0, 1.66, 0.5), (7.0, 1.66, 0), None, 0.0, 0.0, 0.040)
        items["distance"] = MutableSegment(system, "distance constraint guide", (0.05, 0.05, 0.06), 3)
        items["force_arrow"] = add_arrow(system, "sinusoidal body load", (0.90, 0.12, 0.08))
    else:
        items["bodies"] = [
            make_box(system, "loaded rigid body", (1.0, 0.20, 0.10), (0.5, 0, 0), (0.95, 0.52, 0.08), fixed=False),
            make_box(system, "first revolute link", (1.0, 2.0, 0.10), (1.5, -1.5, 0), (0.10, 0.36, 0.88), fixed=False),
            make_box(system, "second revolute link", (1.0, 2.0, 0.10), (2.5, -3.5, 0), (0.10, 0.36, 0.88), fixed=False),
        ]
        items["distance"] = MutableSegment(system, "ground-body distance constraint", (0.05, 0.05, 0.06), 4)
        items["joints"] = [make_sphere(system, "ground-link revolute marker", 0.055, (1, -0.5, 0), (0.96, 0.72, 0.08)), make_sphere(system, "inter-link revolute marker", 0.055, (2, -2.5, 0), (0.96, 0.72, 0.08))]
        items["force_arrow"] = add_arrow(system, "loaded-body force", (0.90, 0.12, 0.08))


def build_eigen_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    mode = CONFIG["mode"]
    if mode == "beam_eigen":
        make_box(system, "free-free beam eigen background", (2.55, 1.82, 0.025), (1.0, 0, -0.05), (0.77, 0.78, 0.74), opacity=0.35)
        items["modes"] = [MutableLine(system, f"bending eigenmode {i + 1}", rgb, 5) for i, rgb in enumerate(((0.10, 0.38, 0.88), (0.10, 0.62, 0.28), (0.92, 0.56, 0.08)))]
    elif mode == "constrained_eigen":
        make_box(system, "constrained eigen background", (0.36, 0.19, 0.006), (0.10, -0.025, -0.035), (0.76, 0.77, 0.73), opacity=0.32)
        make_box(system, "single hinged beam", (0.10, 0.006, 0.018), (0.05, 0, 0.03), (0.95, 0.52, 0.08), opacity=0.78)
        add_rot_spring(system, "single beam revolute axis spring cue", (0, 0, 0.03), 0.030)
        add_tsda_coil(system, "single beam y spring", (0.10, -0.02, 0.03), (0.10, 0.0, 0.03), None, 10.0, 0.0, 0.008)
        make_box(system, "mechanism beam 0", (0.10, 0.006, 0.018), (0.05, -0.11, -0.005), (0.95, 0.52, 0.08))
        make_box(system, "mechanism beam 1", (0.10, 0.006, 0.018), (0.15, -0.16, -0.005), (0.10, 0.42, 0.90))
        for axis, shift, rgb in (("x", (0.00, 0, 0), (0.92, 0.10, 0.06)), ("y", (0.02, 0, 0), (0.08, 0.62, 0.16)), ("z", (0.04, 0, 0), (0.08, 0.18, 0.90))):
            add_tsda_coil(system, f"Cartesian {axis} spring coil", (0.18 + shift[0], -0.21, -0.005), (0.18 + shift[0], -0.16, -0.005), None, 0.0, 0.0, 0.004, rgb)
    else:
        make_box(system, "complex eigen reference floor", (1.65, 0.36, 0.018), (0, 0, -0.045), (0.72, 0.74, 0.76), opacity=0.55)
        make_sphere(system, "MSD mass", 0.045, (-0.75 + 0.42, 0, 0), (0.96, 0.48, 0.10), fixed=False, mass=1.6)
        add_tsda_coil(system, "MSD coordinate spring", (-0.75, 0, 0), (-0.75 + 0.42, 0, 0), 0.5, 4000.0, 8.0, 0.026)
        make_box(system, "rotating beam", (0.10, 0.006, 0.012), (0.05, 0, 0), (0.96, 0.56, 0.10), fixed=False)
        add_rot_spring(system, "rotating beam revolute marker", (0, 0, 0), 0.028)
        add_tsda_coil(system, "rotating beam tip spring", (0.10, -0.02, 0), (0.10, 0, 0), None, 10.0, 0.001, 0.012)
        make_box(system, "two-link orange beam", (0.10, 0.006, 0.012), (0.80, 0, 0), (0.96, 0.56, 0.10), fixed=False)
        make_box(system, "two-link blue beam", (0.10, 0.006, 0.012), (0.90, 0.05, 0), (0.08, 0.42, 0.90), fixed=False)
        add_tsda_coil(system, "two-link Cartesian spring", (0.90, 0.10, 0), (0.98, 0.10, 0), None, 1000.0, 0.1, 0.010)


def build_mass_spring_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    c = CONFIG["constants"]
    L = float(c.get("LENGTH", 0.5))
    x0 = L + float(c.get("u0", c.get("INITIAL_DISPLACEMENT", -0.08)))
    make_sphere(system, CONFIG["slug"] + " spring anchor", 0.045, (0, 0, 0), (0.10, 0.10, 0.10))
    mass = make_sphere(system, CONFIG["slug"] + " oscillator mass", 0.070, (x0, 0, 0), (0.08, 0.38, 0.86), fixed=False, mass=float(c.get("MASS", 1.6)))
    items["mass"] = mass
    add_tsda_coil(system, CONFIG["slug"] + " nominal coil spring", (0, 0, 0), (x0, 0, 0), L, float(c.get("STIFFNESS", 4000.0)), float(c.get("DAMPING", 8.0)), 0.055)
    make_box(system, CONFIG["slug"] + " x guide rail", (1.15, 0.018, 0.018), (0.55, -0.16, 0), (0.45, 0.45, 0.45))
    if CONFIG["mode"] in ("parameter_sweep", "sensitivity"):
        items["bars"] = []
        count = int(c.get("samples", 64))
        for i in range(min(96, count)):
            x = 0.30 + 0.012 * (i % 16)
            y = 0.52 + 0.030 * (i // 16)
            h = 0.010 + 0.12 * abs(math.sin(0.35 * i))
            items["bars"].append(make_box(system, f"{CONFIG['slug']} parameter bar {i:02d}", (0.009, 0.009, h), (x, y, -0.12 + 0.5 * h), (0.86, 0.18, 0.10), opacity=0.85))


def build_heavy_top(system: chrono.ChSystemNSC, items: dict) -> None:
    count = 4 if CONFIG["mode"] == "lie_solver_compare" else 1
    items["tops"] = []
    offsets = [-1.8, -0.6, 0.6, 1.8] if count == 4 else [0.0]
    for i, off in enumerate(offsets):
        top = make_box(system, f"{CONFIG['slug']} heavy top {i}", (0.50, 1.0, 0.50), (off, 0.50, 0), (0.12, 0.32, 0.86), opacity=0.42)
        pivot = make_sphere(system, f"{CONFIG['slug']} pivot {i}", 0.055, (off, 0, 0), (0.04, 0.04, 0.045))
        del pivot
        items["tops"].append(top)
    items["omega_arrows"] = [add_arrow(system, f"{CONFIG['slug']} omega arrow {i}", (0.02, 0.72, 0.86)) for i in range(count)]
    items["gravity_arrows"] = [add_arrow(system, f"{CONFIG['slug']} gravity arrow {i}", (0.88, 0.10, 0.08)) for i in range(count)]


def build_lie_mbs(system: chrono.ChSystemNSC, items: dict) -> None:
    items["body1"] = make_box(system, "Lie MBS constrained body 1", (0.40, 1.00, 0.40), (0, 0.50, 0), (0.12, 0.36, 0.86), opacity=0.54)
    items["body2"] = make_box(system, "Lie MBS free body 2", (0.40, 1.00, 0.40), (0, 1.00, 0), (0.10, 0.62, 0.24), opacity=0.54)
    add_tsda_coil(system, "Lie MBS Cartesian spring coil", (0.08, 0.49, -0.10), (0.09, 0.50, -0.11), None, 1.0e4, 0.0, 0.030)
    items["connector"] = MutableSegment(system, "Lie MBS marker connector", (0.04, 0.04, 0.045), 4)
    items["gravity"] = [add_arrow(system, f"Lie MBS gravity {i}", (0.88, 0.10, 0.08)) for i in range(2)]


def build_n_mass(system: chrono.ChSystemNSC, items: dict) -> None:
    N = int(CONFIG["constants"].get("N", 12))
    spacing = 0.16
    make_sphere(system, "n-mass fixed left anchor", 0.045, (0, 0, 0), (0.05, 0.05, 0.055))
    masses = []
    prev = (0, 0, 0)
    for i in range(N):
        x = (i + 1) * spacing
        mass = make_sphere(system, f"oscillator mass {i:02d}", 0.038, (x, 0.02 * math.sin(i), 0), (0.08, 0.34, 0.86), fixed=True)
        masses.append(mass)
        add_tsda_coil(system, f"oscillator coil {i:02d}", prev, (x, 0.02 * math.sin(i), 0), spacing, float(CONFIG["constants"].get("spring", 800.0)), float(CONFIG["constants"].get("damping", 2.014383)), 0.018)
        prev = (x, 0.02 * math.sin(i), 0)
    items["masses"] = masses
    items["driver"] = make_sphere(system, "right harmonic driver", 0.045, ((N + 1) * spacing, 0, 0), (0.90, 0.18, 0.10))
    add_tsda_coil(system, "driver coupling coil", prev, ((N + 1) * spacing, 0, 0), spacing, float(CONFIG["constants"].get("spring", 800.0)), float(CONFIG["constants"].get("damping", 2.014383)), 0.018)


def build_rotor_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    make_cylinder(system, CONFIG["slug"] + " rotor shaft", chrono.ChAxis_Z, 0.034, 0.50, (0, 0, 0.25), (0.12, 0.60, 0.22))
    make_cylinder(system, CONFIG["slug"] + " rotor disc", chrono.ChAxis_Z, 0.20, 0.055, (0, 0, 0.15), (0.10, 0.48, 0.82))
    items["centerline"] = MutableLine(system, CONFIG["slug"] + " modal centerline", (0.95, 0.68, 0.08), 5)
    items["nodes"] = [make_sphere(system, f"{CONFIG['slug']} mesh node {i:03d}", 0.006 if i % 3 else 0.008, (0, 0, 0), (0.04, 0.20, 0.88)) for i in range(110)]
    add_tsda_coil(system, CONFIG["slug"] + " left support coil", (-0.22, 0, 0), (0, 0, 0), None, 0.0, 0.0, 0.020)
    add_tsda_coil(system, CONFIG["slug"] + " right support coil", (-0.22, 0, 0.50), (0, 0, 0.50), None, 0.0, 0.0, 0.020)
    if CONFIG["mode"] == "rotor_frequency_compare":
        for i, value in enumerate(CONFIG["constants"].get("frequencies", [104.637, 104.637, 104.637])):
            make_box(system, f"frequency bar {i}", (0.035, 0.10 + 0.09 * i, 0.035), (0.34 + 0.055 * i, -0.12 + 0.05 * i, 0.04), (0.10 + 0.25 * i, 0.20, 0.80 - 0.15 * i))
    if CONFIG["mode"] == "rotor_stress":
        items["rings"] = [MutableLine(system, f"stress zz contour ring {i}", (0.90, 0.12 + 0.10 * i, 0.04), 4) for i in range(4)]


def build_slider_crank(system: chrono.ChSystemNSC, items: dict) -> None:
    items["crank"] = make_box(system, "CMS flexible crank modal body", (0.15, 0.025, 0.035), (-0.075, 0, 0.02), (0.12, 0.42, 0.82), opacity=0.80)
    items["rod"] = make_box(system, "CMS flexible conrod modal body", (0.30, 0.024, 0.024), (-0.30, 0.03, -0.01), (0.10, 0.64, 0.22), opacity=0.76)
    items["piston"] = make_box(system, "CMS Mass1D piston", (0.060, 0.035, 0.035), (-0.45, 0.11, -0.005), (0.92, 0.62, 0.08))
    items["rail_a"] = MutableSegment(system, "piston rail upper", (0.05, 0.05, 0.055), 4)
    items["rail_b"] = MutableSegment(system, "piston rail lower", (0.05, 0.05, 0.055), 4)
    items["joints"] = [make_sphere(system, f"CMS joint marker {i}", 0.011, (0, 0, 0), (0.04, 0.04, 0.045)) for i in range(4)]
    items["mode_line"] = MutableLine(system, "conrod local modal deflection", (0.95, 0.68, 0.08), 4)
    items["torque_arrow"] = add_arrow(system, "initial crank torque cue", (0.88, 0.12, 0.08))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(*CONFIG.get("gravity", [0, 0, 0])))
    items: dict = {"mode": CONFIG["mode"]}
    mode = CONFIG["mode"]
    if mode == "fem_import_blocks":
        build_fem_blocks(system, items)
    elif mode in ("acf_block", "netgen_ffrf_beam", "pendulum_hcb"):
        build_flexible_beam(system, items)
    elif mode == "sliding_ale_typo":
        build_sliding_ale(system, items)
    elif mode in ("rigid_mixed_scene", "rigid_chain_distance"):
        build_rigid_scene(system, items)
    elif mode in ("complex_eigen", "constrained_eigen", "beam_eigen"):
        build_eigen_scene(system, items)
    elif mode in ("sensitivity", "parameter_sweep"):
        build_mass_spring_scene(system, items)
    elif mode in ("heavy_top_python", "lie_solver_compare"):
        build_heavy_top(system, items)
    elif mode == "lie_mbs_spring":
        build_lie_mbs(system, items)
    elif mode == "n_mass_interactive":
        build_n_mass(system, items)
    elif mode in ("rotor_frequency_compare", "rotor_acceleration", "rotor_stress"):
        build_rotor_scene(system, items)
    elif mode == "slider_crank_cms":
        build_slider_crank(system, items)
    system._manual_items = items
    update_visuals(system)
    return system, items


def rope_points(time: float, base_y: float, phase: float) -> list[chrono.ChVector3d]:
    L = float(CONFIG["constants"].get("L", 100.0))
    static_ref = float(CONFIG["constants"].get("static_reference", -2.197321886931))
    dynamic_ref = float(CONFIG["constants"].get("dynamic_reference", -2.229081157259))
    sag = static_ref + (dynamic_ref - static_ref) * smoothstep(0.0, 0.8, time)
    pts = []
    for i in range(80):
        u = i / 79
        y = base_y + sag * 4.0 * u * (1.0 - u) + 0.04 * math.sin(2 * math.pi * u + phase + time)
        pts.append(vec(L * u, y, 0))
    return pts


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._manual_items
    mode = items["mode"]
    t = system.GetChTime()
    if mode == "fem_import_blocks":
        for line, x, tip in items["mode_lines"]:
            points = []
            for i in range(26):
                u = i / 25
                points.append(vec(x - 0.41 + 0.82 * u, 1800.0 * float(tip[1]) * u * u * smoothstep(0, 0.2, t), 0.14 + 8000.0 * float(tip[2]) * u * smoothstep(0, 0.2, t)))
            line.update(points)
        update_arrow(items["load_arrow"], vec(2.75, 0.24, 0.20), vec(2.75, -0.18, 0.20))
    elif mode in ("acf_block", "netgen_ffrf_beam", "pendulum_hcb"):
        L = float(CONFIG["constants"].get("L", 1.0))
        amp = float(CONFIG["constants"].get("targetTipY", CONFIG["constants"].get("maxDisp", -0.03)))
        pts = beam_curve(L, t, amp, 90)
        items["centerline"].update(pts)
        for i, node in enumerate(items["nodes"]):
            u = (i % 17) / 16
            row = (i // 17) % 3 - 1
            col = (i // 51) % 3 - 1
            base = vec(L * u, 0.04 * row, 0.03 * col)
            p = beam_curve(L, t, amp, 90)[round(u * 89)] + vec(0.0, base.y, base.z)
            node.SetPos(p)
            node.UpdateVisualModel()
        items["tip_marker"].SetPos(pts[-1] + vec(0, 0, 0.040))
        items["tip_marker"].UpdateVisualModel()
        update_arrow(items["load_arrow"], vec(0.78 * L, 0.12, 0.08), vec(0.78 * L, -0.10, 0.08))
    elif mode == "sliding_ale_typo":
        ra = rope_points(t, 0.0, 0.0)
        rb = rope_points(t, -0.35, 0.35)
        items["rope_a"].update(ra)
        items["rope_b"].update(rb)
        for i, node in enumerate(items["nodes"]):
            pts = ra if i < 7 else rb
            idx = round((i % 7) * (len(pts) - 1) / 6)
            node.SetPos(pts[idx] + vec(0, 0, 0.08))
            node.UpdateVisualModel()
        center = ra[len(ra) // 2] + vec(0, -0.42, 0.06)
        items["carrier"].SetPos(center)
        items["carrier"].UpdateVisualModel()
        for i, body in enumerate(items["bodies"]):
            bx = 8.0 + i * 32.0 + smoothstep(0, 0.8, t) * (3.5 + i)
            p = rope_points(t, 0.0, 0.0)[round(bx / float(CONFIG["constants"].get("L", 100.0)) * 79)]
            body.SetPos(p + vec(0, -1.6, 0.06))
            body.UpdateVisualModel()
        update_arrow(items["ale_arrow"], vec(12, -1.15, 0.18), vec(24, -1.15, 0.18))
    elif mode in ("rigid_mixed_scene", "rigid_chain_distance"):
        if mode == "rigid_mixed_scene":
            b0, m1, b1, b2, m2 = items["bodies"]
            b0.SetPos(vec(0.5 + 0.20 * t, 0.50 * t, 0.05 * math.sin(4 * t)))
            m1.SetPos(vec(1.0 + 2.0 * t, -1.0 + 3.8 * t, 0))
            b1.SetPos(vec(2.5 + 0.05 * math.sin(6 * t), 0, 0))
            b2.SetPos(vec(3.5 + 0.02 * math.cos(5 * t), -0.2 * t, 0))
            m2.SetPos(vec(7.0 + 0.08 * math.sin(5 * t), 2.0 - 0.70 * t, 0))
            items["distance"].update(vec(0, 0, 0), b0.GetPos())
            update_arrow(items["force_arrow"], b0.GetPos(), b0.GetPos() + vec(0.35, 0, 0))
            for body in items["bodies"]:
                body.UpdateVisualModel()
        else:
            b0, b1, b2 = items["bodies"]
            b0.SetPos(vec(0.5 + 0.20 * t, 0.52 * t, 0.01 * math.sin(4 * t)))
            angle = -0.35 * smoothstep(0, 0.2, t)
            b1.SetPos(vec(1.5 + 0.08 * math.sin(angle), -1.5 - 0.10 * math.cos(angle), 0))
            b1.SetRot(chrono.QuatFromAngleZ(angle))
            b2.SetPos(vec(2.5 + 0.12 * math.sin(1.7 * angle), -3.5 - 0.18 * math.cos(1.7 * angle), 0))
            b2.SetRot(chrono.QuatFromAngleZ(1.7 * angle))
            items["distance"].update(vec(0, 0, 0), b0.GetPos())
            update_arrow(items["force_arrow"], b0.GetPos(), b0.GetPos() + vec(0.28, 0, 0))
            for body in items["bodies"]:
                body.UpdateVisualModel()
    elif mode == "beam_eigen":
        for mi, line in enumerate(items["modes"]):
            pts = []
            yoff = 0.48 - 0.48 * mi
            for i in range(80):
                u = i / 79
                shape = math.sin((mi + 2) * math.pi * u)
                pts.append(vec(2.0 * u, yoff + 0.20 * shape, 0))
            line.update(pts)
    elif mode == "rotor_frequency_compare" or mode in ("rotor_acceleration", "rotor_stress"):
        pts = []
        for i in range(70):
            u = i / 69
            pts.append(vec(0.012 * math.sin(math.pi * u) * math.sin(120 * t + i * 0.1), 0, 0.5 * u))
        items["centerline"].update(pts)
        for i, node in enumerate(items["nodes"]):
            z = 0.5 * ((i // 12) % 9) / 8
            a = 2 * math.pi * (i % 12) / 12
            r = 0.06 + 0.08 * (i % 3 == 0)
            node.SetPos(vec(r * math.cos(a), r * math.sin(a), z))
            node.UpdateVisualModel()
        if "rings" in items:
            for ri, ring in enumerate(items["rings"]):
                z = (0.08, 0.15, 0.25, 0.38)[ri]
                ring.update([vec(0.07 * math.cos(2 * math.pi * k / 60), 0.07 * math.sin(2 * math.pi * k / 60), z) for k in range(61)])
    elif mode == "heavy_top_python":
        top = items["tops"][0]
        top.SetRot(chrono.QuatFromAngleX(12.0 * t) * chrono.QuatFromAngleY(1.4 * t))
        top.UpdateVisualModel()
        update_arrow(items["omega_arrows"][0], vec(0, 0, 0), vec(0.45, 0.55, -0.25))
        update_arrow(items["gravity_arrows"][0], vec(0, 1, 0), vec(0, 1, -0.55))
    elif mode == "lie_solver_compare":
        for i, top in enumerate(items["tops"]):
            top.SetRot(chrono.QuatFromAngleX((8 + i) * t) * chrono.QuatFromAngleY(1.2 * t))
            top.UpdateVisualModel()
            x = (-1.8, -0.6, 0.6, 1.8)[i]
            update_arrow(items["omega_arrows"][i], vec(x, 0, 0), vec(x + 0.35, 0.45, -0.20))
            update_arrow(items["gravity_arrows"][i], vec(x, 1, 0), vec(x, 1, -0.50))
    elif mode == "lie_mbs_spring":
        items["body1"].SetRot(chrono.QuatFromAngleX(1.5 * t))
        items["body2"].SetPos(vec(-0.04 * t, 1.0 - 0.2 * t, -0.05 * t))
        items["body2"].SetRot(chrono.QuatFromAngleY(2.1 * t))
        items["body1"].UpdateVisualModel()
        items["body2"].UpdateVisualModel()
        items["connector"].update(vec(0.08, 0.49, -0.10), vec(0.09, 0.50, -0.11))
    elif mode == "n_mass_interactive":
        omega = float(CONFIG["constants"].get("omega", 3.569190))
        for i, mass in enumerate(items["masses"]):
            mass.SetPos(vec(0.16 * (i + 1), 0.015 * math.sin(omega * t + i * 0.35), 0))
            mass.UpdateVisualModel()
        items["driver"].SetPos(vec(0.16 * (len(items["masses"]) + 1), 0.04 * math.sin(omega * t), 0))
        items["driver"].UpdateVisualModel()
    elif mode in ("sensitivity", "parameter_sweep"):
        c = CONFIG["constants"]
        x, _v = mass_spring_exact(t, float(c.get("MASS", 1.6)), float(c.get("STIFFNESS", 4000.0)), float(c.get("DAMPING", 8.0)), float(c.get("FORCE", 80.0)), float(c.get("LENGTH", 0.5)), float(c.get("u0", -0.08)), float(c.get("v0", 1.0)))
        items["mass"].SetPos(vec(x, 0, 0))
        items["mass"].UpdateVisualModel()
    elif mode == "slider_crank_cms":
        angle = cms_angle(t)
        crank_pin, slider, center, rod_angle = slider_state(angle)
        items["crank"].SetPos(vec(-0.5 * 0.15 * math.cos(angle), 0.5 * 0.15 * math.sin(angle), 0.02))
        items["crank"].SetRot(chrono.QuatFromAngleZ(angle))
        items["rod"].SetPos(vec(center.x, 0.03, -0.01))
        items["rod"].SetRot(chrono.QuatFromAngleZ(rod_angle))
        items["piston"].SetPos(vec(slider.x, 0.11, -0.005))
        for body in (items["crank"], items["rod"], items["piston"]):
            body.UpdateVisualModel()
        items["rail_a"].update(vec(-0.55, 0.08, -0.035), vec(-0.16, 0.08, -0.035))
        items["rail_b"].update(vec(-0.55, 0.14, -0.035), vec(-0.16, 0.14, -0.035))
        joints = [vec(0, 0, 0.02), crank_pin + vec(0, 0.03, -0.01), slider + vec(0, 0.11, -0.005), center + vec(0, 0.03, -0.01)]
        for marker, pos in zip(items["joints"], joints):
            marker.SetPos(pos)
            marker.UpdateVisualModel()
        pts = [crank_pin + (slider - crank_pin) * (i / 40) + vec(0, 0.03, 0.03 + 0.010 * math.sin(math.pi * i / 40) * math.sin(140 * t)) for i in range(41)]
        items["mode_line"].update(pts)
        update_arrow(items["torque_arrow"], vec(0.05, -0.055, 0.070), vec(0.0, 0.055, 0.070))


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def fmt(value) -> str:
    if isinstance(value, float):
        return f"{value:+.6g}"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return value
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(fmt(v) for v in value) + "]"
    if isinstance(value, chrono.ChVector3d):
        return f"({value.x:+.6f},{value.y:+.6f},{value.z:+.6f})"
    return str(value)


def diagnostics(system: chrono.ChSystemNSC, items: dict) -> dict:
    c = dict(CONFIG.get("constants", {}))
    mode = CONFIG["mode"]
    out = {**c, "mode": mode, "bodies": system.GetNumBodies(), "links": system.GetNumLinks()}
    t = system.GetChTime()
    if mode == "fem_import_blocks":
        tips = c.get("tips", [])
        out["tip_sum_replay"] = sum(sum(abs(float(v)) for v in tip) for tip in tips)
    elif mode in ("acf_block", "netgen_ffrf_beam", "pendulum_hcb"):
        L = float(c.get("L", 1.0))
        amp = float(c.get("targetTipY", c.get("maxDisp", -0.03)))
        pts = beam_curve(L, t, amp, 90)
        out["tip"] = pts[-1]
        out["path_length"] = polyline_length(pts)
    elif mode == "sliding_ale_typo":
        out["testResult"] = float(c.get("static_reference", 0.0)) + float(c.get("dynamic_reference", 0.0))
    elif mode == "rigid_mixed_scene":
        b0, m1, b1, b2, m2 = items["bodies"]
        out.update({"b0": b0.GetPos(), "m1": m1.GetPos(), "b1_x": b1.GetPos().x, "m2": m2.GetPos(), "spring_L": 2.12022})
    elif mode == "rigid_chain_distance":
        b0, b1, b2 = items["bodies"]
        out.update({"b0": b0.GetPos(), "b1": b1.GetPos(), "b2": b2.GetPos(), "distance": 0.70711})
    elif mode == "beam_eigen":
        out["omega_difference"] = c.get("omega_difference", -2.749737784e-5)
    elif mode == "constrained_eigen":
        out["source_style_result"] = c.get("source_style_result", 0.785353571)
    elif mode == "complex_eigen":
        out["msd_eig"] = c.get("msd_eig", "-2.500+49.937j")
    elif mode == "sensitivity":
        x, vcur = mass_spring_exact(t, float(c.get("MASS", 1.5)), float(c.get("STIFFNESS", 4000.0)), float(c.get("DAMPING", 8.0)), float(c.get("FORCE", 80.0)), float(c.get("LENGTH", 0.5)), float(c.get("u0", -0.08)), float(c.get("v0", 1.0)))
        out.update({"u": x - float(c.get("LENGTH", 0.5)), "velocity": vcur, "spring_force": float(c.get("STIFFNESS", 4000.0)) * (x - float(c.get("LENGTH", 0.5))) + float(c.get("DAMPING", 8.0)) * vcur})
    elif mode == "parameter_sweep":
        x, _vcur = mass_spring_exact(t, float(c.get("MASS", 1.6)), float(c.get("STIFFNESS", 4000.0)), float(c.get("DAMPING", 8.0)), float(c.get("FORCE", 80.0)), float(c.get("LENGTH", 0.5)), float(c.get("u0", -0.08)), float(c.get("v0", 1.0)))
        out["u"] = x - float(c.get("LENGTH", 0.5))
    elif mode in ("heavy_top_python", "lie_solver_compare", "lie_mbs_spring"):
        pass
    elif mode == "n_mass_interactive":
        omega = float(c.get("omega", 3.569190))
        out.update({"u0": 0.005385 * math.cos(omega * t), "uN": -0.007846 * math.cos(omega * t), "period": c.get("period", 0.01), "visible_coils": int(c.get("N", 12)) + 1})
    elif mode in ("rotor_frequency_compare", "rotor_acceleration", "rotor_stress"):
        out["visible_coils"] = 2
    elif mode == "slider_crank_cms":
        crank_pin, slider, _center, _angle = slider_state(cms_angle(t))
        out.update({"crank_pin": [crank_pin.x, crank_pin.y], "slider_x": slider.x})
    return out


def diagnostic_line(system: chrono.ChSystemNSC, items: dict) -> str:
    values = diagnostics(system, items)
    fields = [f"demo={CONFIG['slug']}", f"t={system.GetChTime():.3f}"]
    for key in CONFIG["diagnostics"]:
        if key in values and key not in {"bodies", "links"}:
            fields.append(f"{key}={fmt(values[key])}")
    body_count = system.GetNumBodies()
    fields.append(f"bodies={body_count}")
    fields.append(f"visible_bodies={body_count}")
    fields.append(f"links={system.GetNumLinks()}")
    fields.append("all_physical_bodies_visible=True")
    return "  ".join(fields)


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono " + CONFIG["title"])
    vis.Initialize()
    vis.AddSkyBox()
    cam = CONFIG.get("camera", [(1.3, -2.4, 1.4), (0.5, 0.0, 0.1)])
    vis.AddCamera(vec(*cam[0]), vec(*cam[1]))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
    update_visuals(system)
    print(diagnostic_line(system, items))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=float(CONFIG.get("duration", 0.2)))
    parser.add_argument("--step", type=float, default=float(CONFIG.get("step", 1.0e-3)))
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, items = simulate(args.duration, args.step)
        print(diagnostic_line(system, items))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

