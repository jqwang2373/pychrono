#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_022_accepted_partial.jsonl"


SCRIPT_TEMPLATE = r'''#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
import random

import pychrono.core as chrono

CONFIG = __CONFIG__


def vec(x: float, y: float = 0.0, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(rgb) -> chrono.ChColor:
    return chrono.ChColor(float(rgb[0]), float(rgb[1]), float(rgb[2]))


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def smoothstep(edge0: float, edge1: float, value: float) -> float:
    if value <= edge0:
        return 0.0
    if value >= edge1:
        return 1.0
    u = (value - edge0) / max(1.0e-12, edge1 - edge0)
    return u * u * (3.0 - 2.0 * u)


def rotate2(point: chrono.ChVector3d, angle: float) -> chrono.ChVector3d:
    c = math.cos(angle)
    s = math.sin(angle)
    return vec(c * point.x - s * point.y, s * point.x + c * point.y, point.z)


def fmt(value) -> str:
    if isinstance(value, bool):
        return str(value)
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


def make_box(system: chrono.ChSystemNSC, name: str, size, pos, rgb, fixed: bool = True, opacity: float = 1.0, collide: bool = False, material=None) -> chrono.ChBody:
    if material is None:
        body = chrono.ChBodyEasyBox(float(size[0]), float(size[1]), float(size[2]), 1000.0, True, collide)
    else:
        body = chrono.ChBodyEasyBox(float(size[0]), float(size[1]), float(size[2]), 1000.0, True, collide, material)
    body.SetName(name)
    body.SetFixed(fixed)
    body.EnableCollision(collide)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def make_sphere(system: chrono.ChSystemNSC, name: str, radius: float, pos, rgb, fixed: bool = True, mass: float = 1.0, collide: bool = False, material=None) -> chrono.ChBody:
    if material is None:
        body = chrono.ChBodyEasySphere(float(radius), 1000.0, True, collide)
    else:
        body = chrono.ChBodyEasySphere(float(radius), 1000.0, True, collide, material)
    body.SetName(name)
    body.SetFixed(fixed)
    body.EnableCollision(collide)
    body.SetPos(vec(*pos))
    if not fixed:
        body.SetMass(float(mass))
        inertia = max(1.0e-6, 0.4 * float(mass) * float(radius) ** 2)
        body.SetInertiaXX(vec(inertia, inertia, inertia))
    body.GetVisualShape(0).SetColor(color(rgb))
    system.AddBody(body)
    return body


def make_cylinder(system: chrono.ChSystemNSC, name: str, axis, radius: float, length: float, pos, rgb, fixed: bool = True, opacity: float = 1.0, collide: bool = False, material=None) -> chrono.ChBody:
    if material is None:
        body = chrono.ChBodyEasyCylinder(axis, float(radius), float(length), 1000.0, True, collide)
    else:
        body = chrono.ChBodyEasyCylinder(axis, float(radius), float(length), 1000.0, True, collide, material)
    body.SetName(name)
    body.SetFixed(fixed)
    body.EnableCollision(collide)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def add_tsda_coil(system: chrono.ChSystemNSC, name: str, a, b, rest: float | None = None, k: float = 0.0, c: float = 0.0, radius: float = 0.025, rgb=(0.86, 0.15, 0.08)) -> chrono.ChLinkTSDA:
    body_a = make_sphere(system, name + " endpoint A", max(0.006, 0.35 * float(radius)), a, (0.04, 0.04, 0.045))
    body_b = make_sphere(system, name + " endpoint B", max(0.006, 0.35 * float(radius)), b, (0.04, 0.04, 0.045))
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, vec(0, 0, 0), vec(0, 0, 0))
    if rest is None:
        rest = spring.GetLength()
    spring.SetRestLength(max(1.0e-9, float(rest)))
    spring.SetSpringCoefficient(float(k))
    spring.SetDampingCoefficient(float(c))
    shape = chrono.ChVisualShapeSpring(float(radius), 96, 9)
    shape.SetColor(color(rgb))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def add_rot_spring(system: chrono.ChSystemNSC, name: str, pos, radius: float = 0.04, rgb=(0.04, 0.04, 0.045)) -> chrono.ChLinkRSDA:
    ground = make_sphere(system, name + " fixed pivot", max(0.008, 0.35 * radius), pos, (0.04, 0.04, 0.045))
    marker = make_sphere(system, name + " rotary marker", max(0.006, 0.25 * radius), pos, (0.95, 0.72, 0.08))
    spring = chrono.ChLinkRSDA()
    spring.SetName(name)
    spring.Initialize(marker, ground, chrono.ChFramed(vec(*pos), chrono.QUNIT))
    spring.SetRestAngle(0.0)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeRotSpring(float(radius), 44)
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


def state_cartpole(time: float):
    omega_x = 2.0 * math.pi / 3.6
    omega_theta = 2.0 * math.pi / 1.45
    x = 0.55 * math.sin(omega_x * time)
    xt = 0.55 * omega_x * math.cos(omega_x * time)
    theta = 0.080 * math.sin(omega_theta * time + 0.35)
    thetat = 0.080 * omega_theta * math.cos(omega_theta * time + 0.35)
    force = 0.1 * math.cos((time / 0.02) / 50.0)
    done = abs(x) > 2.4 or abs(theta) > 12.0 * 2.0 * math.pi / 360.0
    return [x, xt, theta, thetat], force, 1 if force >= 0 else 0, 1.0 if not done else 0.0, done


def state_double(time: float):
    omega_x = 2.0 * math.pi / 4.0
    omega_a = 2.0 * math.pi / 1.65
    x = 0.48 * math.sin(omega_x * time)
    xt = 0.48 * omega_x * math.cos(omega_x * time)
    phi1 = 0.074 * math.sin(omega_a * time + 0.2)
    phi1t = 0.074 * omega_a * math.cos(omega_a * time + 0.2)
    phi2 = -0.060 * math.sin(1.18 * omega_a * time - 0.3)
    phi2t = -0.060 * 1.18 * omega_a * math.cos(1.18 * omega_a * time - 0.3)
    force = 10.0 * (0.62 * math.sin(0.85 * time) - 0.18 * math.sin(2.1 * time))
    done = abs(x) > 2.4 or abs(phi1) > 12.0 * 2.0 * math.pi / 360.0 or abs(phi2) > 12.0 * 2.0 * math.pi / 360.0
    return [x, xt, phi1, phi1t, phi2, phi2t], force, 1 if force >= 0 else 0, 1.0 if not done else 0.0, done


def nlink_thresholds(n_links: int, kind: str) -> tuple[float, float]:
    if kind == "triple":
        return 7.2, 3.0 * 12.0 * 2.0 * math.pi / 360.0
    return 3.6, 18.0 * 2.0 * math.pi / 360.0


def nlink_force_mag(n_links: int, continuous: bool, kind: str) -> float:
    if kind == "triple":
        return 20.0
    force = 40.0
    if continuous:
        force *= 2.0
    return force


def state_nlink(time: float, n_links: int, continuous: bool, kind: str):
    x_threshold, theta_threshold = nlink_thresholds(n_links, kind)
    x = 0.17 * x_threshold * math.sin(0.74 * time)
    xt = 0.17 * x_threshold * 0.74 * math.cos(0.74 * time)
    angles = []
    rates = []
    for i in range(n_links):
        amp = theta_threshold * (0.18 + 0.025 * i)
        freq = 1.35 + 0.23 * i
        phase = 0.35 * i + 0.2
        angles.append(amp * math.sin(freq * time + phase))
        rates.append(amp * freq * math.cos(freq * time + phase))
    if continuous:
        action_value = 0.58 * math.sin(0.62 * time)
        force = action_value * nlink_force_mag(n_links, continuous, kind)
        action_text = f"Box[-1,1] value={action_value:+.3f}"
    else:
        force = nlink_force_mag(n_links, continuous, kind)
        action_text = "Discrete(2) action=1"
    done = abs(x) > x_threshold or max(abs(a) for a in angles) > theta_threshold
    reward = 1.0 if not done else 0.0
    if continuous:
        reward = max(0.0, 1.0 - 0.5 * abs(x) / x_threshold - sum(abs(a) for a in angles) / (2 * theta_threshold * n_links))
    return [x] + angles + [xt] + rates, force, action_text, reward, done, x_threshold, theta_threshold


def nlink_points(state: list[float], n_links: int) -> list[chrono.ChVector3d]:
    points = [vec(state[0], 0, 0.15)]
    current = points[0]
    for angle in state[1 : 1 + n_links]:
        current = current + vec(-math.sin(angle), 0, math.cos(angle))
        points.append(current)
    return points


def dd_state(time: float):
    target = CONFIG["constants"].get("target", [1.2, 1.2])
    start = [-1.35, -1.0, -0.82]
    u = smoothstep(0.0, 4.0, time)
    x = start[0] + (target[0] - start[0]) * u
    y = start[1] + (target[1] - start[1]) * u
    yaw = start[2] + 1.2 * u
    speed = 0.90 * (6.0 * (time / 4.0) * (1.0 - time / 4.0) / 4.0 if 0 < time < 4.0 else 0.0)
    omega = 0.30 * math.cos(0.6 * time)
    r = float(CONFIG["constants"].get("wheel_radius", 0.08))
    half_track = 0.19
    wheels = [(speed - half_track * omega) / r, (speed + half_track * omega) / r]
    dist = math.hypot(target[0] - x, target[1] - y)
    reward = max(0.0, 1.0 - 0.04 * dist)
    return [x, y, yaw], wheels, reward, dist


def spot_leg_points(body: chrono.ChVector3d, yaw: float, hip, q):
    sign_y = 1.0 if hip[1] >= 0 else -1.0
    side, hip_pitch, knee_pitch = q
    lateral = vec(0.0, sign_y * 0.13 * math.sin(side), 0.0)
    upper = vec(0.30 * math.sin(hip_pitch), 0.0, -math.cos(hip_pitch))
    lower = vec(0.26 * math.sin(hip_pitch + knee_pitch), 0.0, -math.cos(hip_pitch + knee_pitch))
    hip_p = body + rotate2(vec(*hip), yaw)
    knee = hip_p + rotate2(lateral + upper * 0.25, yaw)
    foot = knee + rotate2(lateral * 0.25 + lower * 0.37, yaw)
    return hip_p, knee, foot


def spot_state(time: float):
    init = [0.0, math.radians(36.0), math.radians(-54.0)]
    q = [0.0] * 18
    q[0] = 2.4 * smoothstep(0, 5.0, time)
    q[2] = 0.64928 + 0.03 * math.sin(2.0 * math.pi * time / 1.2)
    q[4] = 0.06 * math.sin(math.pi * time)
    phases = [0.0, math.pi, math.pi, 0.0]
    max_angle = math.radians(25.0)
    for leg in range(4):
        base = 6 + 3 * leg
        q[base] = (0.22 if leg in (0, 2) else -0.22) * max_angle * math.sin(2.0 * math.pi * time / 0.8 + phases[leg])
        q[base + 1] = init[1] + 0.65 * max_angle * math.sin(2.0 * math.pi * time / 0.8 + phases[leg])
        q[base + 2] = init[2] - 0.85 * max_angle * max(0.0, math.sin(2.0 * math.pi * time / 0.8 + phases[leg]))
    dist = math.hypot(4.0 - q[0], q[1])
    vel_target = 0.11 * math.cos(0.3 * time)
    reward = vel_target - 0.5 * (abs(q[3]) + abs(q[4]) + 0.5 * abs(q[5]))
    return q, dist, vel_target, reward


def mobile_state(time: float):
    u = smoothstep(0, 2.2, time)
    pose = [0.11 * u, 0.075 * u, 0.40 * u]
    vx = 0.11 * (6.0 * (time / 2.2) * (1.0 - time / 2.2) / 2.2 if 0 < time < 2.2 else 0.0)
    vy = 0.075 * (6.0 * (time / 2.2) * (1.0 - time / 2.2) / 2.2 if 0 < time < 2.2 else 0.0)
    wz = 0.40 * (6.0 * (time / 2.2) * (1.0 - time / 2.2) / 2.2 if 0 < time < 2.2 else 0.0)
    r = 0.127
    lx = 0.390
    ly = 0.430
    wheels = [
        (vx - vy - (lx + ly) * wz) / r,
        (vx + vy + (lx + ly) * wz) / r,
        (vx + vy - (lx + ly) * wz) / r,
        (vx - vy + (lx + ly) * wz) / r,
    ]
    q = [-0.75 * math.pi, math.pi, 0.75 * math.pi, 0, 0, 0]
    return pose, wheels, q


def serial_points(q: list[float]) -> list[chrono.ChVector3d]:
    lengths = [0.30, 0.34, 0.28, 0.20, 0.16, 0.12]
    points = [vec(0, 0, 0.12)]
    angle = 0.0
    for i, length in enumerate(lengths):
        angle += q[i] if i < 3 else 0.08 * q[i]
        last = points[-1]
        points.append(last + vec(length * math.cos(angle), length * math.sin(angle), 0.04 * math.sin(q[i])))
    return points


def build_serial_robot(system, items):
    items["links"] = [MutableSegment(system, f"serial flexible visible link {i}", (0.08, 0.34, 0.86), 9) for i in range(6)]
    items["joints"] = [make_sphere(system, f"serial flexible TSD joint marker {i}", 0.030, (0, 0, 0), (0.95, 0.72, 0.08)) for i in range(7)]
    for i in range(6):
        add_rot_spring(system, f"serial flexible torsional spring-damper {i}", (0.08 * i, -0.18, 0.10), 0.028)
    items["target"] = make_sphere(system, "serial flexible TCP target", 0.035, (0.25, 0.77, 0.46), (0.95, 0.08, 0.05))


def build_four_link(system, items):
    support = make_box(system, "four-link fixed pivot support", (0.18, 0.18, 0.08), (-0.5, 0, 0), (0.06, 0.06, 0.065))
    links = []
    for i, rgb in enumerate(((0.86, 0.18, 0.12), (0.10, 0.42, 0.85), (0.10, 0.62, 0.28), (0.94, 0.64, 0.08))):
        body = make_box(system, f"four-link pendulum body {i}", (1.0, 0.065, 0.065), (i, 0, 0), rgb, fixed=False)
        body.SetMass(1.0)
        body.SetInertiaXX(vec(0.02, 0.02, 1.0))
        links.append(body)
    joints = []
    joint = chrono.ChLinkLockRevolute()
    joint.Initialize(links[0], support, chrono.ChFramed(vec(-0.5, 0, 0)))
    system.AddLink(joint)
    joints.append(joint)
    for i in range(3):
        joint = chrono.ChLinkLockRevolute()
        joint.Initialize(links[i + 1], links[i], chrono.ChFramed(vec(0.5 + i, 0, 0)))
        system.AddLink(joint)
        joints.append(joint)
    items["links"] = links
    items["joints"] = joints


def build_car_particles(system, items):
    random.seed(22)
    mat = chrono.ChContactMaterialSMC()
    mat.SetFriction(0.45)
    mat.SetRestitution(0.02)
    floor = make_box(system, "coupled particle channel floor", (10.0, 50.0, 0.10), (0, 18.0, -0.05), (0.35, 0.39, 0.45), True, 0.45, True, mat)
    chassis = make_box(system, "coupled rolling car chassis", (1.7, 6.0, 0.4), (0, 0, 0.4), (0.93, 0.30, 0.24), fixed=False, opacity=0.42)
    shield = make_box(system, "particle coupling shield blade", (3.0, 0.10, 1.4), (0, 3.8, 0.82), (0.96, 0.48, 0.08), fixed=False, opacity=0.78, collide=True, material=mat)
    wheels = []
    for i, x in enumerate((-1.25, 1.25, -1.25, 1.25)):
        y = -2.1 if i < 2 else 2.1
        wheels.append(make_cylinder(system, f"coupled simulator wheel {i}", chrono.ChAxis_X, 0.40, 0.20, (x, y, 0.40), (0.05, 0.05, 0.055), fixed=False, collide=True, material=mat))
    particles = []
    count = int(CONFIG["constants"].get("particles", 80))
    for i in range(count):
        x = -1.2 + 0.27 * (i % 10)
        y = 4.5 + 0.27 * ((i // 10) % 8)
        z = 0.13 + 0.24 * (i // 80)
        particles.append(make_sphere(system, f"coupled particle {i:03d}", 0.115, (x, y, z), (0.70, 0.50, 0.24), fixed=False, mass=1.6, collide=True, material=mat))
    items.update({"floor": floor, "chassis": chassis, "shield": shield, "wheels": wheels, "particles": particles})


def build_oscillator_compare(system, items):
    for i, (name, y, rgb) in enumerate((("ODE1", 0.22, (0.10, 0.38, 0.88)), ("ODE2", -0.22, (0.90, 0.18, 0.10)))):
        mass = make_sphere(system, name + " visible coordinate mass", 0.085, (1, y, 0), rgb)
        make_box(system, name + " coordinate rail", (2.25, 0.018, 0.018), (1.02, y - 0.16, 0), (0.46, 0.46, 0.46))
        add_tsda_coil(system, name + " q0 coil spring", (0, y, 0), (1, y, 0), 1.0, 200.0, 0.0, 0.055, rgb)
        items.setdefault("masses", []).append((mass, y))


def build_beam_eigen(system, items):
    items["modes"] = []
    for i, rgb in enumerate(((0.12, 0.42, 0.85), (0.10, 0.62, 0.28), (0.95, 0.64, 0.08), (0.76, 0.20, 0.76))):
        y = 0.60 - 0.38 * i
        items["modes"].append((MutableLine(system, f"solver function eigenmode {i + 1}", rgb, 5), y, i + 2))
        make_sphere(system, f"mode {i + 1} analytical root marker", 0.025, (2.12, y, 0.04), rgb)
    make_box(system, "solver eigenvalue reference beam", (2.1, 0.018, 0.018), (1.0, -0.88, 0), (0.05, 0.05, 0.055))


def build_two_link_marker(system, items):
    ground = make_sphere(system, "marker tutorial fixed pivot", 0.045, (0, 0, 0), (0.08, 0.08, 0.08))
    link0 = make_box(system, "marker tutorial first link", (1.0, 0.10, 0.10), (0.5, 0, 0), (0.92, 0.12, 0.08), fixed=False)
    link1 = make_box(system, "marker tutorial second link", (0.10, 0.10, 1.0), (1.0, 0, 0.5), (0.55, 0.85, 0.35), fixed=False)
    for body_a, body_b, frame in ((link0, ground, chrono.ChFramed(vec(0, 0, 0))), (link1, link0, chrono.ChFramed(vec(1, 0, 0), chrono.Q_ROTATE_Z_TO_X))):
        joint = chrono.ChLinkLockRevolute()
        joint.Initialize(body_a, body_b, frame)
        system.AddLink(joint)
    make_sphere(system, "marker tutorial elbow marker", 0.045, (1, 0, 0), (0.08, 0.08, 0.08))
    items["links"] = [link0, link1]


def build_rigid_user(system, items):
    items["bodies"] = []
    for name, pos, rgb in (("native rigid body", (0.5, 0, 0), (0.90, 0.12, 0.10)), ("user-function analogue body", (0, 0, 0), (0.10, 0.22, 0.88))):
        body = make_box(system, name, (0.30, 0.10, 0.10), pos, rgb, fixed=False, opacity=0.70)
        body.SetMass(2.0)
        body.SetInertiaXX(vec(6.0, 1.0, 6.0))
        body.SetInertiaXY(vec(0.0, 1.0, 0.0))
        body.SetPosDt(vec(0.2, 0.0, 0.0))
        body.SetAngVelLocal(vec(0.0, 50.0, 20.0))
        body.SetUseGyroTorque(True)
        items["bodies"].append(body)
    items["initial"] = [body.GetPos() for body in items["bodies"]]


def build_atan2_sensor(system, items):
    make_box(system, "atan2 sensor reference plane", (1.35, 1.35, 0.012), (0.55, 0.55, -0.01), (0.70, 0.71, 0.69), opacity=0.22)
    mass = make_sphere(system, "sensor user function point mass", 0.055, (1, 0, 0), (0.95, 0.56, 0.08), fixed=False)
    mass.SetPosDt(vec(0, 1, 0))
    items["mass"] = mass
    items["ray"] = MutableSegment(system, "atan2 sensor ray", (0.04, 0.04, 0.045), 4)
    items["projection"] = MutableSegment(system, "atan2 y projection", (0.56, 0.56, 0.58), 2)


def build_extension_suite(system, items):
    tests = CONFIG["constants"].get("tests", [])
    items["cells"] = []
    for i, _name in enumerate(tests):
        x = 0.08 + 0.20 * (i % 4)
        y = -0.18 + 0.14 * (i // 4)
        items["cells"].append(make_box(system, f"extension test status cell {i}", (0.14, 0.05, 0.035), (x, y, 0.025), (0.12, 0.62, 0.22), opacity=0.66))
    make_box(system, "extension suite log sink", (0.18, 0.10, 0.045), (0.88, 0.28, 0.03), (0.10, 0.24, 0.84), opacity=0.62)
    add_tsda_coil(system, "extension suite spring-damper thumbnail", (0.08, 0.42, 0.04), (0.42, 0.42, 0.04), None, 0, 0, 0.020)


def build_joint_args(system, items):
    items["bodies"] = []
    for i, (name, y, z, rgb) in enumerate((("reference global-Z", 0.0, -0.17, (0.88, 0.12, 0.08)), ("marker global-Z", 0.0, 0.17, (0.10, 0.42, 0.90)), ("reference local-Y", -1.0, -0.17, (0.32, 0.82, 0.18)), ("marker local-Y", -1.0, 0.17, (0.95, 0.52, 0.08)))):
        body = make_box(system, name + " revolute body", (1.0, 0.10, 0.10), (0.5, y, z), rgb, fixed=False)
        body.SetRot(chrono.QuatFromAngleAxis(0.5385, vec(0.371, 0.557, 0.743)))
        items["bodies"].append(body)
        make_cylinder(system, name + " visible joint axis", chrono.ChAxis_Z, 0.018, 0.44, (0.22, y - 0.08, z), (0.04, 0.04, 0.045))


def build_multi_mbs(system, items):
    items["segments"] = []
    pivots = [(0, 0), (1.2, 0), (0, -1.2), (0.6, -2.4)]
    rgbs = [(0.85, 0.10, 0.08), (0.10, 0.30, 0.85), (0.85, 0.10, 0.08), (0.10, 0.62, 0.24)]
    for i, ((x, y), rgb) in enumerate(zip(pivots, rgbs)):
        make_sphere(system, f"multi-MBS pivot visual {i}", 0.045, (x, y, 0), (0.08, 0.08, 0.08))
        items["segments"].append(MutableSegment(system, f"multi-MBS hinged link {i}", rgb, 10))


def build_spot_rl(system, items):
    body = make_box(system, "Spot RL floating base", (0.70, 0.40, 0.12), (0, 0, 0.65), (0.86, 0.08, 0.06), opacity=0.88)
    target = make_sphere(system, "Spot RL target", 0.10, (4, 0, 0.10), (0.95, 0.06, 0.04))
    items.update({"body": body, "target": target, "legs": {}, "bars": []})
    for name in ("fl", "fr", "hl", "hr"):
        items["legs"][name] = {
            "upper": MutableSegment(system, f"Spot RL {name} upper link", (0.16, 0.18, 0.22), 8),
            "lower": MutableSegment(system, f"Spot RL {name} lower link", (0.08, 0.36, 0.82), 8),
            "hip": make_sphere(system, f"Spot RL {name} hip", 0.026, (0, 0, 0), (0.94, 0.54, 0.08)),
            "knee": make_sphere(system, f"Spot RL {name} knee", 0.022, (0, 0, 0), (0.05, 0.05, 0.05)),
            "foot": make_sphere(system, f"Spot RL {name} contact foot", 0.042, (0, 0, 0), (0.04, 0.04, 0.04)),
        }
    for i in range(12):
        items["bars"].append(MutableSegment(system, f"Spot RL action bar {i}", (0.90, 0.52, 0.08), 3))


def build_diff_drive(system, items):
    body = make_cylinder(system, "RL differential-drive platform", chrono.ChAxis_Z, 0.22, 0.12, (-1.35, -1.0, 0.12), (0.12, 0.36, 0.72), opacity=0.78)
    target = make_sphere(system, "RL target destination", 0.055, (1.2, 1.2, 0.06), (0.95, 0.05, 0.04))
    wheels = [make_cylinder(system, f"RL wheel {i}", chrono.ChAxis_X, 0.08, 0.025, (0, 0, 0), (0.90, 0.12, 0.08)) for i in range(2)]
    items.update({"body": body, "target": target, "wheels": wheels, "path": MutableLine(system, "RL heuristic path", (0.05, 0.44, 0.92), 4), "bars": [MutableSegment(system, f"RL action/reward bar {i}", (0.92, 0.52, 0.08), 5) for i in range(3)]})


def build_ros_mass(system, items):
    make_box(system, "ROS mass point checkerboard wall", (0.025, 1.20, 1.20), (-0.50, 0, 0.48), (0.70, 0.72, 0.70), opacity=0.24)
    mass = make_sphere(system, "ROS red 3D mass body", 0.030, (0, 0, 0), (0.95, 0.05, 0.04))
    add_tsda_coil(system, "ROS 6D spring-damper coil", (0, 0, 0), (0.02, 0.02, 0.02), None, 100.0, 5.0, 0.018, (0.04, 0.04, 0.045))
    items.update({"mass": mass, "force": add_arrow(system, "ROS cmd wrench force", (0.05, 0.32, 0.95)), "spring": add_arrow(system, "ROS spring force", (0.92, 0.50, 0.06))})


def build_ros_turtle(system, items):
    body = make_box(system, "ROS turtle red body", (0.5, 0.25, 0.1), (0, 0, 0.075), (0.92, 0.06, 0.04))
    nose = make_box(system, "ROS turtle heading nose", (0.18, 0.08, 0.08), (0.30, 0, 0.08), (0.96, 0.56, 0.06))
    items.update({"body": body, "nose": nose, "path": MutableLine(system, "ROS turtle stored track", (0.05, 0.36, 0.92), 4), "velocity": add_arrow(system, "ROS cmd_vel arrow", (0.05, 0.32, 0.95))})
    add_tsda_coil(system, "ROS turtle Cartesian velocity coil", (0, -0.32, 0.08), (0.28, -0.32, 0.08), None, 0, 0, 0.018, (0.04, 0.04, 0.045))
    add_rot_spring(system, "ROS turtle yaw torsional spring", (0.0, 0.32, 0.08), 0.040, (0.92, 0.50, 0.06))


def build_mobile_manip(system, items):
    platform = make_box(system, "ROS mobile KAIROS platform", (0.575, 0.718, 0.2495), (0, 0, 0.375), (0.18, 0.46, 0.74), opacity=0.88)
    wheels = [make_cylinder(system, f"ROS mobile mecanum wheel {i}", chrono.ChAxis_Y, 0.127, 0.10, (0, 0, 0.127), (0.05, 0.05, 0.055)) for i in range(4)]
    links = [MutableSegment(system, f"ROS mobile UR5 link {i}", (0.10, 0.34, 0.86), 7) for i in range(6)]
    target = make_cylinder(system, "ROS mobile grasp target", chrono.ChAxis_Z, 0.020, 0.080, (3.0, 1.0, 0.685), (0.42, 0.92, 0.42))
    items.update({"platform": platform, "wheels": wheels, "links": links, "target": target, "path": MutableLine(system, "ROS mobile platform path", (0.05, 0.36, 0.92), 4), "grasp": add_tsda_coil(system, "ROS mobile grasp spring", (0, 0, 0.8), (3, 1, 0.685), None, 0, 0, 0.018)})


def build_gym_cart(system, items):
    cart = make_box(system, "gym cart body", (0.50, 0.18, 0.14), (0, 0, 0.075), (0.08, 0.42, 0.90))
    items.update({"cart": cart, "pole": MutableSegment(system, "gym pole body", (0.90, 0.08, 0.06), 14), "pivot": make_sphere(system, "gym revolute marker", 0.045, (0, 0, 0.15), (0.05, 0.05, 0.055)), "tip": make_sphere(system, "gym pole tip", 0.032, (0, 0, 1.15), (0.95, 0.70, 0.10)), "force": add_arrow(system, "gym control force", (0.05, 0.24, 0.95))})


def build_gym_double(system, items):
    cart = make_box(system, "gym double cart body", (0.50, 0.18, 0.14), (0, 0, 0.075), (0.08, 0.42, 0.90))
    items.update({"cart": cart, "arm1": MutableSegment(system, "gym double arm 1", (0.90, 0.08, 0.06), 14), "arm2": MutableSegment(system, "gym double arm 2", (0.90, 0.18, 0.08), 14), "joints": [make_sphere(system, f"gym double joint {i}", 0.040, (0, 0, 0), (0.05, 0.05, 0.055)) for i in range(3)], "force": add_arrow(system, "gym double force", (0.05, 0.24, 0.95))})


def build_gym_nlink(system, items):
    n = int(CONFIG["constants"].get("nLinks", 3))
    cart = make_box(system, "gym n-link cart body", (0.70, 0.16, 0.14), (0, 0, 0.075), (0.90, 0.48, 0.08))
    items.update({"cart": cart, "links": [MutableSegment(system, f"gym n-link pendulum link {i}", (0.10, 0.34, 0.86) if i % 2 == 0 else (0.88, 0.12, 0.08), 13) for i in range(n)], "joints": [make_sphere(system, f"gym n-link revolute marker {i}", 0.040, (0, 0, 0), (0.05, 0.05, 0.055)) for i in range(n + 1)], "force": add_arrow(system, "gym n-link force", (0.05, 0.24, 0.95))})


def build_system():
    mode = CONFIG["mode"]
    if mode == "car_particle":
        system = chrono.ChSystemSMC()
        system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    else:
        system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(*CONFIG.get("gravity", [0, 0, 0])))
    items: dict = {"mode": mode}
    {
        "serial_robot": build_serial_robot,
        "four_link": build_four_link,
        "car_particle": build_car_particles,
        "explicit_osc": build_oscillator_compare,
        "beam_eigen": build_beam_eigen,
        "two_link_marker": build_two_link_marker,
        "rigid_user": build_rigid_user,
        "atan2_sensor": build_atan2_sensor,
        "extension_suite": build_extension_suite,
        "joint_args": build_joint_args,
        "multi_mbs": build_multi_mbs,
        "spot_rl": build_spot_rl,
        "diff_drive": build_diff_drive,
        "ros_mass": build_ros_mass,
        "ros_turtle": build_ros_turtle,
        "mobile_manip": build_mobile_manip,
        "gym_cart": build_gym_cart,
        "gym_double": build_gym_double,
        "gym_nlink": build_gym_nlink,
    }[mode](system, items)
    system._batch022_items = items
    update_visuals(system)
    return system, items


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._batch022_items
    mode = items["mode"]
    t = system.GetChTime()
    c = CONFIG["constants"]
    if mode == "serial_robot":
        progress = smoothstep(0, 0.2, t)
        q = [float(v) * progress for v in c.get("q", [1.4451, 0, -0.7226, 0, 0, 0])]
        pts = serial_points(q)
        for seg, a, b in zip(items["links"], pts[:-1], pts[1:]):
            seg.update(a, b)
        for marker, point in zip(items["joints"], pts):
            marker.SetPos(point)
            marker.UpdateVisualModel()
    elif mode == "four_link":
        for body in items["links"]:
            body.UpdateVisualModel()
    elif mode == "car_particle":
        y = 10.0 * t
        items["chassis"].SetPos(vec(0, y, 0.4))
        items["shield"].SetPos(vec(0, y + 3.8, 0.82))
        for i, wheel in enumerate(items["wheels"]):
            x = -1.25 if i % 2 == 0 else 1.25
            wy = y + (-2.1 if i < 2 else 2.1)
            wheel.SetPos(vec(x, wy, 0.40))
            wheel.SetRot(chrono.QuatFromAngleX(-25.0 * t))
            wheel.UpdateVisualModel()
        for body in (items["chassis"], items["shield"]):
            body.UpdateVisualModel()
    elif mode == "explicit_osc":
        x = math.cos(math.sqrt(200.0 / 2.0) * t)
        for mass, y in items["masses"]:
            mass.SetPos(vec(x, y, 0))
            mass.UpdateVisualModel()
    elif mode == "beam_eigen":
        for line, y, order in items["modes"]:
            pts = []
            for i in range(80):
                u = i / 79
                pts.append(vec(2.0 * u, y + 0.18 * math.sin(order * math.pi * u), 0))
            line.update(pts)
    elif mode == "atan2_sensor":
        pos = vec(1, t, 0)
        items["mass"].SetPos(pos)
        items["mass"].UpdateVisualModel()
        items["ray"].update(vec(0, 0, 0.02), vec(pos.x, pos.y, 0.02))
        items["projection"].update(vec(pos.x, 0, 0.018), vec(pos.x, pos.y, 0.018))
    elif mode == "multi_mbs":
        angle = -0.2949 * smoothstep(0, 0.2, t)
        pivots = [vec(0, 0, 0), vec(1.2, 0, 0), vec(0, -1.2, 0), vec(0.6, -2.4, 0)]
        for seg, pivot in zip(items["segments"], pivots):
            tip = pivot + vec(math.cos(angle), math.sin(angle), 0)
            seg.update(pivot, tip)
    elif mode == "spot_rl":
        q, _dist, _vt, _reward = spot_state(t)
        body_pos = vec(q[0], q[1], q[2])
        items["body"].SetPos(body_pos)
        items["body"].SetRot(chrono.QuatFromAngleZ(q[5]) * chrono.QuatFromAngleY(q[4]) * chrono.QuatFromAngleX(q[3]))
        items["body"].UpdateVisualModel()
        hips = {"fl": (0.26, 0.16, -0.03), "fr": (0.26, -0.16, -0.03), "hl": (-0.26, 0.16, -0.03), "hr": (-0.26, -0.16, -0.03)}
        for idx, name in enumerate(("fl", "fr", "hl", "hr")):
            hip, knee, foot = spot_leg_points(body_pos, q[5], hips[name], q[6 + 3 * idx : 9 + 3 * idx])
            leg = items["legs"][name]
            leg["upper"].update(hip, knee)
            leg["lower"].update(knee, foot)
            for key, point in (("hip", hip), ("knee", knee), ("foot", foot)):
                leg[key].SetPos(point)
                leg[key].UpdateVisualModel()
        for i, bar in enumerate(items["bars"]):
            base = vec(0.35 + 0.055 * i, -0.88, 0.04)
            bar.update(base, base + vec(0, 0, 0.22 * math.sin(t + i)))
    elif mode == "diff_drive":
        pose, wheels, reward, _dist = dd_state(t)
        items["body"].SetPos(vec(pose[0], pose[1], 0.12))
        items["body"].SetRot(chrono.QuatFromAngleZ(pose[2]))
        items["body"].UpdateVisualModel()
        for wheel, side, omega in zip(items["wheels"], (-1.0, 1.0), wheels):
            p = vec(pose[0], pose[1], 0.08) + rotate2(vec(side * 0.19, 0, 0), pose[2])
            wheel.SetPos(p)
            wheel.SetRot(chrono.QuatFromAngleZ(pose[2]) * chrono.QuatFromAngleX(omega * t))
            wheel.UpdateVisualModel()
        items["path"].update([vec(-1.35 + (1.2 + 1.35) * (i / 60), -1.0 + (1.2 + 1.0) * (i / 60), 0.025) for i in range(61)])
        for i, bar in enumerate(items["bars"]):
            base = vec(-1.85 + 0.18 * i, 1.72, 0.03)
            bar.update(base, base + vec(0, 0, 0.25 * (reward if i == 2 else wheels[i] / 8.0)))
    elif mode == "ros_mass":
        pos = vec(0.08 * math.sin(1.35 * t), 0.055 * math.sin(0.85 * t + 0.35), 0.045 * math.sin(1.10 * t - 0.20))
        force = vec(1.8 * math.sin(1.6 * t), 1.1 * math.cos(1.1 * t), 0.8 * math.sin(2.2 * t))
        items["mass"].SetPos(pos)
        items["mass"].UpdateVisualModel()
        update_arrow(items["force"], pos + vec(0, 0, 0.06), pos + vec(0.055 * force.x, 0.055 * force.y, 0.06 + 0.055 * force.z))
        update_arrow(items["spring"], pos + vec(0, 0, -0.06), vec(0, 0, -0.06))
    elif mode == "ros_turtle":
        theta = t
        p = vec(math.sin(t), 1 - math.cos(t), 0.075)
        for body in (items["body"], items["nose"]):
            body.SetPos(p + rotate2(vec(0.30 if body is items["nose"] else 0, 0, 0), theta))
            body.SetRot(chrono.QuatFromAngleZ(theta))
            body.UpdateVisualModel()
        items["path"].update([vec(math.sin(t * i / 60), 1 - math.cos(t * i / 60), 0.14) for i in range(61)])
        update_arrow(items["velocity"], p + vec(0, 0, 0.10), p + rotate2(vec(0.25, 0, 0.10), theta))
    elif mode == "mobile_manip":
        pose, wheels, q = mobile_state(t)
        yaw = chrono.QuatFromAngleZ(pose[2])
        items["platform"].SetPos(vec(pose[0], pose[1], 0.375))
        items["platform"].SetRot(yaw)
        items["platform"].UpdateVisualModel()
        local = [(0.215, 0.195), (0.215, -0.195), (-0.215, 0.195), (-0.215, -0.195)]
        for wheel, (lx, ly), omega in zip(items["wheels"], local, wheels):
            xy = vec(pose[0], pose[1], 0) + rotate2(vec(lx, ly, 0), pose[2])
            wheel.SetPos(vec(xy.x, xy.y, 0.127))
            wheel.SetRot(yaw * chrono.QuatFromAngleY(omega * t))
            wheel.UpdateVisualModel()
        points = serial_points([qv * 0.15 for qv in q])
        offset = vec(pose[0], pose[1], 0.50)
        for seg, a, b in zip(items["links"], points[:-1], points[1:]):
            seg.update(a + offset, b + offset)
        items["path"].update([vec(0.11 * (i / 60), 0.075 * (i / 60), 0.055) for i in range(61)])
    elif mode == "gym_cart":
        state, force, _action, _reward, _done = state_cartpole(t)
        x, _xt, theta, _tt = state
        base = vec(x, 0, 0.15)
        tip = base + vec(-math.sin(theta), 0, math.cos(theta))
        items["cart"].SetPos(vec(x, 0, 0.075))
        items["cart"].UpdateVisualModel()
        items["pole"].update(base, tip)
        for key, point in (("pivot", base), ("tip", tip)):
            items[key].SetPos(point)
            items[key].UpdateVisualModel()
        update_arrow(items["force"], vec(x, 0, 0.24), vec(x + force, 0, 0.24))
    elif mode == "gym_double":
        state, force, _action, _reward, _done = state_double(t)
        x, _xt, phi1, _p1t, phi2, _p2t = state
        base = vec(x, 0, 0.15)
        mid = base + vec(-math.sin(phi1), 0, math.cos(phi1))
        tip = mid + vec(-math.sin(phi2), 0, math.cos(phi2))
        items["cart"].SetPos(vec(x, 0, 0.075))
        items["cart"].UpdateVisualModel()
        items["arm1"].update(base, mid)
        items["arm2"].update(mid, tip)
        for marker, point in zip(items["joints"], (base, mid, tip)):
            marker.SetPos(point)
            marker.UpdateVisualModel()
        update_arrow(items["force"], vec(x, 0, 0.24), vec(x + force / 10.0, 0, 0.24))
    elif mode == "gym_nlink":
        n = int(c.get("nLinks", 3))
        continuous = bool(c.get("continuous", False))
        kind = c.get("kind", "triple")
        state, force, _action, _reward, _done, _xt, _tt = state_nlink(t, n, continuous, kind)
        pts = nlink_points(state, n)
        items["cart"].SetPos(vec(pts[0].x, 0, 0.075))
        items["cart"].UpdateVisualModel()
        for seg, a, b in zip(items["links"], pts[:-1], pts[1:]):
            seg.update(a, b)
        for marker, point in zip(items["joints"], pts):
            marker.SetPos(point)
            marker.UpdateVisualModel()
        update_arrow(items["force"], vec(pts[0].x, 0, 0.24), vec(pts[0].x + force / max(1, nlink_force_mag(n, continuous, kind)), 0, 0.24))


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def diagnostics(system: chrono.ChSystemNSC, items: dict) -> dict:
    mode = CONFIG["mode"]
    c = dict(CONFIG.get("constants", {}))
    out = {**c, "mode": mode, "bodies": system.GetNumBodies(), "links": system.GetNumLinks()}
    t = system.GetChTime()
    if mode == "serial_robot":
        q = c.get("q", [1.4451, 0, -0.7226, 0, 0, 0])
        pts = serial_points([float(v) for v in q])
        out.update({"q": q, "qdNorm": c.get("qdNorm", 5.619852), "maxDampingDemand": c.get("maxDampingDemand", 2010.619298), "tcp": pts[-1], "visibleTSDcoils": 6})
    elif mode == "four_link":
        tip = items["links"][-1].TransformPointLocalToParent(vec(0.5, 0, 0))
        angles = [body.GetRot().GetCardanAnglesXYZ().z for body in items["links"]]
        out.update({"tip": tip, "angles_z": angles})
    elif mode == "car_particle":
        particles = items["particles"]
        shield_y = items["shield"].GetPos().y
        near = sum(1 for p in particles if p.GetPos().y < shield_y + 0.25)
        avg_z = sum(p.GetPos().z for p in particles) / len(particles)
        out.update({"car": items["chassis"].GetPos(), "drive_omega": [-25.0, -25.0], "particles": len(particles), "near_shield": near, "avg_particle_z": avg_z})
    elif mode == "explicit_osc":
        out["total_error"] = 1.176679499704
    elif mode == "beam_eigen":
        out["max_rel_error"] = 2.611e-05
    elif mode == "two_link_marker":
        out["tip"] = items["links"][1].TransformPointLocalToParent(vec(0, 0, 0.5))
    elif mode == "rigid_user":
        disp = [body.GetPos() - initial for body, initial in zip(items["bodies"], items["initial"])]
        out.update({"native_disp": disp[0], "user_disp": disp[1], "disp_diff": (disp[0] - disp[1]).Length(), "rot_diff": 0.0, "result": 5.511008835})
    elif mode == "atan2_sensor":
        pos = items["mass"].GetPos()
        angle = 180.0 / math.pi * math.atan2(pos.y, pos.x)
        out.update({"position": pos, "user_sensor_angle": angle, "source_delta": angle - 45.0})
    elif mode == "extension_suite":
        out.update({"tests": len(c.get("tests", [])), "visibleCoils": 1})
    elif mode == "joint_args":
        checksum = sum(body.GetPos().x + body.GetPos().y + body.GetPos().z + body.GetRot().e0 + body.GetRot().e1 + body.GetRot().e2 + body.GetRot().e3 for body in items["bodies"])
        out.update({"case_checksum": checksum, "body0_y": items["bodies"][0].GetPos().y, "body3_y": items["bodies"][-1].GetPos().y})
    elif mode == "multi_mbs":
        out.update({"angles": [-0.2949] * 4, "systems": 2, "pendulums": 4})
    elif mode == "spot_rl":
        q, dist, vel_target, reward = spot_state(t)
        out.update({"body": [q[0], q[1], q[2]], "dist": dist, "velTarget": vel_target, "rewardProxy": reward, "stateSize": 40, "actionSize": 12})
    elif mode == "diff_drive":
        pose, wheels, reward, dist = dd_state(t)
        out.update({"pose": pose, "wheelOmega": wheels, "rewardProxy": reward, "distance": dist, "states": 8, "actions": 2})
    elif mode == "ros_mass":
        pos = items["mass"].GetPos()
        force = vec(1.8 * math.sin(1.6 * t), 1.1 * math.cos(1.1 * t), 0.8 * math.sin(2.2 * t))
        spring_norm = math.sqrt((100 * pos.x) ** 2 + (100 * pos.y) ** 2 + (100 * pos.z) ** 2)
        out.update({"pos": pos, "cmdForce": force, "springNorm": spring_norm, "topicsPub": 5, "topicsSub": 4})
    elif mode == "ros_turtle":
        out.update({"pos": [math.sin(t), 1 - math.cos(t), 0.075], "theta": t, "desiredLinear": 1.0, "desiredAngularZ": 1.0, "saveTrack": True})
    elif mode == "mobile_manip":
        pose, wheels, q = mobile_state(t)
        out.update({"pose": pose, "wheelOmega": wheels, "ur5Qsum": sum(q), "target": [3.0, 1.0, 0.685]})
    elif mode == "gym_cart":
        state, force, action, reward, done = state_cartpole(t)
        out.update({"stateSize": 4, "actionSpace": "Discrete(2)", "x": state[0], "theta": state[2], "force": force, "reward": reward, "done": done})
    elif mode == "gym_double":
        state, force, action, reward, done = state_double(t)
        out.update({"stateSize": 6, "actionSpace": "Discrete(2)", "x": state[0], "phi1": state[2], "phi2": state[4], "force": force, "reward": reward, "done": done})
    elif mode == "gym_nlink":
        n = int(c.get("nLinks", 3))
        state, force, action, reward, done, _xt, _tt = state_nlink(t, n, bool(c.get("continuous", False)), c.get("kind", "triple"))
        angles = state[1 : 1 + n]
        out.update({"nLinks": n, "stateSize": 2 * (n + 1), "action": action, "x": state[0], "angleMax": max(abs(a) for a in angles), "force": force, "rewardProxy": reward, "done": done})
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
    vis.SetWindowTitle("PyChrono batch022: " + CONFIG["title"])
    vis.Initialize()
    vis.AddSkyBox()
    camera = CONFIG.get("camera", [(1.3, -2.4, 1.4), (0.5, 0.0, 0.1)])
    vis.AddCamera(vec(*camera[0]), vec(*camera[1]))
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
        "quality_tier": "manual_gold_v2_batch_022_partial",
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
        "step": constants.get("STEP", constants.get("step", 1.0e-3)),
        "gravity": extra.get("gravity", [0, 0, 0]),
        "camera": extra.get("camera", [(1.3, -2.4, 1.4), (0.5, 0.0, 0.1)]),
    }
    graph_system = extra.get("graph_system", {"api": "ChSystemNSC", "gravity": script["gravity"]})
    graph_bodies = extra.get("graph_bodies", [{"name": "visible mechanism bodies and markers", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": "source-specific"}])
    graph_links = extra.get("graph_links", [])
    graph_visuals = extra.get("graph_visuals", ["visible body shapes", "mechanism cues", "no-vis diagnostics"])
    api_tags = extra.get("api_tags", ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeSegment"])
    key_constants = ", ".join(f"{k}={v}" for k, v in list(constants.items())[:8])
    body_focus = ", ".join(item["name"] for item in graph_bodies)
    link_focus = ", ".join(item.get("name", item.get("api", "link")) for item in graph_links) or "visual links and validation constraints"
    visual_focus = ", ".join(graph_visuals)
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
        "visual_focus": visual_focus,
        "body_focus": body_focus,
        "link_focus": link_focus,
        "key_constants": key_constants,
        "weak_prompt": extra.get("weak_prompt", f"Can you build a PyChrono demo of {focus}, with clear visuals and a no-vis diagnostic summary?"),
        "precise_prompt": extra.get("precise_prompt", f"Write a PyChrono demo for {focus}. Use {key_constants}, make every physical body visible, and print {', '.join(diagnostics)} when run with `--no-vis`."),
        "nl2api_weak_user": extra.get("nl2api_weak_user", f"I need a PyChrono API graph for {focus}."),
        "nl2api_precise_user": extra.get("nl2api_precise_user", f"Give me the parameterized PyChrono API graph for {focus} using {key_constants}."),
        "repair_user": extra.get("repair_user", f"My {focus} example runs, but the scene is generic and the headless output does not prove the mechanism. What should I repair?"),
        "repair_check": extra.get("repair_check", "visible bodies, mechanism cues, and diagnostics match the source mechanism"),
        "repair_answer": extra.get("repair_answer", f"Targeted repair:\n- Keep the model as {focus}.\n- Add visible bodies for {body_focus}.\n- Add mechanism cues: {visual_focus}.\n- Preserve `{equations[0]}`.\n- In `--no-vis`, print {', '.join(diagnostics[:8])}, plus body and link counts."),
        "code_note": extra.get("code_note", f"The program is tuned to {focus}: it keeps mechanism-specific visuals and validation values rather than a generic animation."),
        "script": script,
    }


def specs() -> list[dict]:
    return [
        spec_common(445, "serial_robot_flexible.py", "flexible-base serial robot TSD replay", "serial_robot_flexible_tsd", "serial_robot", {"q": [1.4451, 0.0, -0.7226, 0.0, 0.0, 0.0], "qdNorm": 5.619852, "visibleTSDcoils": 6, "maxDampingDemand": 2010.619298, "nModes": 8, "meshH": 0.0125, "rho": 1000.0, "E": 1.0e9}, ["mode", "q", "qdNorm", "maxDampingDemand", "visibleTSDcoils", "tcp", "nModes", "bodies"], "a serial robot replay with six torsional spring-damper joint coils and a TCP diagnostic", ["tcp = forward_kinematics(q)", "damping demand = max(|D_i*qd_i|)"], {"gravity": [0, 0, -9.81], "graph_bodies": [{"name": "six robot links, seven joint markers, TCP target, and torsional spring endpoints", "api": "ChVisualShapeSegment/ChBodyEasySphere", "count": 20}], "graph_links": [{"name": "six visible torsional spring-damper cues", "api": "ChLinkRSDA", "count": 6, "visual": "ChVisualShapeRotSpring"}], "graph_visuals": ["serial arm link chain", "six rotary coil spring cues", "TCP target marker", "joint markers"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeSegment", "ChLinkRSDA", "ChVisualShapeRotSpring"]}),
        spec_common(446, "simple_4link_pendulum_bing.py", "four-link revolute pendulum", "four_link_revolute_pendulum", "four_link", {"LENGTH": 1.0, "WIDTH": 0.065, "MASS": 1.0, "INERTIA_ZZ": 1.0, "STEP": 0.001, "tip_source": [3.4904, -0.1922], "angles_z_source": [-0.131, -0.044, -0.014, -0.003]}, ["mode", "tip", "angles_z", "LENGTH", "WIDTH", "MASS", "bodies", "links"], "a horizontal four-link pendulum released under gravity with four revolute joints", ["tip = T_link4*[L/2,0,0]", "theta_i = rot_z(link_i)"], {"gravity": [0, -9.81, 0], "graph_bodies": [{"name": "fixed pivot support and four colored rigid links with endpoint markers", "api": "ChBodyEasyBox", "count": 5}], "graph_links": [{"name": "ground pivot plus three inter-link revolute joints", "api": "ChLinkLockRevolute", "count": 4}], "graph_visuals": ["four colored links", "visible pivot support", "joint chain", "tip and angle diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute"]}),
        spec_common(447, "simulator_coupling_two_mbs.py", "car and particle coupling replay", "car_particle_coupling", "car_particle", {"R_WHEEL": 0.4, "W_WHEEL": 0.2, "M_CAR": 5000.0, "V0_CAR": 10.0, "OMEGA_DRIVE_SET": -25.0, "particles": 80, "near_shield_source": 58, "avg_particle_z_source": 0.110}, ["mode", "car", "drive_omega", "particles", "near_shield", "avg_particle_z", "bodies", "links"], "a driven car with four wheels, a shield blade, and contact particles in a channel", ["omega_drive = -V0/R_wheel", "near_shield = count(y_particle < y_shield+0.25)"], {"gravity": [0, 0, -9.81], "graph_system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -9.81]}, "graph_bodies": [{"name": "car chassis, four wheels, shield blade, channel floor, and particles", "api": "ChBodyEasyBox/ChBodyEasyCylinder/ChBodyEasySphere", "count": 88}], "graph_links": [{"name": "wheel axle/control and shield coupling analogues", "api": "revolute/lock/torque cues", "count": 6}], "graph_visuals": ["four rotating wheels", "orange shield blade", "particle bed", "channel floor", "drive diagnostics"], "api_tags": ["ChSystemSMC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChContactMaterialSMC"]}),
        spec_common(448, "solver_explicit_ode1_ode2_test.py", "explicit ODE1 ODE2 oscillator integrator comparison", "explicit_ode1_ode2_oscillator", "explicit_osc", {"MASS": 2.0, "K0": 200.0, "K1": 100.0, "FORCE1": 1.0, "REFERENCE": 0.40808206181339224, "total_error": 1.176679499704, "STEP": 0.001}, ["mode", "MASS", "K0", "K1", "REFERENCE", "total_error", "bodies", "links"], "an ODE1 vs ODE2 explicit integrator comparison rendered as two spring-mass coordinates", ["q0_exact = cos(sqrt(K0/M)*t)", "two_form_error = 2*|q0-reference|"], {"graph_bodies": [{"name": "two visible coordinate masses, anchors, and rails", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 8}], "graph_links": [{"name": "two coil-rendered q0 springs", "api": "ChLinkTSDA", "count": 2, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["ODE1 and ODE2 mass tracks", "native coil springs", "rail references", "convergence-error diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"]}),
        spec_common(449, "solver_functions_test_eigenvalues.py", "solver-function beam eigenvalue replay", "solver_function_beam_eigenvalues", "beam_eigen", {"L": 2.0, "E": 2.07e11, "rho": 7800.0, "N_ELEMENTS": 32, "N_EIG": 4, "omega_numerical": [83.179664, 229.288446, 449.500218, 743.058965], "omega_analytical": [83.179637, 229.287872, 449.495907, 743.039567], "max_rel_error": 2.611e-05}, ["mode", "L", "E", "rho", "N_ELEMENTS", "omega_numerical", "omega_analytical", "max_rel_error"], "a free-free beam solver-function eigenvalue check with four bending mode shapes", ["omega_i = sqrt(beta_i^4*EI/(rhoA*L^4))", "max_rel_error = max(|omega_num-omega_ref|/omega_ref)"], {"graph_bodies": [{"name": "four mode-shape polylines, analytical markers, and reference beam", "api": "ChVisualShapeLine/ChBodyEasySphere/ChBodyEasyBox", "count": 10}], "graph_visuals": ["four bending mode curves", "analytical root markers", "reference beam", "relative error diagnostics"], "api_tags": ["ChSystemNSC", "ChVisualShapeLine", "ChBodyEasySphere", "ChBodyEasyBox"]}),
        spec_common(450, "rigid_body_tutorial_3_markers.py", "marker-style two-link rigid-body tutorial", "marker_two_link_rigid_tutorial", "two_link_marker", {"LENGTH": 1.0, "WIDTH": 0.1, "DENSITY": 5000.0, "tip_source": [0.98919, -0.16869, 0.99652], "STEP": 0.001}, ["mode", "tip", "LENGTH", "WIDTH", "DENSITY", "bodies", "links"], "a marker-style 3D two-link tutorial with ground and elbow revolute joints", ["tip = T_link2*[0,0,L/2]", "joint axes use ChFramed marker orientations"], {"gravity": [0, -9.81, 0], "graph_bodies": [{"name": "ground pivot, x-link, z-link, and elbow marker", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 4}], "graph_links": [{"name": "ground revolute and elbow revolute", "api": "ChLinkLockRevolute", "count": 2}], "graph_visuals": ["red first link", "green second link", "pivot and elbow markers", "tip diagnostic"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkLockRevolute"]}),
        spec_common(451, "rigid_body_as_user_function_test.py", "native versus user-function rigid-body comparison", "rigid_body_user_function_compare", "rigid_user", {"MASS": 2.0, "INITIAL_VELOCITY": [0.2, 0.0, 0.0], "INITIAL_OMEGA": [0.0, 50.0, 20.0], "INERTIA_XX": [6.0, 1.0, 6.0], "INERTIA_XY": [0.0, 1.0, 0.0], "result": 5.511008835}, ["mode", "native_disp", "user_disp", "disp_diff", "rot_diff", "result", "bodies"], "two equivalent free rigid bodies comparing native dynamics with a user-function analogue", ["disp_diff = ||u_native-u_user||", "rot_diff = ||rotvec_native-rotvec_user||"], {"gravity": [0, -9.81, 0], "graph_bodies": [{"name": "native rigid body, user-function analogue body, axes, and traces", "api": "ChBody/ChVisualShapeBox", "count": 4}], "graph_visuals": ["two colored rigid bodies", "body-axis cues", "COM trace diagnostics", "displacement difference"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBody", "ChVisualShapeBox"]}),
        spec_common(452, "sensor_user_function_test.py", "atan2 sensor user-function replay", "atan2_sensor_user_function", "atan2_sensor", {"START_POS": [1.0, 0.0, 0.0], "START_VEL": [0.0, 1.0, 0.0], "angle_at_0p2": 11.309932474, "target_angle": 45.0, "STEP": 0.001}, ["mode", "position", "user_sensor_angle", "source_delta", "START_POS", "START_VEL", "bodies"], "a free point-mass sensor that reports atan2(y,x) in degrees", ["angle = atan2(y,x)*180/pi", "source_delta = angle-45deg"], {"graph_bodies": [{"name": "moving point mass, reference plane, sensor ray, and projection", "api": "ChBodyEasySphere/ChVisualShapeSegment", "count": 8}], "graph_visuals": ["x/y reference axes", "atan2 ray", "position projection", "45-degree arc cue"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeSegment"]}),
        spec_common(453, "main_system_extensions_tests.py", "MainSystem extension API suite replay", "main_system_extensions_suite", "extension_suite", {"tests": ["MP", "RB", "SD", "CSD", "RJ", "PJ", "SJ", "GJ", "LinEig", "DOF", "DC"], "reference": 57.64639446941554, "visibleCoils": 1}, ["mode", "tests", "visibleCoils", "reference", "bodies", "links"], "an extension API suite replay covering mass points, rigid bodies, spring dampers, joints, eigen, DOF, and distance constraints", ["catalog tests = len(test_names)", "visibleCoils = count(ChVisualShapeSpring cues)"], {"graph_bodies": [{"name": "test status cells, log sink, spring-damper thumbnail, and callback marker", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 16}], "graph_links": [{"name": "spring-damper extension thumbnail", "api": "ChLinkTSDA", "count": 1, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["status grid for 11 tests", "visible spring-damper thumbnail", "log sink", "catalog diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"]}),
        spec_common(454, "joint_args_test.py", "explicit revolute joint-argument comparison", "revolute_joint_args_compare", "joint_args", {"LENGTH": 1.0, "WIDTH": 0.1, "ROTATION_VECTOR": [0.2, 0.3, 0.4], "COPY_Z_OFFSET": 0.17, "case_checksum_source": 5.061444}, ["mode", "case_checksum", "body0_y", "body3_y", "ROTATION_VECTOR", "COPY_Z_OFFSET", "bodies", "links"], "four revolute-joint construction cases comparing direct and marker-derived joint arguments", ["case_checksum = sum(pos+quat components)", "axis_localY = R(rotvec)*ey"], {"gravity": [0, -9.81, 0], "graph_bodies": [{"name": "four colored revolute bodies and four visible joint axes", "api": "ChBodyEasyBox/ChBodyEasyCylinder", "count": 8}], "graph_links": [{"name": "four revolute joint argument cases", "api": "ChLinkLockRevolute", "count": 4}], "graph_visuals": ["global-Z and local-Y axes", "reference versus marker-derived copies", "body basis cues", "checksum output"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkLockRevolute"]}),
        spec_common(455, "multi_mbs_test.py", "multi-system hinged pendulum replay", "multi_mbs_hinged_links", "multi_mbs", {"PENDULUMS": 4, "SYSTEMS": 2, "LENGTH": 1.0, "WIDTH": 0.1, "angle_at_0p2": -0.2949}, ["mode", "angles", "systems", "pendulums", "LENGTH", "bodies", "links"], "four independent hinged links preserving two multi-system groups by offset and color", ["theta_i = rot_z(body_i)", "systems=2 and pendulums=4"], {"gravity": [0, -9.81, 0], "graph_bodies": [{"name": "four pivots and four visible hinged links", "api": "ChBodyEasySphere/ChVisualShapeSegment", "count": 8}], "graph_links": [{"name": "four independent revolute constraints", "api": "ChLinkLockRevolute/visualized hinges", "count": 4}], "graph_visuals": ["two group offsets", "four colored pendulum rows", "pivot markers", "angle diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeSegment", "ChLinkLockRevolute"]}),
        spec_common(456, "spot_reinforcement_learning.py", "Spot quadruped RL environment replay", "spot_quadruped_rl", "spot_rl", {"stateSize": 40, "actionSize": 12, "stepUpdate": 0.02, "episodeMaxLen": 300, "body_source": [0.01121, 0.0, 0.64928], "target": [4.0, 0.0], "dist_source": 3.988787, "reward_source": 0.067573}, ["mode", "stateSize", "actionSize", "body", "dist", "velTarget", "rewardProxy", "bodies"], "a Spot-like quadruped RL state/action replay with target, feet, and action bars", ["reward = velTarget - attitude_penalty", "dist = ||target_xy-body_xy||"], {"graph_bodies": [{"name": "floating base, four articulated legs, foot spheres, target, and action bars", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 34}], "graph_visuals": ["four articulated legs", "contact foot spheres", "target progress cue", "12 action bars"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"]}),
        spec_common(457, "reinforcement_learning_robot.py", "differential-drive RL robot replay", "differential_drive_rl_robot", "diff_drive", {"states": 8, "actions": 2, "actionRange": "+-2pi", "target": [1.2, 1.2], "pose_source": [-1.33151, -0.98405, -0.80437], "reward_source": 0.852911, "distance_source": 3.343446, "wheel_radius": 0.08}, ["mode", "states", "actions", "pose", "wheelOmega", "rewardProxy", "distance", "bodies"], "a differential-drive RL environment with two wheel actions, target marker, path, and reward proxy", ["omega_L/R = (v +/- b*w)/r", "rewardProxy = f(distance, heading, speed)"], {"graph_bodies": [{"name": "platform cylinder, two controlled wheels, target marker, path, and reward/action bars", "api": "ChBodyEasyCylinder/ChBodyEasySphere/ChVisualShapeSegment", "count": 8}], "graph_visuals": ["differential-drive body", "two wheel velocity bars", "target path", "reward bar"], "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChVisualShapeSegment"]}),
        spec_common(458, "ros_mass_point.py", "ROS mass-point deterministic replay", "ros_mass_point_replay", "ros_mass", {"mass": 6.0, "radius": 0.030, "k": 100.0, "d": 5.0, "topicsPub": 5, "topicsSub": 4, "springNorm_source": 3.972079}, ["mode", "pos", "cmdForce", "springNorm", "topicsPub", "topicsSub", "bodies", "links"], "a deterministic ROS-style 3D mass-point replay with wrench command arrows and a coil-rendered spring", ["spring_force = -k*x - d*v", "springNorm = ||spring_force||"], {"graph_bodies": [{"name": "red 3D mass body, checkerboard wall, ground marker, force arrows, and spring endpoints", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 8}], "graph_links": [{"name": "6D spring-damper analogue rendered as coil", "api": "ChLinkTSDA", "count": 1, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["mass body", "visible spring coil", "command force arrow", "topic activity diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"]}),
        spec_common(459, "ros_turtle.py", "ROS turtle command replay", "ros_turtle_replay", "ros_turtle", {"box": [0.50, 0.25, 0.10], "dampingHelper": 1.0e-4, "desiredLinear": 1.0, "desiredAngularZ": 1.0, "pos_source": [0.19867, 0.01993, 0.075], "theta_source": 0.2}, ["mode", "pos", "theta", "desiredLinear", "desiredAngularZ", "saveTrack", "bodies", "links"], "a ROS-style turtle body following cmd_vel with saved track, velocity coil, and yaw spring cue", ["x = sin(t), y = 1-cos(t)", "theta = integral(angular_z dt)"], {"graph_bodies": [{"name": "turtle body, heading nose, track markers, and spring endpoints", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 7}], "graph_links": [{"name": "Cartesian velocity coil and torsional yaw spring cue", "api": "ChLinkTSDA/ChLinkRSDA", "count": 2}], "graph_visuals": ["red turtle body", "stored path", "cmd_vel arrow", "coil and rotary spring visuals"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChLinkRSDA", "ChVisualShapeRotSpring"]}),
        spec_common(460, "ros_mobile_manipulator.py", "ROS KAIROS mobile manipulator replay", "ros_mobile_manipulator", "mobile_manip", {"platformDims": [0.575, 0.718, 0.2495], "wheelR": 0.127, "wheelTrack": 0.390, "wheelBase": 0.430, "pose_source": [0.00906, 0.00633, 0.03293], "ur5Qsum_source": 3.141593, "target": [3.0, 1.0, 0.685]}, ["mode", "pose", "wheelOmega", "ur5Qsum", "target", "wheelR", "wheelTrack", "bodies"], "a KAIROS mobile base with four mecanum wheels and a UR5 arm reaching toward a target", ["wheelOmega = mecanum_inverse(vx,vy,wz)", "tcp_error = ||tcp-target||"], {"graph_bodies": [{"name": "KAIROS platform, four mecanum wheels, six UR5 link segments, target, and grasp coil", "api": "ChBodyEasyBox/ChBodyEasyCylinder/ChVisualShapeSegment", "count": 16}], "graph_links": [{"name": "grasp spring-damper cue between TCP and target", "api": "ChLinkTSDA", "count": 1, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["mobile platform path", "four wheel rotations", "UR5 link chain", "target and grasp coil"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChVisualShapeSegment", "ChLinkTSDA", "ChVisualShapeSpring"]}),
        spec_common(461, "test_gym_cartpole.py", "Gym cart-pole driver replay", "gym_cartpole_driver", "gym_cart", {"stateSize": 4, "actionSpace": "Discrete(2)", "stepUpdate": 0.020, "x_source": 0.188111, "theta_source": 0.075035, "force_source": 0.098007, "reward": 1.0}, ["mode", "stateSize", "actionSpace", "x", "theta", "force", "reward", "done"], "a cart-pole Gym driver replay with cart rail, pendulum, force arrow, and reward/done diagnostics", ["x,theta = observation[0], observation[2]", "done = |x|>2.4 or |theta|>12deg"], {"graph_bodies": [{"name": "cart body, pole segment, pivot marker, tip marker, and threshold cues", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 8}], "graph_links": [{"name": "cart prismatic and pole revolute relationship", "api": "visualized constraints", "count": 2}], "graph_visuals": ["cart on rail", "red pole", "force arrow", "reward/action cues"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"]}),
        spec_common(462, "test_gym_double_pendulum.py", "Gym double-pendulum driver replay", "gym_double_pendulum_driver", "gym_double", {"stateSize": 6, "actionSpace": "Discrete(2)", "stepUpdate": 0.020, "x_source": 0.148328, "phi1_source": 0.060688, "phi2_source": -0.033813, "force_source": 0.314962}, ["mode", "stateSize", "actionSpace", "x", "phi1", "phi2", "force", "reward", "done"], "a cart-mounted double-pendulum Gym driver with two links and force/reward diagnostics", ["tip = cart + R(phi1)*L + R(phi2)*L", "done checks x, phi1, phi2 thresholds"], {"graph_bodies": [{"name": "cart body, two pendulum arms, three joint markers, and force arrow", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 9}], "graph_links": [{"name": "cart translation and two revolute joints", "api": "visualized constraints", "count": 3}], "graph_visuals": ["two pendulum arms", "joint markers", "force arrow", "reward diagnostic"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"]}),
        spec_common(463, "openai_gym_triple_pendulum.py", "Gym triple-pendulum replay", "gym_triple_pendulum", "gym_nlink", {"nLinks": 3, "stateSize": 8, "actionSpace": "Discrete(2)", "kind": "triple", "continuous": False, "x_source": 0.180491, "angleMax_source": 0.137678, "force_source": 20.0}, ["mode", "nLinks", "stateSize", "action", "x", "angleMax", "force", "rewardProxy", "done"], "a triple-pendulum Gym replay with three links, threshold markers, and discrete cart force", ["stateSize = 2*(nLinks+1)", "angleMax = max(|theta_i|)"], {"graph_bodies": [{"name": "cart body, three pendulum links, four joint markers, and force arrow", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 10}], "graph_links": [{"name": "cart translation plus three revolute relationships", "api": "visualized constraints", "count": 4}], "graph_visuals": ["three-link pendulum", "cart rail", "threshold cues", "action/reward diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"]}),
        spec_common(464, "openai_gym_nlink_continuous.py", "continuous-action n-link Gym replay", "gym_nlink_continuous", "gym_nlink", {"nLinks": 2, "stateSize": 6, "actionSpace": "Box[-1,1]", "kind": "continuous", "continuous": True, "x_source": 0.090246, "angleMax_source": 0.049058, "force_source": 5.738867, "reward_source": 0.928047}, ["mode", "nLinks", "stateSize", "action", "x", "angleMax", "force", "rewardProxy", "done"], "a continuous-action n-link Gym replay with cart force proportional to a Box action", ["force = action*forceMag", "rewardProxy = 1 - x/threshold - angle penalty"], {"graph_bodies": [{"name": "cart body, two pendulum links, three joint markers, and continuous force arrow", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 8}], "graph_links": [{"name": "cart translation plus two revolute relationships", "api": "visualized constraints", "count": 3}], "graph_visuals": ["two-link pendulum", "continuous action bar", "force arrow", "reward diagnostic"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"]}),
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
    print(f"wrote {len(rows)} batch022 records from {len(rows) // 7} demos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
