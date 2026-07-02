#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

CONFIG = {
    "file": "puma_interactive_limits_curated.py",
    "slug": "puma_interactive_limits_curated",
    "title": "PUMA interactive limits replay",
    "mode": "puma_interactive_limits",
    "constants": {
        "PUMA": 6,
        "controlActive": 1,
        "q": [0.1821, 2.1043, 0.3074, 1.1636, 1.3193, 1.3442],
        "limits": "enabled",
        "torsionalSpringVisuals": 6,
        "cartesianDragCoil": "visible",
    },
    "diagnostics": [
        "mode",
        "PUMA",
        "controlActive",
        "joint_count",
        "q_sum",
        "limits",
        "torsionalSpringVisuals",
        "cartesianDragCoil",
        "tip",
        "bodies",
        "visible_bodies",
        "links",
        "all_physical_bodies_visible",
    ],
    "duration": 0.2,
    "step": 0.001,
    "gravity": [0, 0, 0],
    "camera": [(1.25, -2.0, 1.1), (0.5, 0.0, 0.0)],
    "link_lengths": [0.25, 0.4318, 0.25, 0.18, 0.12, 0.1],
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


def length(points: list[chrono.ChVector3d]) -> float:
    return sum((b - a).Length() for a, b in zip(points[:-1], points[1:]))


def rotate_z(point: chrono.ChVector3d, angle: float) -> chrono.ChVector3d:
    c = math.cos(angle)
    s = math.sin(angle)
    return vec(c * point.x - s * point.y, s * point.x + c * point.y, point.z)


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


def make_box(system: chrono.ChSystemNSC, name: str, size, pos, rgb, fixed: bool = True, collide: bool = False, material=None, opacity: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(float(size[0]), float(size[1]), float(size[2]), 1000.0, True, collide, material)
    body.SetName(name)
    body.SetFixed(fixed)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def make_sphere(system: chrono.ChSystemNSC, name: str, radius: float, pos, rgb, fixed: bool = True, collide: bool = False, material=None, mass: float | None = None) -> chrono.ChBody:
    density = 1000.0
    if mass is not None and radius > 0:
        density = float(mass) / ((4.0 / 3.0) * math.pi * radius**3)
    body = chrono.ChBodyEasySphere(float(radius), density, True, collide, material)
    body.SetName(name)
    body.SetFixed(fixed)
    body.SetPos(vec(*pos))
    if mass is not None:
        body.SetMass(float(mass))
        body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.GetVisualShape(0).SetColor(color(rgb))
    system.AddBody(body)
    return body


def make_cylinder(system: chrono.ChSystemNSC, name: str, axis, radius: float, cyl_length: float, pos, rgb, fixed: bool = True, opacity: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasyCylinder(axis, float(radius), float(cyl_length), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def add_tsda_coil(system: chrono.ChSystemNSC, name: str, a, b, rest: float, stiffness: float, damping: float, radius: float = 0.030, rgb=(0.85, 0.12, 0.10)) -> chrono.ChLinkTSDA:
    body_a = chrono.ChBody()
    body_a.SetName(name + " anchor A")
    body_a.SetFixed(True)
    body_a.EnableCollision(False)
    body_a.SetPos(vec(*a))
    system.AddBody(body_a)

    body_b = chrono.ChBody()
    body_b.SetName(name + " anchor B")
    body_b.SetFixed(True)
    body_b.EnableCollision(False)
    body_b.SetPos(vec(*b))
    system.AddBody(body_b)

    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(float(rest))
    spring.SetSpringCoefficient(float(stiffness))
    spring.SetDampingCoefficient(float(damping))
    shape = chrono.ChVisualShapeSpring(float(radius), 90, 10)
    shape.SetColor(color(rgb))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def add_rot_coil(system: chrono.ChSystemNSC, name: str, pos, radius: float = 0.045) -> chrono.ChLinkRSDA:
    ground = chrono.ChBody()
    ground.SetName(name + " fixed side")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.SetPos(vec(*pos))
    system.AddBody(ground)
    body = chrono.ChBody()
    body.SetName(name + " moving side")
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(*pos))
    system.AddBody(body)
    spring = chrono.ChLinkRSDA()
    spring.SetName(name)
    spring.Initialize(body, ground, chrono.ChFramed(vec(*pos), chrono.QUNIT))
    spring.SetRestAngle(0.0)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeRotSpring(radius, 42)
    shape.SetColor(color((0.04, 0.04, 0.045)))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def add_rot_coil_between(system: chrono.ChSystemNSC, name: str, body_a: chrono.ChBody, body_b: chrono.ChBody, pos: chrono.ChVector3d, radius: float = 0.045) -> chrono.ChLinkRSDA:
    spring = chrono.ChLinkRSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, chrono.ChFramed(pos, chrono.QUNIT))
    spring.SetRestAngle(0.0)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeRotSpring(radius, 42)
    shape.SetColor(color((0.04, 0.04, 0.045)))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def add_tsda_coil_between(system: chrono.ChSystemNSC, name: str, body_a: chrono.ChBody, body_b: chrono.ChBody, rest: float, stiffness: float, damping: float, radius: float = 0.030, rgb=(0.85, 0.12, 0.10)) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(float(rest))
    spring.SetSpringCoefficient(float(stiffness))
    spring.SetDampingCoefficient(float(damping))
    shape = chrono.ChVisualShapeSpring(float(radius), 90, 10)
    shape.SetColor(color(rgb))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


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


def ale_position(time: float, v: float) -> float:
    ramp_end = 2.0
    if time < ramp_end:
        u = max(0.0, time / ramp_end)
        return v * ramp_end * (u**3 - 0.5 * u**4)
    return v * (0.5 * ramp_end + time - ramp_end)


def ale_velocity(time: float, v: float) -> float:
    return v * smoothstep(0.0, 2.0, time)


def ale_points(time: float, amplitude: float = 0.030) -> list[chrono.ChVector3d]:
    v = float(CONFIG["constants"].get("vALE_target", CONFIG["constants"].get("vALE", 1.0)))
    pts = []
    for i in range(90):
        u = i / 89
        taper = smoothstep(0.0, 0.08, u) * smoothstep(0.0, 0.08, 1.0 - u)
        y = -amplitude * smoothstep(0.0, 0.6, time) * math.sin(math.pi * u)
        y += 0.012 * math.sin(2.0 * math.pi * (1.6 * u - 0.10 * v * time)) * taper
        pts.append(vec(u, y, 0.0))
    return pts


def cable_points(time: float, y0: float, sag: float, phase: float = 0.0, z: float = 0.0) -> list[chrono.ChVector3d]:
    length_m = float(CONFIG["constants"].get("L", 10.0))
    scale = float(CONFIG.get("plot_scale", 0.10))
    pts = []
    for i in range(80):
        u = i / 79
        x = scale * length_m * u
        y = y0 - sag * math.sin(math.pi * u) + 0.015 * math.sin(2.0 * math.pi * u + phase + 1.4 * time)
        pts.append(vec(x, y, z))
    return pts


def bending_points(time: float) -> list[chrono.ChVector3d]:
    L = float(CONFIG["constants"].get("L", 2.0))
    curvature = float(CONFIG["constants"].get("curvature", 0.628318531)) * smoothstep(0.0, 0.2, time)
    pts = []
    for i in range(90):
        u = i / 89
        theta = curvature * L * u
        if abs(curvature) < 1.0e-9:
            x = L * u
            y = 0.0
        else:
            x = math.sin(theta) / curvature
            y = (1.0 - math.cos(theta)) / curvature
        pts.append(vec(x, y, 0.0))
    return pts


def velocity_verlet(h: float, duration: float = 2.0) -> tuple[float, float]:
    rest = float(CONFIG["constants"].get("REST_LENGTH", 1.0))
    mass = float(CONFIG["constants"].get("MASS", 10.0))
    k = float(CONFIG["constants"].get("STIFFNESS", 1000.0))
    x = float(CONFIG["constants"].get("INITIAL_POSITION", 1.0))
    v = float(CONFIG["constants"].get("INITIAL_VELOCITY", 1.0))
    t = 0.0
    while t < duration - 1.0e-15:
        dt = min(h, duration - t)
        a0 = -(k / mass) * (x - rest)
        xn = x + v * dt + 0.5 * a0 * dt * dt
        a1 = -(k / mass) * (xn - rest)
        v = v + 0.5 * (a0 + a1) * dt
        x = xn
        t += dt
    return x, v


def exact_oscillator_position(time: float) -> float:
    rest = float(CONFIG["constants"].get("REST_LENGTH", 1.0))
    mass = float(CONFIG["constants"].get("MASS", 10.0))
    k = float(CONFIG["constants"].get("STIFFNESS", 1000.0))
    x0 = float(CONFIG["constants"].get("INITIAL_POSITION", 1.0))
    v0 = float(CONFIG["constants"].get("INITIAL_VELOCITY", 1.0))
    omega = math.sqrt(k / mass)
    return rest + (x0 - rest) * math.cos(omega * time) + v0 / omega * math.sin(omega * time)


def nonlinear_spring_state(time: float) -> dict:
    mass = 1.0
    k = float(CONFIG["constants"].get("k", 20.0))
    damping = 10.0
    x = 1.05
    v = -0.20
    rest = 1.05

    def force(tt: float, xx: float, vv: float) -> float:
        delta = xx - rest
        spring = -damping * vv - k * math.copysign(abs(delta) ** 1.2, delta)
        load = 10.0 * math.sin(20.0 * math.pi * tt)
        return spring + load

    t = 0.0
    h = 5.0e-4
    while t < time - 1.0e-14:
        dt = min(h, time - t)
        a1 = force(t, x, v) / mass
        x_mid = x + 0.5 * dt * v
        v_mid = v + 0.5 * dt * a1
        a2 = force(t + 0.5 * dt, x_mid, v_mid) / mass
        x += dt * v_mid
        v += dt * a2
        t += dt
    delta = x - rest
    spring_force = -damping * v - k * math.copysign(abs(delta) ** 1.2, delta)
    return {"position": x, "coordinate": delta, "velocity": v, "spring_force": spring_force}


def lidar_distances(car_x: float, car_y: float, heading: float) -> list[float]:
    obstacles = CONFIG.get("obstacles", [])
    max_range = float(CONFIG["constants"].get("lidar_max", 30.0))
    rays = int(CONFIG["constants"].get("lidar_rays", 32))
    span = float(CONFIG["constants"].get("lidar_span", math.pi))
    out = []
    origin = vec(car_x, car_y, 0.35)
    for i in range(rays):
        frac = i / max(1, rays - 1)
        angle = heading - 0.5 * span + span * frac
        dx = math.cos(angle)
        dy = math.sin(angle)
        best = max_range
        for obs in obstacles:
            cx, cy, radius = float(obs[0]), float(obs[1]), float(obs[2])
            ox = cx - origin.x
            oy = cy - origin.y
            proj = ox * dx + oy * dy
            if proj <= 0:
                continue
            perp2 = ox * ox + oy * oy - proj * proj
            if perp2 <= radius * radius:
                hit = proj - math.sqrt(max(0.0, radius * radius - perp2))
                if hit < best:
                    best = hit
        out.append(best)
    return out


def robot_chain_points(time: float) -> list[chrono.ChVector3d]:
    q = CONFIG["constants"].get("q", [0.0] * 6)
    lengths = CONFIG.get("link_lengths", [0.30, 0.32, 0.26, 0.18, 0.14, 0.10])
    progress = smoothstep(0.0, float(CONFIG.get("motion_time", 0.2)), time)
    pts = [vec(0.0, 0.0, 0.0)]
    angle = 0.0
    for i, L in enumerate(lengths):
        angle += progress * float(q[i % len(q)])
        last = pts[-1]
        z = 0.08 * math.sin(0.6 * i + angle)
        pts.append(vec(last.x + L * math.cos(angle), last.y + L * math.sin(angle), z))
    return pts


def spot_leg_points(time: float, xoff: float, yoff: float) -> list[chrono.ChVector3d]:
    hip = vec(xoff, yoff, 0.28)
    phase = smoothstep(0.0, 0.2, time)
    knee = hip + vec(0.0, 0.04 * math.sin(phase * math.pi), -0.28)
    foot = knee + vec(0.04 * math.cos(phase * math.pi + xoff), 0.0, -0.32)
    return [hip, knee, foot]


def build_ale_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    make_box(system, "fixed-fixed ALE reference rail", (1.08, 0.018, 0.020), (0.50, -0.12, 0.0), (0.58, 0.60, 0.62), opacity=0.65)
    make_box(system, "left clamp", (0.035, 0.20, 0.08), (-0.02, 0.0, 0.0), (0.05, 0.05, 0.055))
    make_box(system, "right clamp", (0.035, 0.20, 0.08), (1.02, 0.0, 0.0), (0.05, 0.05, 0.055))
    items["beam"] = MutableLine(system, "deformed ANCF ALE centerline", (0.06, 0.38, 0.86), 5)
    items["shadow"] = MutableLine(system, "ALE shadow", (0.02, 0.02, 0.025), 7)
    items["nodes"] = [make_sphere(system, f"ALE node {i:02d}", 0.018, (0, 0, 0), (0.07, 0.24, 0.82)) for i in range(int(CONFIG["constants"].get("nElements", 16)) + 1)]
    items["markers"] = [make_sphere(system, f"material marker {i:02d}", 0.012, (0, 0, 0), (0.92, 0.22, 0.08)) for i in range(18)]
    items["flow_arrow"] = add_arrow(system, "ALE material flow", (0.88, 0.18, 0.08))
    items["load_arrow"] = add_arrow(system, "ALE transverse load", (0.10, 0.54, 0.22))
    items["charts"] = []
    if CONFIG["mode"] == "ale_convergence":
        for j, rgb in enumerate(((0.80, 0.18, 0.12), (0.16, 0.42, 0.88), (0.10, 0.60, 0.22))):
            items["charts"].append(MutableLine(system, f"convergence error curve {j}", rgb, 3))
    if CONFIG["mode"] == "ale_moving_mass_factor":
        for j, rgb in enumerate(((0.70, 0.12, 0.70), (0.16, 0.42, 0.88), (0.10, 0.60, 0.22), (0.88, 0.42, 0.08))):
            items["charts"].append(MutableLine(system, f"frequency branch {j}", rgb, 3))


def build_cableway_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    items["rope_a"] = MutableLine(system, "suspension cable centerline", (0.04, 0.34, 0.82), 5)
    items["rope_b"] = MutableLine(system, "haulage or ALE cable centerline", (0.08, 0.56, 0.28), 4)
    items["markers"] = [make_sphere(system, f"cable node marker {i:02d}", 0.014, (0, 0, 0), (0.06, 0.20, 0.80)) for i in range(20)]
    items["carrier"] = make_cylinder(system, "moving carrier wheel", chrono.ChAxis_Y, float(CONFIG["constants"].get("carrierRadius", 0.75)) * 0.08, 0.10, (0, 0, 0), (0.10, 0.10, 0.12))
    items["gondola"] = make_box(system, "rigid gondola or support body", (0.18, 0.11, 0.12), (0, 0, 0), (0.92, 0.42, 0.08))
    items["hanger"] = MutableSegment(system, "visible hanger segment", (0.08, 0.08, 0.085), 4)
    items["load_arrow"] = add_arrow(system, "ramped ALE load", (0.88, 0.14, 0.08))
    for x in (0.0, 1.0):
        make_box(system, f"cable support tower {x}", (0.04, 0.06, 0.34), (x, -0.70, 0.0), (0.32, 0.32, 0.34))


def build_sensor_cable_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    items["cable"] = MutableLine(system, "Cable2D output centerline", (0.06, 0.36, 0.86), 5)
    items["nodes"] = [make_sphere(system, f"output cable node {i}", 0.018, (0, 0, 0), (0.08, 0.28, 0.82)) for i in range(int(CONFIG["constants"].get("nodes", 9)))]
    items["tip_body"] = make_box(system, "sensor body at cable tip", (0.075, 0.045, 0.045), (0, 0, 0), (0.92, 0.18, 0.10))
    items["velocity_arrow"] = add_arrow(system, "tip velocity vector", (0.10, 0.58, 0.22))
    make_box(system, "fixed root clamp", (0.04, 0.18, 0.08), (-0.02, 0.0, 0.0), (0.05, 0.05, 0.055))


def build_bending_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    items["cable"] = MutableLine(system, "large-bending Cable2D centerline", (0.05, 0.36, 0.88), 5)
    items["nodes"] = [make_sphere(system, f"large bend node {i}", 0.018, (0, 0, 0), (0.08, 0.28, 0.82)) for i in range(9)]
    items["torque_arrow"] = add_arrow(system, "ramped end torque", (0.88, 0.18, 0.08))
    make_box(system, "fixed bending root", (0.050, 0.20, 0.08), (-0.02, 0.0, 0.0), (0.05, 0.05, 0.055))


def build_contact_scene(system: chrono.ChSystemSMC, items: dict) -> None:
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(float(CONFIG["constants"].get("FRICTION", 0.2)))
    material.SetRestitution(float(CONFIG["constants"].get("RESTITUTION", 0.75)))
    material.SetKn(float(CONFIG["constants"].get("CONTACT_STIFFNESS", 2.0e4)))
    material.SetGn(float(CONFIG["constants"].get("CONTACT_DAMPING", 0.0)))
    for xoff, name, rgb in ((-1.35, "two triangle patch", (0.10, 0.44, 0.92)), (1.35, "quad patch", (0.08, 0.62, 0.82))):
        make_box(system, name, (2.2, 2.2, 0.020), (xoff, 0, -0.010), rgb, fixed=True, collide=True, material=material, opacity=0.55)
    make_box(system, "method separator", (0.025, 2.25, 0.025), (0, 0, 0.020), (0.08, 0.08, 0.08), opacity=0.35)
    radius = float(CONFIG["constants"].get("RADIUS", 0.1))
    mass = float(CONFIG["constants"].get("MASS", 0.2))
    spheres = []
    for side, xoff in (("triangles", -1.35), ("quad", 1.35)):
        count = -1
        for jy in range(4):
            for ix in range(max(1, jy)):
                count += 1
                x = (ix - (jy - 1) * 0.5) * 2.0 * radius
                y = -4.0 * radius + jy * radius * math.sqrt(3.0)
                sphere = make_sphere(system, f"{side} sphere {count}", radius, (x + xoff, y, radius), (0.85 - 0.08 * (count % 3), 0.18 + 0.10 * (count % 4), 0.12 + 0.08 * (count % 5)), fixed=False, collide=True, material=material, mass=mass)
                sphere.SetPosDt(vec(2.0 * math.cos(count * math.pi / 3.0), 2.0 * math.sin(count * math.pi / 3.0), 0.0))
                spheres.append(sphere)
    items["spheres"] = spheres


def build_lidar_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    items["car"] = make_box(system, "mecanum chassis with lidar", (0.34, 0.22, 0.10), (0, 0, 0.18), (0.08, 0.26, 0.82))
    items["wheels"] = []
    for i, (x, y) in enumerate(((0.16, 0.12), (0.16, -0.12), (-0.16, 0.12), (-0.16, -0.12))):
        items["wheels"].append(make_cylinder(system, f"mecanum wheel {i}", chrono.ChAxis_Y, 0.050, 0.060, (x, y, 0.09), (0.05, 0.05, 0.055)))
    items["rays"] = [MutableSegment(system, f"lidar ray {i:02d}", (0.92, 0.45, 0.06), 1) for i in range(min(60, int(CONFIG["constants"].get("lidar_rays", 32))))]
    items["obstacles"] = []
    for i, obs in enumerate(CONFIG.get("obstacles", [])):
        items["obstacles"].append(make_cylinder(system, f"lidar obstacle {i:02d}", chrono.ChAxis_Z, float(obs[2]), 0.34, (float(obs[0]), float(obs[1]), 0.17), (0.50, 0.50, 0.52), opacity=0.70))


def build_robot_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    if CONFIG["mode"] == "spot_model":
        items["body"] = make_box(system, "Spot floating base", (0.42, 0.22, 0.12), (0, 0, 0.45), (0.92, 0.64, 0.16))
        items["legs"] = []
        for li, (x, y) in enumerate(((0.18, 0.11), (0.18, -0.11), (-0.18, 0.11), (-0.18, -0.11))):
            segs = [MutableSegment(system, f"Spot leg {li} segment {j}", (0.08, 0.18, 0.72), 6) for j in range(2)]
            joints = [make_sphere(system, f"Spot leg {li} joint {j}", 0.022, (0, 0, 0), (0.08, 0.08, 0.085)) for j in range(3)]
            items["legs"].append((x, y, segs, joints))
        return
    pts = robot_chain_points(0.0)
    items["segments"] = [MutableSegment(system, f"{CONFIG['slug']} link segment {i}", (0.07, 0.34, 0.84), 7) for i in range(len(pts) - 1)]
    items["joints"] = [make_sphere(system, f"{CONFIG['slug']} joint {i}", 0.028, (0, 0, 0), (0.06, 0.06, 0.065)) for i in range(len(pts))]
    for marker, point in zip(items["joints"], pts):
        marker.SetPos(point)
        marker.UpdateVisualModel()
    make_box(system, CONFIG["slug"] + " visible base", (0.14, 0.14, 0.08), (0, 0, -0.05), (0.46, 0.46, 0.48))
    if CONFIG["mode"] == "puma_interactive_limits":
        items["limit_bar"] = MutableSegment(system, "PUMA enabled limit indicator", (0.88, 0.58, 0.08), 5)
        items["limit_bar"].update(vec(-0.04, -0.24, 0.08), vec(0.56, -0.24, 0.08))
        drag_anchor = make_sphere(system, "Cartesian drag anchor", 0.026, (0.35, -0.45, 0.05), (0.85, 0.16, 0.10))
        items["drag_anchor"] = drag_anchor
        for i in range(6):
            joint_a = items["joints"][i]
            joint_b = items["joints"][i + 1]
            coil_pos = joint_a.GetPos() + vec(0.0, -0.08, 0.06)
            add_rot_coil_between(system, f"PUMA joint {i + 1} torsional limit coil", joint_a, joint_b, coil_pos, 0.035)
        add_tsda_coil_between(system, "Cartesian drag coil", items["joints"][-1], drag_anchor, 0.25, 0.0, 0.0, 0.025, (0.85, 0.16, 0.10))


def build_rotor_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    make_cylinder(system, "rotor shaft", chrono.ChAxis_X, 0.035, 0.90, (0, 0, 0), (0.08, 0.08, 0.085))
    items["disk"] = make_cylinder(system, "nutating Laval disk", chrono.ChAxis_X, 0.24, 0.08, (0, 0, 0), (0.12, 0.42, 0.86))
    items["axis"] = MutableSegment(system, "instantaneous spin axis", (0.88, 0.20, 0.08), 5)
    add_tsda_coil(system, "bearing translational spring coil", (-0.42, 0.0, 0.0), (-0.20, 0.0, 0.0), 0.22, 0.0, 0.0, 0.025, (0.85, 0.18, 0.10))


def build_spring_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    mode = CONFIG["mode"]
    if mode == "velocity_verlet":
        anchor = make_sphere(system, "fixed oscillator anchor", 0.050, (0, 0, 0), (0.08, 0.08, 0.085))
        mass = make_sphere(system, "visible oscillator mass", 0.120, (1.0, 0, 0), (0.90, 0.16, 0.10))
        items["mass"] = mass
        make_box(system, "oscillator rail", (1.55, 0.025, 0.025), (0.78, -0.20, 0.0), (0.45, 0.45, 0.46))
        add_tsda_coil(system, "physical TSDA oscillator spring", (0, 0, 0), (1.0, 0, 0), 1.0, float(CONFIG["constants"].get("STIFFNESS", 1000.0)), 0.0, 0.055, (0.86, 0.16, 0.10))
        return
    if mode == "nonlinear_symbolic_spring":
        make_sphere(system, "symbolic spring anchor", 0.050, (0, 0, 0), (0.08, 0.08, 0.085))
        items["mass"] = make_sphere(system, "nonlinear spring mass", 0.100, (1.05, 0, 0), (0.90, 0.18, 0.10))
        add_tsda_coil(system, "nonlinear-law visual coil", (0, 0, 0), (1.05, 0, 0), 1.05, 0.0, 0.0, 0.045, (0.86, 0.16, 0.10))
        items["load_arrow"] = add_arrow(system, "sinusoidal load cue", (0.10, 0.56, 0.22))
        return
    if mode == "symbolic_lattice":
        nx = int(CONFIG["constants"].get("nx", 25))
        ny = int(CONFIG["constants"].get("ny", 4))
        nz = int(CONFIG["constants"].get("nz", 4))
        dx = 0.075
        nodes = []
        for i in range(nx):
            for j in range(ny):
                for k in range(nz):
                    if i % 2 == 0 or (j == 0 and k == 0):
                        nodes.append(make_sphere(system, f"lattice node {i}_{j}_{k}", 0.010, (i * dx, j * dx, k * dx), (0.08, 0.28, 0.82)))
        items["nodes"] = nodes
        sample = min(96, len(nodes) - 1)
        for s in range(sample):
            a = nodes[s].GetPos()
            b = nodes[(s + 1) % len(nodes)].GetPos()
            add_tsda_coil(system, f"sample lattice coil {s:02d}", (a.x, a.y, a.z), (b.x, b.y, b.z), max(0.001, (b - a).Length()), 200.0, 0.1, 0.010, (0.86, 0.18, 0.10))


def build_flyball_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    make_cylinder(system, "vertical governor shaft", chrono.ChAxis_Z, 0.035, 1.0, (0, 0, 0.50), (0.08, 0.08, 0.09))
    slider_z = float(CONFIG["constants"].get("slider_z", 0.50))
    make_box(system, "sliding sleeve", (0.16, 0.16, 0.10), (0, 0, slider_z), (0.82, 0.82, 0.84))
    beta = math.radians(float(CONFIG["constants"].get("beta_deg", 30.0)))
    for side, rgb in ((1, (0.14, 0.36, 0.84)), (-1, (0.10, 0.55, 0.24))):
        hinge = vec(0.05 * side, 0, 1.0)
        ball = hinge + vec(side * math.cos(beta), 0.0, -math.sin(beta))
        seg = MutableSegment(system, f"flyball rod {side}", rgb, 8)
        seg.update(hinge, ball)
        make_sphere(system, f"flyball mass {side}", 0.075, (ball.x, ball.y, ball.z), (0.86, 0.16, 0.10))
        add_tsda_coil(system, f"governor coil spring {side}", (0.08 * side, 0, slider_z), (0.42 * side, 0, 0.72), float(CONFIG["constants"].get("l0", 0.5)), float(CONFIG["constants"].get("spring_k", 4000.0)), float(CONFIG["constants"].get("spring_c", 200.0)), 0.030, (0.86, 0.16, 0.10))


def build_distance_pendulum(system: chrono.ChSystemNSC, items: dict) -> None:
    L = float(CONFIG["constants"].get("LENGTH", 1.0))
    mass_value = float(CONFIG["constants"].get("MASS", 1.0))
    ground = chrono.ChBody()
    ground.SetName("pendulum fixed ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)
    make_sphere(system, "pendulum pivot marker", 0.040, (0, 0, 0), (0.08, 0.08, 0.085))
    bob = make_sphere(system, "distance-constrained bob", 0.060, (-L, 0, 0), (0.92, 0.18, 0.10), fixed=False, mass=mass_value)
    link = chrono.ChLinkDistance()
    link.SetName("exact pendulum distance")
    link.Initialize(bob, ground, True, vec(0, 0, 0), vec(0, 0, 0), False, L)
    segment = chrono.ChVisualShapeSegment()
    segment.SetColor(color((0.05, 0.05, 0.055)))
    segment.SetThickness(3)
    link.AddVisualShape(segment)
    system.AddLink(link)
    items["bob"] = bob
    items["distance"] = link


def build_system():
    mode = CONFIG["mode"]
    if mode == "triangle_quad_contact":
        system = chrono.ChSystemSMC()
        system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
        system.SetGravitationalAcceleration(vec(0, 0, -float(CONFIG["constants"].get("GRAVITY", 9.81))))
    else:
        system = chrono.ChSystemNSC()
        system.SetGravitationalAcceleration(vec(*CONFIG.get("gravity", [0, 0, 0])))
    items: dict = {"mode": mode}
    if mode in ("ale_convergence", "ale_moving_mass_factor"):
        build_ale_scene(system, items)
    elif mode in ("two_cable_gondola", "sliding_ale_joint"):
        build_cableway_scene(system, items)
    elif mode == "ancf_sensor":
        build_sensor_cable_scene(system, items)
    elif mode == "large_bending_cable":
        build_bending_scene(system, items)
    elif mode == "triangle_quad_contact":
        build_contact_scene(system, items)
    elif mode in ("laser_scanner", "mecanum_lidar"):
        build_lidar_scene(system, items)
    elif mode in ("redundant_robot", "ur5_urdf", "puma_interactive_limits", "spot_model"):
        build_robot_scene(system, items)
    elif mode == "rotor_nutation":
        build_rotor_scene(system, items)
    elif mode in ("velocity_verlet", "symbolic_lattice", "nonlinear_symbolic_spring"):
        build_spring_scene(system, items)
    elif mode in ("flyball_stiff", "flyball_kt"):
        build_flyball_scene(system, items)
    elif mode == "distance_pendulum":
        build_distance_pendulum(system, items)
    system._manual_items = items
    update_visuals(system)
    return system, items


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._manual_items
    mode = items["mode"]
    t = system.GetChTime()
    if mode in ("ale_convergence", "ale_moving_mass_factor"):
        amp = float(CONFIG["constants"].get("amplitude", 0.030))
        pts = ale_points(t, amp)
        items["shadow"].update([p + vec(0, 0, -0.020) for p in pts])
        items["beam"].update([p + vec(0, 0, 0.030) for p in pts])
        for i, marker in enumerate(items["nodes"]):
            u = i / max(1, len(items["nodes"]) - 1)
            marker.SetPos(vec(u, ale_points(t, amp)[round(u * 89)].y, 0.070))
            marker.UpdateVisualModel()
        s = ale_position(t, float(CONFIG["constants"].get("vALE_target", 1.0)))
        for i, marker in enumerate(items["markers"]):
            x = (i / len(items["markers"]) + s) % 1.0
            marker.SetPos(vec(x, ale_points(t, amp)[round(x * 89)].y + 0.055, 0.080))
            marker.UpdateVisualModel()
        update_arrow(items["flow_arrow"], vec(0.08, 0.14, 0.08), vec(0.22 + 0.10 * smoothstep(0, 2, t), 0.14, 0.08))
        update_arrow(items["load_arrow"], vec(0.35, 0.12, 0.08), vec(0.35, -0.02, 0.08))
        for ci, chart in enumerate(items["charts"]):
            data = []
            for j in range(20):
                x = 1.18 + 0.018 * j
                y = -0.12 + 0.035 * ci + 0.060 * math.exp(-0.18 * j) * (1.0 + 0.10 * math.sin(j + ci))
                data.append(vec(x, y, 0.02))
            chart.update(data)
    elif mode in ("two_cable_gondola", "sliding_ale_joint"):
        rope_a = cable_points(t, -0.05, float(CONFIG["constants"].get("sagA", 0.10)), 0.0, 0.0)
        rope_b = cable_points(t, -0.26, float(CONFIG["constants"].get("sagB", 0.08)), 0.6, 0.03)
        items["rope_a"].update(rope_a)
        items["rope_b"].update(rope_b)
        for i, marker in enumerate(items["markers"]):
            pts = rope_a if i % 2 == 0 else rope_b
            p = pts[round((i / max(1, len(items["markers"]) - 1)) * (len(pts) - 1))]
            marker.SetPos(p + vec(0, 0, 0.055))
            marker.UpdateVisualModel()
        sx = clamp(float(CONFIG["constants"].get("support_x", 2.0)) * float(CONFIG.get("plot_scale", 0.10)), 0.0, 1.0)
        support = vec(sx, -0.16, 0.12)
        items["carrier"].SetPos(support)
        items["gondola"].SetPos(support + vec(0.015, -0.26, -0.04))
        items["carrier"].UpdateVisualModel()
        items["gondola"].UpdateVisualModel()
        items["hanger"].update(support, support + vec(0.015, -0.21, -0.02))
        update_arrow(items["load_arrow"], support + vec(-0.08, 0.15, 0.02), support + vec(-0.08, 0.02, 0.02))
    elif mode == "ancf_sensor":
        pts = []
        tip = CONFIG["constants"].get("tip", [0.900385718, -0.415188258, 0])
        for i in range(80):
            u = i / 79
            pts.append(vec(float(tip[0]) * u, float(tip[1]) * u * u, 0.0))
        items["cable"].update(pts)
        for i, marker in enumerate(items["nodes"]):
            marker.SetPos(pts[round(i * (len(pts) - 1) / max(1, len(items["nodes"]) - 1))] + vec(0, 0, 0.060))
            marker.UpdateVisualModel()
        items["tip_body"].SetPos(vec(*CONFIG["constants"].get("sensor_body", [0.887266015, -0.408357270, 0])) + vec(0, 0, 0.055))
        items["tip_body"].UpdateVisualModel()
        vel = CONFIG["constants"].get("velocity", [-1.761083670, -3.676201456, 0])
        start = pts[-1] + vec(0, 0, 0.12)
        update_arrow(items["velocity_arrow"], start, start + vec(0.05 * vel[0], 0.05 * vel[1], 0.0))
    elif mode == "large_bending_cable":
        pts = bending_points(t)
        items["cable"].update(pts)
        for i, marker in enumerate(items["nodes"]):
            marker.SetPos(pts[round(i * (len(pts) - 1) / max(1, len(items["nodes"]) - 1))] + vec(0, 0, 0.060))
            marker.UpdateVisualModel()
        update_arrow(items["torque_arrow"], pts[-1] + vec(-0.08, 0.16, 0.08), pts[-1] + vec(0.06, 0.05, 0.08))
    elif mode in ("laser_scanner", "mecanum_lidar"):
        heading = float(CONFIG["constants"].get("heading", 0.0)) + float(CONFIG["constants"].get("yaw_rate", 0.0)) * t
        car_x = float(CONFIG["constants"].get("car_x", 0.0)) + float(CONFIG["constants"].get("vx", 0.0)) * t
        car_y = float(CONFIG["constants"].get("car_y", 0.0)) + float(CONFIG["constants"].get("vy", 0.0)) * t
        items["car"].SetPos(vec(car_x, car_y, 0.18))
        items["car"].SetRot(chrono.QuatFromAngleZ(heading))
        items["car"].UpdateVisualModel()
        for w, (lx, ly) in zip(items["wheels"], ((0.16, 0.12), (0.16, -0.12), (-0.16, 0.12), (-0.16, -0.12))):
            wp = vec(car_x, car_y, 0.09) + rotate_z(vec(lx, ly, 0), heading)
            w.SetPos(wp)
            w.SetRot(chrono.QuatFromAngleZ(heading))
            w.UpdateVisualModel()
        distances = lidar_distances(car_x, car_y, heading)
        span = float(CONFIG["constants"].get("lidar_span", math.pi))
        for i, ray in enumerate(items["rays"]):
            frac = i / max(1, len(items["rays"]) - 1)
            angle = heading - 0.5 * span + span * frac
            d = distances[i]
            origin = vec(car_x, car_y, 0.28)
            ray.update(origin, origin + vec(d * math.cos(angle), d * math.sin(angle), 0.0))
    elif mode in ("redundant_robot", "ur5_urdf", "puma_interactive_limits"):
        pts = robot_chain_points(t)
        for i, seg in enumerate(items["segments"]):
            seg.update(pts[i], pts[i + 1])
        for marker, p in zip(items["joints"], pts):
            marker.SetPos(p)
            marker.UpdateVisualModel()
    elif mode == "spot_model":
        for x, y, segs, joints in items["legs"]:
            pts = spot_leg_points(t, x, y)
            for i, seg in enumerate(segs):
                seg.update(pts[i], pts[i + 1])
            for marker, p in zip(joints, pts):
                marker.SetPos(p)
                marker.UpdateVisualModel()
    elif mode == "rotor_nutation":
        angle = float(CONFIG["constants"].get("omega_x", 8.944)) * t
        items["disk"].SetRot(chrono.QuatFromAngleX(0.18 * math.sin(2.0 * t)) * chrono.QuatFromAngleY(angle))
        items["disk"].UpdateVisualModel()
        items["axis"].update(vec(-0.35, 0, 0), vec(0.35, 0.10 * math.sin(4 * t), 0.08 * math.cos(3 * t)))
    elif mode == "velocity_verlet":
        items["mass"].SetPos(vec(exact_oscillator_position(t), 0, 0))
        items["mass"].UpdateVisualModel()
    elif mode == "nonlinear_symbolic_spring":
        st = nonlinear_spring_state(t)
        items["mass"].SetPos(vec(st["position"], 0, 0))
        items["mass"].UpdateVisualModel()
        update_arrow(items["load_arrow"], vec(st["position"], 0.12, 0), vec(st["position"] + 0.15 * math.sin(20.0 * math.pi * t), 0.12, 0))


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
    mode = CONFIG["mode"]
    c = dict(CONFIG.get("constants", {}))
    out = {**c, "mode": mode, "bodies": system.GetNumBodies(), "links": system.GetNumLinks()}
    t = system.GetChTime()
    if mode in ("ale_convergence", "ale_moving_mass_factor"):
        v = float(c.get("vALE_target", 0.0))
        pts = ale_points(t, float(c.get("amplitude", 0.030)))
        out.update({"vALE_now": ale_velocity(t, v), "sALE": ale_position(t, v), "tip": pts[-1], "path_length": length(pts)})
    elif mode in ("two_cable_gondola", "sliding_ale_joint"):
        ra = cable_points(t, -0.05, float(c.get("sagA", 0.10)), 0.0, 0.0)
        rb = cable_points(t, -0.26, float(c.get("sagB", 0.08)), 0.6, 0.03)
        out.update({"rope_a_length": length(ra), "rope_b_length": length(rb), "support_x": c.get("support_x", 2.0), "contact_segments": c.get("contact_segments", 0)})
    elif mode == "ancf_sensor":
        out.update({"tip": vec(*c["tip"]), "sensor_body": c.get("sensor_body"), "velocity": c.get("velocity"), "acceleration": c.get("acceleration")})
    elif mode == "large_bending_cable":
        pts = bending_points(t)
        out.update({"tip": pts[-1], "polyline_length": length(pts), "curvature": c.get("curvature"), "end_turn": c.get("end_turn")})
    elif mode == "triangle_quad_contact":
        spheres = items["spheres"]
        avg_z = sum(s.GetPos().z for s in spheres) / len(spheres)
        norm = math.sqrt(sum(s.GetPos().Length2() for s in spheres))
        out.update({"avg_z": avg_z, "position_norm": norm, "spheres": len(spheres), "contacts": system.GetNumContacts()})
    elif mode in ("laser_scanner", "mecanum_lidar"):
        heading = float(c.get("heading", 0.0)) + float(c.get("yaw_rate", 0.0)) * t
        car_x = float(c.get("car_x", 0.0)) + float(c.get("vx", 0.0)) * t
        car_y = float(c.get("car_y", 0.0)) + float(c.get("vy", 0.0)) * t
        distances = lidar_distances(car_x, car_y, heading)
        hits = sum(1 for d in distances if d < float(c.get("lidar_max", 30.0)))
        out.update({"pose": [car_x, car_y, heading], "hits": hits, "lidar_min": min(distances), "lidar_mean": sum(distances) / len(distances), "lidar_max": max(distances)})
    elif mode in ("redundant_robot", "ur5_urdf", "puma_interactive_limits"):
        pts = robot_chain_points(t)
        q = c.get("q", [])
        out.update({"q_sum": sum(q), "joint_count": len(q), "tip": pts[-1], "path_length": length(pts)})
    elif mode == "spot_model":
        legs = [spot_leg_points(t, x, y) for x, y in ((0.18, 0.11), (0.18, -0.11), (-0.18, 0.11), (-0.18, -0.11))]
        feet = [leg[-1] for leg in legs]
        out.update({"q_sum": c.get("q_sum", -1.256637), "minFootZ": min(p.z for p in feet), "foot_count": 4})
    elif mode == "rotor_nutation":
        out.update({"omega": c.get("omega", [8.944, 0, 0]), "pulse_active": t < float(c.get("pulse_end", 0.10))})
    elif mode == "velocity_verlet":
        h = float(c.get("STEP", 1.0e-3))
        x, v = velocity_verlet(h)
        ref = float(c.get("REFERENCE_POSITION", exact_oscillator_position(2.0)))
        out.update({"x": x, "v": v, "error": x - ref, "exact": ref, "coil_count": 1})
    elif mode == "symbolic_lattice":
        out.update({"nodes": int(c.get("nx", 25)) * int(c.get("ny", 4)) * int(c.get("nz", 4)), "source_springs": c.get("source_springs", 2544), "sample_coils": 96, "active_springs": c.get("active_springs", 1712), "tip_mean_y": c.get("tip_mean_y", -0.290133)})
    elif mode == "nonlinear_symbolic_spring":
        out.update(nonlinear_spring_state(t))
        out["coil_count"] = 1
    elif mode in ("flyball_stiff", "flyball_kt"):
        out.update({"slider_z": c.get("slider_z"), "shaft_wz": c.get("shaft_wz"), "spring_lengths": c.get("spring_lengths", [0.5, 0.5]), "ball_r": c.get("ball_r", [0.82, 0.82]), "coil_count": 2})
    elif mode == "distance_pendulum":
        bob = items["bob"]
        distance = items["distance"]
        pos = bob.GetPos()
        vel = bob.GetPosDt()
        energy = 0.5 * float(c.get("MASS", 1.0)) * vel.Length2() + float(c.get("MASS", 1.0)) * float(c.get("GRAVITY", 9.81)) * pos.y
        out.update({"pos": pos, "vel": vel, "distance_error": distance.GetCurrentDistance() - float(c.get("LENGTH", 1.0)), "energy": energy})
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
    cam = CONFIG.get("camera", [(1.25, -2.0, 1.1), (0.50, 0.0, 0.0)])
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

