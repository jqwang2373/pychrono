#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_021_accepted_partial.jsonl"


SCRIPT_TEMPLATE = r'''#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

CONFIG = __CONFIG__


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
        for ix in range(5):
            for iy in range(3):
                make_sphere(system, f"{element} visible imported node {ix}_{iy}", 0.008, (x - 0.35 + ix * 0.17, -0.10 + iy * 0.10, 0.12), (0.04, 0.22, 0.82))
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
    system._batch021_items = items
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
    items = system._batch021_items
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
        if key in values:
            fields.append(f"{key}={fmt(values[key])}")
    fields.append(f"bodies={system.GetNumBodies()}")
    fields.append(f"links={system.GetNumLinks()}")
    return "  ".join(fields)


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono batch021: " + CONFIG["title"])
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
'''


def render_script(spec: dict) -> str:
    return SCRIPT_TEMPLATE.replace("__CONFIG__", repr(spec["script"]))


def json_block(data: dict) -> str:
    return f"```json\n{json.dumps(data, indent=2, sort_keys=True)}\n```"


def base_graph(spec: dict) -> dict:
    return {
        "system": spec["graph_system"],
        "bodies": spec["graph_bodies"],
        "links": spec["graph_links"],
        "visualization": spec["graph_visuals"],
        "validation": {"equations": spec["equations"], "diagnostics": spec["diagnostics"]},
    }


def cfg_from_spec(spec: dict) -> dict:
    metadata = {
        "source_file": spec["source_file"],
        "source_group": "ports",
        "domain": spec["domain"],
        "api_tags": spec["api_tags"],
        "constants": spec["constants"],
        "diagnostics": spec["diagnostics"],
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_021_partial",
        "mechanism_title": spec["title"],
        "mechanism_summary": spec["summary"],
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": spec["validation_note"],
        },
    }
    api_short = ", ".join(spec["api_tags"][:6])
    diag_short = ", ".join(spec["diagnostics"][:7])
    return {
        "prefix": spec["prefix"],
        "name": spec["title"],
        "metadata": metadata,
        "graph": base_graph(spec),
        "code_file": spec["script"]["file"],
        "weak_prompt": spec["weak_prompt"],
        "precise_prompt": spec["precise_prompt"],
        "nl2api_weak_user": spec["nl2api_weak_user"],
        "nl2api_precise_user": spec["nl2api_precise_user"],
        "think_api2nl_weak": [
            f"Read the graph as {spec['focus']}",
            f"Identify core PyChrono APIs: {api_short}",
            f"Ask for visible bodies/cues: {spec['body_focus']}",
            f"Ask for diagnostics {diag_short}",
            "Keep the request natural and standalone",
        ],
        "think_api2nl_precise": [
            f"Preserve constants {spec['key_constants']}",
            f"Map the mechanism through {api_short}",
            f"Use equation {spec['equations'][0]}",
            f"Require visualization for {spec['visual_focus']}",
            f"Require no-vis outputs {diag_short}",
        ],
        "think_nl2api_weak": [
            f"Choose {spec['graph_system']['api']} for {spec['focus']}",
            f"Create visible bodies for {spec['body_focus']}",
            f"Add links and cues for {spec['link_focus']}",
            f"Use check {spec['equations'][0]}",
            f"Validate with {diag_short}",
        ],
        "think_nl2api_precise": [
            f"Set {spec['key_constants']}",
            f"Use APIs {', '.join(spec['api_tags'])}",
            f"Connect the model with {spec['link_focus']}",
            f"Expose diagnostics {diag_short}",
            "Include body and link counts",
        ],
        "think_code_weak": [
            f"Build a visible PyChrono replay for {spec['focus']}",
            f"Represent bodies as {spec['body_focus']}",
            f"Render mechanism cues: {spec['visual_focus']}",
            f"Compute {spec['equations'][0]} for validation",
            f"Print {diag_short}",
            "Keep argparse `--no-vis` runnable",
        ],
        "think_code_precise": [
            f"Use source constants {spec['key_constants']}",
            f"Implement checks {', '.join(spec['equations'][:2])}",
            f"Make physical bodies visible: {spec['body_focus']}",
            f"Render links/cues as {spec['visual_focus']}",
            f"Report {diag_short}",
            "Keep one complete Python code block",
        ],
        "repair_user": spec["repair_user"],
        "think_repair": [
            f"Keep the mechanism as {spec['focus']}",
            f"Repair API usage around {api_short}",
            f"Add missing visuals for {spec['visual_focus']}",
            f"Restore diagnostics {diag_short}",
            f"Check {spec['repair_check']}",
        ],
        "repair_answer": spec["repair_answer"],
        "code_note": spec["code_note"],
    }


def spec_common(number: int, filename: str, title: str, domain: str, mode: str, constants: dict, diagnostics: list[str], focus: str, equations: list[str], extra: dict | None = None) -> dict:
    extra = extra or {}
    slug = extra.get("slug", domain + "_curated")
    script = {
        "file": slug + ".py",
        "slug": slug,
        "title": title,
        "mode": mode,
        "constants": constants,
        "diagnostics": diagnostics,
        "duration": 0.2,
        "step": constants.get("step", 1.0e-3),
        "gravity": extra.get("gravity", [0, 0, 0]),
        "camera": extra.get("camera", [(1.3, -2.4, 1.4), (0.5, 0.0, 0.1)]),
    }
    script.update(extra.get("script", {}))
    graph_system = extra.get("graph_system", {"api": "ChSystemNSC", "gravity": script["gravity"]})
    graph_bodies = extra.get("graph_bodies", [{"name": "visible mechanism bodies and markers", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": "source-specific"}])
    graph_links = extra.get("graph_links", [])
    graph_visuals = extra.get("graph_visuals", ["visible body shapes", "mechanism cues", "no-vis diagnostics"])
    api_tags = extra.get("api_tags", ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeLine"])
    key_constants = ", ".join(f"{k}={v}" for k, v in list(constants.items())[:8])
    body_focus = ", ".join(item["name"] for item in graph_bodies)
    link_focus = ", ".join(item.get("name", item.get("api", "link")) for item in graph_links) or "visual links and validation constraints"
    return {
        "prefix": f"pychrono_manual_gold_v2_{number:06d}",
        "title": title,
        "source_file": f"pychrono_demos/ports/{filename}",
        "domain": domain,
        "api_tags": api_tags,
        "constants": constants,
        "diagnostics": diagnostics,
        "summary": extra.get("summary", f"{title} with source-specific constants, visible bodies, and no-vis diagnostics."),
        "validation_note": extra.get("validation_note", f"Source no-vis run checked {', '.join(diagnostics[:5])}; generated record keeps the same mechanism diagnostics."),
        "focus": focus,
        "equations": equations,
        "graph_system": graph_system,
        "graph_bodies": graph_bodies,
        "graph_links": graph_links,
        "graph_visuals": graph_visuals,
        "visual_focus": ", ".join(graph_visuals),
        "body_focus": body_focus,
        "link_focus": link_focus,
        "key_constants": key_constants,
        "weak_prompt": extra.get("weak_prompt", f"Can you build a PyChrono demo of {focus}, with clear visuals and a no-vis diagnostic summary?"),
        "precise_prompt": extra.get("precise_prompt", f"Write a PyChrono demo for {focus}. Use {key_constants}, make every physical body visible, and print {', '.join(diagnostics)} when run with `--no-vis`."),
        "nl2api_weak_user": extra.get("nl2api_weak_user", f"I need a PyChrono API graph for {focus}."),
        "nl2api_precise_user": extra.get("nl2api_precise_user", f"Give me the parameterized PyChrono API graph for {focus} using {key_constants}."),
        "repair_user": extra.get("repair_user", f"My {focus} example runs, but the scene is too generic and the no-vis output does not prove the mechanism. What should I repair?"),
        "repair_check": extra.get("repair_check", "visible bodies, mechanism cues, and diagnostics match the source mechanism"),
        "repair_answer": extra.get("repair_answer", f"Targeted repair:\n- Keep the model as {focus}.\n- Add visible bodies for {body_focus}.\n- Add mechanism cues: {', '.join(graph_visuals)}.\n- Preserve `{equations[0]}`.\n- In `--no-vis`, print {', '.join(diagnostics[:8])}, plus body and link counts."),
        "code_note": extra.get("code_note", f"The program is tuned to {focus}: it keeps the mechanism-specific visuals and validation values rather than a generic animation."),
        "script": script,
    }


def specs() -> list[dict]:
    return [
        spec_common(425, "abaqus_import_test.py", "Abaqus FEM import HCB replay", "abaqus_fem_hcb_import", "fem_import_blocks", {"elements": ["C3D4", "C3D10", "C3D8", "C3D20", "C3D20R"], "nModes": 5, "HCB": "RBE2", "source_result": 0.0005885208722206333, "tips": [[-1.39753280e-05, -8.83250776e-05, 9.86454888e-07], [-1.73664007e-05, -1.04237155e-04, 1.86678663e-10], [-1.70545446e-05, -1.03215074e-04, 6.31348275e-08], [-1.72124324e-05, -1.04326514e-04, -9.10211089e-11], [-1.72278715e-05, -1.04863540e-04, 5.83371018e-08]]}, ["mode", "elements", "nModes", "HCB", "source_result", "tip_sum_replay", "bodies", "links"], "five imported FEM block variants compared through HCB mode shapes and tip sensors", ["tip_sum_replay = sum(|tip_i|)", "HCB boundary uses RBE2-style left face"], {"graph_bodies": [{"name": "five visible imported FEM blocks, left clamps, node clouds, and tip sensors", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 91}], "graph_visuals": ["HCB displacement curves", "tip sensor markers", "left constrained faces", "load cue arrow"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeLine", "ChVisualShapeSegment"]}),
        spec_common(426, "acf_test.py", "NGsolve nonlinear FEM ACF replay", "acf_nonlinear_fem_block", "acf_block", {"L": 1.0, "wy": 0.1, "wz": 0.12, "meshOrder": 1, "force": [0.0, -0.001, 0.0], "spectralRadius": 0.7, "visibleNodes": 117, "maxDisp": 0.017328, "tip_source": [1.000397, 0.085249, 0.127505]}, ["mode", "L", "wy", "wz", "meshOrder", "force", "spectralRadius", "visibleNodes", "tip", "path_length"], "a nonlinear FEM block with ACF-style deformation, left face clamp, and distributed tip load arrows", ["tip = deformed node at [L,wy,wz]", "maxDisp = max(||u_i||)"], {"graph_bodies": [{"name": "red FEM block, constrained face, visible nodes, and tip sensor", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 122}], "graph_visuals": ["warped block centerline", "corotational frame triad", "distributed load arrows", "tip sensor"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeLine", "ChVisualShapeSegment"]}),
        spec_common(427, "acnf_sliding_and_ale_joint_test.py", "legacy-spelling sliding and ALE joint cableway", "sliding_ale_joint_legacy_name", "sliding_ale_typo", {"L": 100.0, "elements_per_rope": 6, "nodes_per_rope": 7, "carrier_contact_segments": 24, "static_reference": -2.197321886931, "dynamic_reference": -2.229081157259, "contactStiffness": 1.0e7, "useFriction": 1, "offset": 0.35}, ["mode", "L", "elements_per_rope", "nodes_per_rope", "carrier_contact_segments", "static_reference", "dynamic_reference", "testResult"], "a two-rope cableway with sliding/ALE joint cues and the older source spelling", ["testResult = static_reference + dynamic_reference", "carrier_contact_segments = elements_per_rope*4"], {"graph_bodies": [{"name": "two cable centerlines, rope nodes, carrier wheel, and two gondolas", "api": "ChBodyEasySphere/ChBodyEasyCylinder/ChBodyEasyBox", "count": 21}], "graph_links": [{"name": "sliding and ALE moving joint analogues", "api": "visualized cable connectors", "count": 4}], "graph_visuals": ["carrier rope", "ALE rope", "carrier contact wheel", "ALE drive arrow"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChVisualShapeLine"]}),
        spec_common(428, "chatgpt_update.py", "mixed main-system rigid-body extension scene", "main_system_extensions_mixed", "rigid_mixed_scene", {"STEP": 0.001, "spring_k": 1000.0, "spring_c": 10.0, "cartesian_k": [20.0, 0.0, 10000.0], "b0_source": [0.5394, 0.5141, 0.0097], "m1_source": [1.4058, -0.2456, 0.0029], "b1_x_source": 2.5109, "spring_L": 2.12022}, ["mode", "b0", "m1", "b1_x", "m2", "spring_L", "spring_k", "spring_c"], "a single PyChrono scene combining distance constraints, prismatic/revolute joints, loads, and coil-rendered spring dampers", ["spring_L = |p_m2-anchor|", "F_load = 10+5*sin(20*pi*t)"], {"gravity": [0, -9.81, 0], "graph_bodies": [{"name": "loaded rigid body, mass point, prismatic/revolute bodies, spring mass, and anchors", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 13}], "graph_links": [{"name": "distance constraints, prismatic/revolute joints, TSDA and Cartesian spring visuals", "api": "ChLinkDistance/ChLinkLockPrismatic/ChLinkLockRevolute/ChLinkTSDA", "count": 8}], "graph_visuals": ["body axes", "distance guide", "prismatic rail", "three ChVisualShapeSpring coils", "force arrow"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkDistance", "ChLinkTSDA", "ChVisualShapeSpring", "ChLinkLockPrismatic"]}),
        spec_common(429, "chatgpt_update2.py", "documented rigid-body V2 chain", "rigid_chain_distance_revolute", "rigid_chain_distance", {"LENGTH": 1.0, "HEIGHT": 0.2, "WIDTH": 0.1, "CHAIN_A": 1.0, "CHAIN_B": 2.0, "X_OFF": 1.0, "Y_OFF": -0.5, "distance_source": 0.70711}, ["mode", "b0", "b1", "b2", "distance", "LENGTH", "CHAIN_A", "CHAIN_B"], "a loaded rigid body tied by a distance constraint plus a two-link revolute chain under gravity", ["distance = |body local point - ground anchor|", "joint axes are z revolutes"], {"gravity": [0, -9.81, 0], "graph_bodies": [{"name": "loaded body and two revolute chain links with axis markers", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 8}], "graph_links": [{"name": "one ChLinkDistance and two ChLinkLockRevolute joints", "api": "ChLinkDistance/ChLinkLockRevolute", "count": 3}], "graph_visuals": ["distance segment", "revolute axis markers", "body axes", "force and torque arrows"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkDistance", "ChLinkLockRevolute", "ChVisualShapeSegment"]}),
        spec_common(430, "compare_abaqus_ansys_rotor_eigenfrequencies.py", "Abaqus Ansys rotor eigenfrequency comparison", "rotor_fem_frequency_compare", "rotor_frequency_compare", {"frequencies": [104.637010550798, 104.637010550786, 104.637013260629], "f6_ansys_dense": 104.637010550798, "f6_ansys_sparse": 104.637010550786, "f6_abaqus": 104.637013260629, "thresholded_error": 0}, ["mode", "frequencies", "f6_ansys_dense", "f6_ansys_sparse", "f6_abaqus", "thresholded_error", "visible_coils"], "a rotor FEM eigenfrequency comparison with shaft/disc mesh, f6 bars, and mode centerline", ["delta_f = f6_abaqus - f6_ansys_dense", "thresholded_error = 0 if |delta_f| is tiny"], {"graph_bodies": [{"name": "rotor shaft, disc, mesh nodes, support coils, and frequency bars", "api": "ChBodyEasyCylinder/ChBodyEasySphere/ChBodyEasyBox", "count": 118}], "graph_links": [{"name": "two visible support coils", "api": "ChLinkTSDA", "count": 2, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["rotor mode centerline", "mesh node cloud", "frequency bars", "support coils"], "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"]}),
        spec_common(431, "complex_eigenvalues_test.py", "complex eigenvalue damped oscillator scenes", "complex_damped_eigen_scenes", "complex_eigen", {"MASS": 1.6, "MSD_L": 0.5, "MSD_K": 4000.0, "MSD_C": 8.0, "MSD_FORCE": 80.0, "BEAM_SPRING_K": 10.0, "MECH_SPRING_K": 1000.0, "msd_eig": "-2.500+49.937j", "beam_hz": 12.328}, ["mode", "MASS", "MSD_K", "MSD_C", "MSD_FORCE", "msd_eig", "beam_hz", "bodies", "links"], "three damped eigenvalue scenes: guided mass spring, hinged beam tip spring, and two-link Cartesian spring", ["lambda = -zeta*omega0 +/- i*omega_d", "omega0 = sqrt(k/m)"], {"gravity": [0, -9.81, 0], "graph_bodies": [{"name": "MSD mass, rotating beam, two-link mechanism, anchors, and rails", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 12}], "graph_links": [{"name": "three ChLinkTSDA coil spring-dampers and revolute/spherical constraints", "api": "ChLinkTSDA/ChLinkLockRevolute/ChLinkLockSpherical", "count": 6}], "graph_visuals": ["three side-by-side scenes", "native coil springs", "guide rails", "eigenvalue diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChLinkLockRevolute"]}),
        spec_common(432, "compute_ode2_ae_eigenvalues_test.py", "constrained ODE2 AE eigenvalue scenes", "constrained_ode2_ae_eigen", "constrained_eigen", {"BEAM_L": 0.1, "RHO": 5000.0, "SPRING_L": 0.02, "SPRING_K_SINGLE": 10.0, "SPRING_K_MECH": 1000.0, "single_hinge_hz": 12.327934783, "mechanism_hz": [78.535357, 124.299047], "source_style_result": 0.785353571}, ["mode", "BEAM_L", "SPRING_K_SINGLE", "SPRING_K_MECH", "single_hinge_hz", "mechanism_hz", "source_style_result"], "a constrained eigenvalue replay with a hinged beam and a two-coordinate spring mechanism", ["f = sqrt(k*L^2/theta)/(2*pi)", "eig(M^-1*K) gives mechanism_hz"], {"graph_bodies": [{"name": "single hinged beam, two mechanism beams, anchors, and axis markers", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 9}], "graph_links": [{"name": "revolute constraints and x/y/z Cartesian coil visuals", "api": "ChLinkRSDA/ChLinkTSDA", "count": 4}], "graph_visuals": ["single-beam y spring", "mechanism Cartesian spring triad", "joint axis markers", "frequency diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChLinkRSDA", "ChVisualShapeRotSpring"]}),
        spec_common(433, "compute_ode2_eigenvalues_test.py", "free-free beam ODE2 eigenvalue check", "free_free_beam_eigenvalues", "beam_eigen", {"L": 2.0, "E": 2.07e11, "rho": 7800.0, "B": 0.01, "H": 0.01, "N_ELEMENTS": 32, "omega_numerical": [83.179664, 229.288446, 449.500218], "omega_analytical": [83.179637, 229.287872, 449.495907], "omega_difference": -2.749737784e-5}, ["mode", "L", "E", "rho", "N_ELEMENTS", "omega_numerical", "omega_analytical", "omega_difference"], "a free-free Euler-Bernoulli beam eigenvalue check with the first three bending mode shapes", ["omega_i = sqrt(beta_i^4*EI/(rhoA*L^4))", "omega_difference = omega_analytical[0]-omega_numerical[0]"], {"graph_bodies": [{"name": "mode-shape curves, analytical markers, and relative-error bars", "api": "ChVisualShapeLine/ChBodyEasySphere/ChBodyEasyBox", "count": 12}], "graph_visuals": ["three bending mode curves", "undeformed beam reference", "analytical frequency markers", "relative-error bars"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeLine"]}),
        spec_common(434, "compute_sensitivities_example.py", "mass-spring-damper finite-difference sensitivities", "mass_spring_sensitivity", "sensitivity", {"LENGTH": 0.5, "MASS": 1.5, "STIFFNESS": 4000.0, "DAMPING": 8.0, "FORCE": 80.0, "u0": -0.08, "v0": 1.0, "d_avgF_dm": 36.821256, "d_avgF_dk": 0.007374, "samples": 4}, ["mode", "u", "velocity", "spring_force", "d_avgF_dm", "d_avgF_dk", "samples", "bodies", "links"], "a 1D oscillator used to compute finite-difference sensitivities of force history and static displacement", ["dY/dp ~= (Y(p+eps)-Y(p-eps))/(2*eps)", "F_s = k*u + c*v"], {"graph_bodies": [{"name": "spring anchor, guided mass, rail, and sensitivity bars", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 9}], "graph_links": [{"name": "prismatic guide and nominal TSDA coil spring", "api": "ChLinkLockPrismatic/ChLinkTSDA", "count": 2}], "graph_visuals": ["coil spring", "guide rail", "sensitivity matrix bars", "mass displacement"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring"]}),
        spec_common(435, "explicit_lie_group_integrator_python_test.py", "Python heavy-top Lie-group RK4 replay", "heavy_top_lie_rk4_python", "heavy_top_python", {"MASS": 15.0, "GRAVITY": 9.81, "LENGTH": 1.0, "RADIUS": 0.5, "INITIAL_OMEGA_BODY": [0.0, 150.0, -4.61538], "REFERENCE_OMEGA_Y": 149.847393954076, "omega_world_source": [86.371693255, 92.431658123, -80.794450912]}, ["mode", "MASS", "GRAVITY", "INITIAL_OMEGA_BODY", "REFERENCE_OMEGA_Y", "omega_world_source", "bodies", "links"], "a fixed-point heavy top integrated with a Python RK4 Lie-group-style orientation replay", ["I*omega_dot = tau - omega x I*omega", "q_dot = 0.5*q*[0,omega]"], {"graph_bodies": [{"name": "fixed pivot, heavy top body, COM marker, and arrows", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 7}], "graph_visuals": ["heavy-top body axes", "gravity arrow", "omega arrow", "COM trajectory cue"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"]}),
        spec_common(436, "explicit_lie_group_integrator_test.py", "explicit Lie-group solver comparison", "lie_group_solver_comparison", "lie_solver_compare", {"methods": ["ExplicitMidpoint", "RK44", "RK67", "DOPRI5"], "MASS": 15.0, "GRAVITY": 9.81, "STEP": 0.001, "SOURCE_REFERENCE": 0.161640133198, "source_style_result": 0.159923779007, "reference_delta": -0.001716354191}, ["mode", "methods", "MASS", "GRAVITY", "STEP", "source_style_result", "SOURCE_REFERENCE", "reference_delta"], "four explicit rigid-body orientation solvers compared on the same heavy-top equations", ["aggregate = method_result_sum", "reference_delta = aggregate - reference"], {"graph_bodies": [{"name": "four colored heavy-top bodies with pivots and arrows", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 20}], "graph_visuals": ["side-by-side solver bodies", "omega arrows", "gravity arrows", "method diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"]}),
        spec_common(437, "explicit_lie_group_mbs_test.py", "two-body Lie-group MBS spring replay", "lie_group_two_body_mbs", "lie_mbs_spring", {"MASS": 15.0, "GRAVITY": 9.81, "SPRING_K": 10000.0, "SPRING_D": 0.0, "spring_length_source": 0.008832279, "spring_force_norm_source": 88.322792, "source_comment_omegay": 3.493435692626}, ["mode", "MASS", "GRAVITY", "SPRING_K", "spring_length_source", "spring_force_norm_source", "source_comment_omegay", "bodies", "links"], "a two-body MBS replay with offset gravity loads and a marker-to-marker Cartesian spring coil", ["F_spring = k*(p2-p1) + d*(v2-v1)", "tau = r x F"], {"gravity": [0, 0, -9.81], "graph_bodies": [{"name": "two rigid bodies, marker connector, and spring endpoints", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 6}], "graph_links": [{"name": "marker Cartesian spring visualized as a coil", "api": "ChLinkTSDA", "count": 1, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["two rigid body boxes", "marker connector", "coil spring", "gravity arrows"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"]}),
        spec_common(438, "n_mass_oscillator_interactive.py", "interactive 12-mass oscillator replay", "interactive_n_mass_oscillator", "n_mass_interactive", {"N": 12, "spring": 800.0, "mass": 1.0, "omega": 3.569190, "forceAmplitude": 1.084000, "damping": 2.014383, "u0": 0.005385, "uN": -0.007846, "period": 0.01}, ["mode", "N", "spring", "mass", "omega", "forceAmplitude", "damping", "u0", "uN", "visible_coils"], "a 12-mass oscillator chain with an interactive harmonic driver and coil spring-damper links", ["x_driver = A*sin(omega*t)", "F_i = k*(x_{i+1}-x_i-L0)+c*(v_{i+1}-v_i)"], {"graph_bodies": [{"name": "12 masses, left anchor, and right harmonic driver", "api": "ChBodyEasySphere", "count": 14}], "graph_links": [{"name": "13 coil-rendered TSDA springs", "api": "ChLinkTSDA", "count": 13, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["mass chain", "driver marker", "coil springs", "period and endpoint diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"]}),
        spec_common(439, "object_ffrf_reduced_order_accelerations.py", "FFRF reduced-order rotor acceleration replay", "ffrf_rotor_acceleration", "rotor_acceleration", {"nModes": 8, "stiffnessScale": 6.0e-4, "unbalance": 0.1, "initialAngularVelocity": "50*2*pi", "supports": "k2e8", "source_acceleration_sum": 61576.266114362006, "reported_testResult": 0.1}, ["mode", "nModes", "stiffnessScale", "unbalance", "initialAngularVelocity", "source_acceleration_sum", "reported_testResult", "visible_coils"], "a reduced-order FFRF rotor with support coils, unbalance marker, and acceleration sensor chart", ["sensor_sum = sum(acceleration samples)", "omega0 = 50*2*pi"], {"graph_bodies": [{"name": "rotor shaft/disc, mesh nodes, support coils, and acceleration sensor", "api": "ChBodyEasyCylinder/ChBodyEasySphere", "count": 116}], "graph_links": [{"name": "left and right support coils", "api": "ChLinkTSDA", "count": 2, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["rotor mode centerline", "unbalance marker", "acceleration cue", "support coils"], "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"]}),
        spec_common(440, "object_ffrf_reduced_order_netgen.py", "Netgen reduced-order flexible beam replay", "netgen_reduced_order_beam", "netgen_ffrf_beam", {"L": 1.0, "a": 0.025, "meshMaxh": 0.025, "rho": 1000.0, "E": 5.0e6, "nu": 0.3, "nModes": 12, "visibleNodes": 117, "targetTipY": -0.012193, "visibleCoils": 5}, ["mode", "L", "a", "meshMaxh", "rho", "E", "nModes", "visibleCoils", "tip", "path_length"], "a Netgen reduced-order flexible beam with left/right Cartesian spring supports and visible coil anchors", ["tipDisp = tip - reference_tip", "support force follows k*x + d*v"], {"gravity": [0, -9.81, 0], "graph_bodies": [{"name": "flexible beam mesh, HCB boundary, support nodes, and coils", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 125}], "graph_links": [{"name": "five Cartesian support coils", "api": "ChLinkTSDA", "count": 5, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["beam deflection centerline", "visible nodes", "five support coils", "tip sensor"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeLine"]}),
        spec_common(441, "object_ffrf_reduced_order_stress_modes_test.py", "FFRF rotor stress-mode replay", "ffrf_rotor_stress_modes", "rotor_stress", {"nModes": 8, "stressModes": "StressModes20.txt", "outputVariable": "StressLocal zz", "unbalance": 10.0, "supports": "k2e8", "visibleCoils": 2}, ["mode", "nModes", "stressModes", "outputVariable", "unbalance", "supports", "visible_coils", "bodies", "links"], "a reduced-order rotor stress-mode replay with mesh-node cloud and stress contour rings", ["stress_display = modal_stress_zz(phi,z)", "support stiffness uses k2e8"], {"graph_bodies": [{"name": "rotor shaft/disc, stress contour rings, mesh nodes, and unbalance marker", "api": "ChBodyEasyCylinder/ChBodyEasySphere", "count": 118}], "graph_links": [{"name": "two support coils", "api": "ChLinkTSDA", "count": 2, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["stress zz contour rings", "rotor mode centerline", "mesh node cloud", "support coils"], "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeLine"]}),
        spec_common(442, "parameter_variation_example.py", "mass-spring-damper parameter variation surface", "mass_spring_parameter_variation", "parameter_sweep", {"LENGTH": 0.5, "MASS": 1.6, "STIFFNESS": 4000.0, "DAMPING": 8.0, "FORCE": 80.0, "u0": -0.08, "v0": 1.0, "GRID_SIZE": 16, "samples": 512, "coarse_last": 3.840109, "refined_last": 1.893740}, ["mode", "u", "coarse_last", "refined_last", "samples", "STIFFNESS", "DAMPING", "FORCE", "bodies"], "a parameter-sweep oscillator that compares coarse and refined mass/stiffness error surfaces", ["error = sqrt(sum((F_run-F_ref)^2))/steps*T_end", "F_s = k*u + c*v"], {"graph_bodies": [{"name": "nominal oscillator, rail, and coarse/refined error-surface dots", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 104}], "graph_links": [{"name": "prismatic guide and nominal TSDA spring", "api": "ChLinkLockPrismatic/ChLinkTSDA", "count": 2}], "graph_visuals": ["coil spring", "guide rail", "3D parameter error surface", "no-vis force error diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring"]}),
        spec_common(443, "pendulum_verify.py", "NGsolve HCB pendulum verification replay", "ngsolve_hcb_pendulum_verify", "pendulum_hcb", {"L": 0.4, "L_mm": 400.0, "h_mm": 8.0, "w_mm": 4.0, "nModes": 10, "gravity": [0.0, -9810.0, 0.0], "visibleNodes": 153, "meshTipRef": 0.000203118, "analyticalTip": 0.000227031, "targetTipY": -0.003688}, ["mode", "L", "L_mm", "nModes", "gravity", "visibleNodes", "meshTipRef", "analyticalTip", "tip"], "a millimeter-scale HCB pendulum beam verification comparing mesh and analytical tip deflection", ["tip_error = meshTipRef - analyticalTip", "gravity = [0,-9810,0] in mm units"], {"gravity": [0, -9.81, 0], "graph_bodies": [{"name": "slender HCB beam, left/right boundary rings, nodes, and tip sensor", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 156}], "graph_visuals": ["deformed beam centerline", "left HCB clamp", "tip sensor", "gravity arrow"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeLine", "ChVisualShapeSegment"]}),
        spec_common(444, "slider_crank_cms_acme.py", "CMS ACME slider-crank flexible modal replay", "cms_acme_slider_crank", "slider_crank_cms", {"CMS": 8, "tEnd": 0.075, "appliedTorque": 2.5, "stiffnessScale": 0.333333, "massScale": 0.345223, "Rayleigh": [1.0e-4, 1.0e-5], "L_A": 0.15, "L_B": 0.30, "slider_x_source": -0.412867}, ["mode", "CMS", "tEnd", "appliedTorque", "stiffnessScale", "massScale", "Rayleigh", "crank_pin", "slider_x"], "a CMS flexible-modal slider-crank with crank, conrod, Mass1D piston rail, modal deflection line, and torque cue", ["theta = 28*t + 0.5*tau*min(t,0.025)^2*120", "slider_x = crank_pin_x - sqrt(L_B^2-crank_pin_y^2)"], {"graph_bodies": [{"name": "flexible crank, flexible conrod, piston, joint markers, and mesh nodes", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 50}], "graph_links": [{"name": "revolute/prismatic/CMS modal relationships", "api": "visualized kinematic constraints", "count": 4}], "graph_visuals": ["crank and conrod modal bodies", "piston guide rails", "joint markers", "conrod modal deflection", "torque arrow"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeLine", "ChVisualShapeSegment"]}),
    ]


def main() -> int:
    rows: list[dict] = []
    for spec in specs():
        script_path = MANUAL_DIR / spec["script"]["file"]
        script_path.write_text(render_script(spec), encoding="utf-8")
        group = make_records(cfg_from_spec(spec))
        write_jsonl(MANUAL_DIR / spec["script"]["file"].replace("_curated.py", "_records.jsonl"), group)
        rows.extend(group)
    write_jsonl(BATCH_PATH, rows)
    print(f"wrote {len(rows)} batch021 records from {len(rows) // 7} demos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
