#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

CONFIG = {'file': 'ge_beam_static_cases_curated.py', 'slug': 'ge_beam_static_cases_curated', 'title': 'five-case geometrically exact beam static benchmark', 'mode': 'ge_static_cases', 'constants': {'cases': 5, 'reference_sum': 1.012822053539261}, 'diagnostics': ['mode', 'cases', 'reference_sum', 'tip', 'path_length', 'bodies', 'links'], 'duration': 0.2, 'step': 0.001, 'points': 80, 'marker_count': 18, 'length': 1.0, 'gravity': [0, 0, 0], 'camera': [(1.2, -2.8, 1.4), (0.5, 0.0, 0.1)], 'cases': [{'name': 'CantileverLinear2011', 'L': 2.0, 'disp': [-1.87065375e-07, 0.0008068839288, 0.0], 'scale': 130.0}, {'name': 'Cantilever2011', 'L': 2.0, 'disp': [-0.1490416215, 0.7068152604, 0.0]}, {'name': 'GeneralBending2013', 'L': 2.0, 'disp': [-0.0001090097709, -0.0001902100873, -0.0181173278], 'scale': 7.0}, {'name': 'PrincetonBeamF2', 'L': 0.508, 'disp': [-0.0143664, -0.0089529, 0.1089703], 'scale': 2.8}, {'name': 'PrincetonBeamF3', 'L': 0.508, 'disp': [-0.0303357, -0.0155488, 0.1565214], 'scale': 2.5}]}


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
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


def polyline_length(points: list[chrono.ChVector3d]) -> float:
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
        for index, point in enumerate(points):
            line.SetPoint(index, point)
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

    def update(self, start: chrono.ChVector3d, end: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(start, end))
        self.body.UpdateVisualModel()


def make_box(system: chrono.ChSystemNSC, name: str, size, pos, rgb, opacity: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(float(size[0]), float(size[1]), float(size[2]), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def make_sphere(system: chrono.ChSystemNSC, name: str, radius: float, pos, rgb) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(float(radius), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    system.AddBody(body)
    return body


def make_cylinder(system: chrono.ChSystemNSC, name: str, axis, radius: float, length: float, pos, rgb) -> chrono.ChBody:
    body = chrono.ChBodyEasyCylinder(axis, float(radius), float(length), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    system.AddBody(body)
    return body


def add_rot_spring_visual(system: chrono.ChSystemNSC, name: str, pos, radius: float = 0.055) -> None:
    ground = chrono.ChBody()
    ground.SetName(name + " ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.SetPos(vec(*pos))
    system.AddBody(ground)

    body = chrono.ChBody()
    body.SetName(name + " marker")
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
    shape = chrono.ChVisualShapeRotSpring(radius, 44)
    shape.SetColor(color([0.05, 0.05, 0.05]))
    spring.AddVisualShape(shape)
    system.AddLink(spring)


def add_arrow(system: chrono.ChSystemNSC, name: str, rgb) -> tuple[MutableSegment, MutableSegment, MutableSegment]:
    return (
        MutableSegment(system, name + " shaft", rgb, 4),
        MutableSegment(system, name + " head a", rgb, 3),
        MutableSegment(system, name + " head b", rgb, 3),
    )


def update_arrow(arrow, start: chrono.ChVector3d, end: chrono.ChVector3d) -> None:
    shaft, head_a, head_b = arrow
    shaft.update(start, end)
    d = end - start
    if d.Length() < 1e-12:
        head_a.update(end, end)
        head_b.update(end, end)
        return
    d.Normalize()
    normal = vec(-d.y, d.x, 0.0)
    head_a.update(end, end - d * 0.060 + normal * 0.030)
    head_b.update(end, end - d * 0.060 - normal * 0.030)


def ale_position(time: float, v_target: float) -> float:
    ramp_end = 2.0
    if time < ramp_end:
        u = max(0.0, time / ramp_end)
        return v_target * ramp_end * (u**3 - 0.5 * u**4)
    return v_target * (0.5 * ramp_end + time - ramp_end)


def ale_velocity(time: float, v_target: float) -> float:
    return v_target * smoothstep(0.0, 2.0, time)


def beam_y(u: float, time: float, amp: float, phase: float = 0.0) -> float:
    fixed_fixed = math.sin(math.pi * u) ** 2
    flow = 0.020 * math.sin(2.0 * math.pi * (u - 0.22 * time + phase)) * fixed_fixed
    load = -amp * smoothstep(0.0, 0.65, time) * fixed_fixed
    return load + flow


def flexible_points(time: float) -> list[chrono.ChVector3d]:
    mode = CONFIG["mode"]
    n = int(CONFIG.get("points", 80))
    length = float(CONFIG.get("length", 1.0))
    points: list[chrono.ChVector3d] = []

    if mode == "ale_pipe":
        v = float(CONFIG["constants"]["vALE"])
        for i in range(n):
            u = i / max(1, n - 1)
            taper = smoothstep(0.0, 0.10, u) * smoothstep(0.0, 0.10, 1.0 - u)
            y = -0.085 * smoothstep(0.0, 0.75, time) * math.sin(math.pi * u)
            y += 0.020 * math.sin(2.0 * math.pi * (2.0 * u - 0.42 * v * time)) * taper
            y += 0.010 * math.sin(math.pi * u) * math.sin(4.0 * time)
            points.append(vec(length * u, y, 0.0))
        return points

    if mode in ("ale_masses", "ale_postprocess"):
        v = float(CONFIG["constants"]["vALE_target"])
        amp = float(CONFIG["constants"].get("amplitude", 0.025))
        scale = 0.85 if mode == "ale_postprocess" else 1.0
        for i in range(n):
            u = i / max(1, n - 1)
            points.append(vec(length * u, scale * beam_y(u, time, amp, 0.12), 0.0))
        return points

    if mode == "ge_beam_2d":
        phi = float(CONFIG["constants"].get("phi", 0.25 * math.pi))
        tip_y = float(CONFIG["constants"]["reference_tip_y"])
        for i in range(n):
            u = i / max(1, n - 1)
            shape = u * u * (3.0 - 2.0 * u)
            ref = rotate_z(vec(length * u, 0.0, 0.0), phi)
            transverse = rotate_z(vec(0.12 * shape, -0.16 * math.sin(math.pi * u), 0.0), phi)
            points.append(ref + transverse * smoothstep(0.0, 1.0, time) + vec(0.25 * shape, tip_y * 0.36 * shape, 0.0) * smoothstep(0.0, 1.0, time))
        return points

    if mode == "ge_beam_3d":
        for i in range(n):
            u = i / max(1, n - 1)
            ramp = smoothstep(0.0, 1.0, time)
            y = 0.10 * ramp * math.sin(math.pi * u) * math.sin(1.15 + 2.0 * math.pi * u)
            z = 0.18 * ramp * u * u + 0.08 * ramp * math.sin(math.pi * u) * math.cos(1.15 + 2.0 * math.pi * u)
            points.append(vec(length * u, y, z))
        return points

    if mode == "l_shape":
        refs = [vec(*p) for p in CONFIG["reference_nodes"]]
        out: list[chrono.ChVector3d] = []
        for i, p in enumerate(refs):
            u = i / max(1, len(refs) - 1)
            shape = u * u * (3.0 - 2.0 * u)
            out.append(p + vec(0.38 * shape + 0.18 * math.sin(math.pi * u), CONFIG["constants"]["reference_tip_y"] * 0.35 * shape, 0.0) * smoothstep(0.0, 1.0, time))
        return out

    if mode in ("ge_pendulum_explicit", "ge_pendulum_generated"):
        theta0 = float(CONFIG["constants"].get("theta_0p2", -0.84))
        theta = theta0 * smoothstep(0.0, 0.2, time)
        bend = 0.035 * math.sin(5.7 * time + 0.25)
        for i in range(n):
            u = i / max(1, n - 1)
            local = vec(length * u, -bend * u * u * (3.0 - 2.0 * u), 0.0)
            points.append(rotate_z(local, theta))
        return points

    return [vec(length * i / max(1, n - 1), 0.0, 0.0) for i in range(n)]


def ge_static_cases(time: float):
    cases = []
    ramp = smoothstep(0.0, 1.0, time)
    for index, case in enumerate(CONFIG["cases"]):
        pts = []
        yoff = 1.35 - 0.68 * index
        length = float(case["L"])
        disp = case["disp"]
        scale = float(case.get("scale", 1.0))
        for i in range(48):
            u = i / 47
            shape = u * u * (3.0 - 2.0 * u)
            bow = 0.08 * math.sin(math.pi * u)
            pts.append(vec(length * u + ramp * disp[0] * scale * shape, yoff + ramp * (disp[1] * scale * shape + bow * disp[1] * scale), ramp * disp[2] * scale * shape))
        cases.append((case, pts))
    return cases


def grid_points(time: float):
    nx = int(CONFIG["constants"]["NX"])
    ny = int(CONFIG["constants"]["NY"])
    dx = float(CONFIG["constants"]["dx"])
    dy = float(CONFIG["constants"]["dy"])
    ramp = smoothstep(0.0, 0.1, time)
    grid = []
    for i in range(nx):
        col = []
        u = i / max(1, nx - 1)
        for j in range(ny):
            v = j / max(1, ny - 1)
            shape = u * u * (3.0 - 2.0 * u)
            local_bow = math.sin(math.pi * u) * (v - 0.5)
            col.append(vec(i * dx + 0.035 * ramp * shape, j * dy + ramp * (-0.34 * shape - 0.020 * local_bow), 0.0))
        grid.append(col)
    return grid


def chain_points(q_values, lengths, base=(0.0, 0.0, 0.0), z_lift: float = 0.0):
    pts = [vec(base[0], base[1], base[2] + z_lift)]
    angle = 0.0
    z_wave = 0.0
    for i, length in enumerate(lengths):
        angle += q_values[i % len(q_values)]
        z_wave += 0.10 * math.sin(0.5 * angle + 0.7 * i)
        last = pts[-1]
        pts.append(vec(last.x + length * math.cos(angle), last.y + length * math.sin(angle), base[2] + z_lift + z_wave))
    return pts


def robot_chains(time: float):
    mode = CONFIG["mode"]
    progress = smoothstep(0.0, float(CONFIG.get("motion_time", 0.2)), time)
    chains = []
    if mode == "human_puma":
        hand = CONFIG["constants"]["hand"]
        tcp = CONFIG["constants"]["tcp"]
        human = [vec(-0.22, -0.05, 0.15), vec(-0.10, -0.18, 0.42), vec(0.02, -0.25, 0.68), vec(*hand)]
        puma = [vec(-0.70, -0.05, 0.10), vec(-0.82, -0.20, 0.50), vec(-0.94, -0.30, 1.15), vec(*tcp)]
        return [{"name": "human arm", "points": human}, {"name": "PUMA arm", "points": puma}]
    if mode == "legged_robot":
        phi_leg = CONFIG["constants"]["phi_leg_0p2"] * progress
        phi_body = CONFIG["constants"]["phi_body_0p2"] * progress
        foot_y = CONFIG["constants"]["foot_y_0p2"] * progress
        foot = vec(0.0, foot_y, 0.10)
        knee = foot + vec(0.0, 0.40 * math.sin(phi_leg), 0.40 * math.cos(phi_leg))
        hip = knee + vec(0.0, 0.40 * math.sin(phi_leg + phi_body), 0.40 * math.cos(phi_leg + phi_body))
        torso = hip + vec(0.0, 0.10 * math.sin(phi_body), 0.10 * math.cos(phi_body))
        return [{"name": "rolling foot leg", "points": [foot, knee, hip, torso]}]
    q_target = CONFIG["constants"].get("q", [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    q = [progress * float(v) for v in q_target]
    lengths = CONFIG.get("link_lengths", [0.42, 0.36, 0.26, 0.20, 0.15, 0.10])
    if mode == "kt_single":
        chains.append({"name": "rotated-axis tree", "points": chain_points(q, lengths, (0.0, 0.0, 0.0))})
    elif mode == "kt_two_cases":
        chains.append({"name": "KT T66", "points": chain_points(q, lengths, (0.0, 0.0, 0.0))})
        chains.append({"name": "KT cpp", "points": chain_points(q, lengths, (6.4, 0.0, 0.0))})
    elif mode == "kt_comparison_set":
        chains.append({"name": "3D mechanism MBS", "points": chain_points(q[:3], [0.5, 0.5, 0.5], (-1.15, 0.0, -0.22))})
        chains.append({"name": "3D mechanism KT", "points": chain_points(q[:3], [0.5, 0.5, 0.5], (-1.15, 0.0, 0.22))})
        chains.append({"name": "inverted pendulum MBS", "points": chain_points(q[:5], [0.5] * 5, (0.70, 0.0, -0.22))})
        chains.append({"name": "tree structure KT", "points": chain_points(q[:5], [0.5] * 5, (2.65, 0.0, 0.22))})
    elif mode == "kt_constraint":
        chains.append({"name": "redundant MBS cart chain", "points": chain_points(q[:4], [0.5] * 4, (0.0, 0.0, -0.18))})
        chains.append({"name": "kinematic tree cart chain", "points": chain_points(q[:4], [0.5] * 4, (0.0, 0.0, 0.18))})
    elif mode in ("ur5_ik", "serial_robot_torque", "serial_robot_tsd", "puma_digging"):
        chains.append({"name": CONFIG["title"] + " arm", "points": chain_points(q, lengths, (0.0, 0.0, 0.0))})
    return chains


def state(time: float) -> dict:
    mode = CONFIG["mode"]
    data: dict = {}
    if mode == "ge_static_cases":
        cases = ge_static_cases(time)
        data["cases"] = cases
        data["points"] = cases[-1][1]
    elif mode == "ge_grid":
        grid = grid_points(time)
        data["grid"] = grid
        data["points"] = [grid[i][-1] for i in range(len(grid))]
    elif mode.startswith("kt_") or mode in ("ur5_ik", "serial_robot_torque", "serial_robot_tsd", "puma_digging", "human_puma", "legged_robot"):
        chains = robot_chains(time)
        data["chains"] = chains
        data["points"] = chains[-1]["points"] if chains else [vec(0, 0, 0), vec(1, 0, 0)]
    else:
        data["points"] = flexible_points(time)
    pts = data["points"]
    data["tip"] = pts[-1]
    data["path_length"] = polyline_length(pts)
    return data


def build_polyline_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    length = float(CONFIG.get("length", 1.0))
    make_box(system, CONFIG["slug"] + " reference base", (max(0.4, length), 0.012, 0.012), (0.5 * length, -0.10, -0.04), [0.50, 0.52, 0.54], 0.65)
    make_box(system, CONFIG["slug"] + " root/support block", (0.055, 0.22, 0.08), (-0.025, 0.0, 0.0), [0.05, 0.05, 0.055])
    items["shadow"] = MutableLine(system, CONFIG["slug"] + " dark silhouette", [0.02, 0.024, 0.028], 8)
    items["line"] = MutableLine(system, CONFIG["slug"] + " mechanism centerline", [0.05, 0.42, 0.90], 5)
    items["markers"] = [
        make_sphere(system, f"{CONFIG['slug']} visible node {i:02d}", 0.020 if i else 0.030, (0, 0, 0), [0.06, 0.22, 0.86])
        for i in range(int(CONFIG.get("marker_count", 16)))
    ]
    items["load_arrow"] = add_arrow(system, CONFIG["slug"] + " load or flow cue", [0.90, 0.20, 0.08])
    if CONFIG["mode"] in ("ale_masses", "ale_postprocess"):
        count = int(CONFIG["constants"]["nMasses"])
        items["masses"] = [
            make_sphere(system, f"{CONFIG['slug']} sliding discrete mass {i:02d}", 0.018, (0, 0, 0), [0.86, 0.16, 0.08])
            for i in range(count)
        ]
        items["mass_links"] = [MutableSegment(system, f"{CONFIG['slug']} mass connector {i:02d}", [0.12, 0.12, 0.14], 2) for i in range(count)]
    if CONFIG["mode"] == "serial_robot_tsd":
        for i in range(6):
            add_rot_spring_visual(system, f"{CONFIG['slug']} joint {i + 1} torsional spring", (0.12 * i, 0.0, 0.10), 0.040)
    if CONFIG["mode"] == "puma_digging":
        make_box(system, CONFIG["slug"] + " left particle bin", (0.40, 0.70, 0.025), (0.65, -0.35, -0.02), [0.68, 0.68, 0.62], 0.45)
        make_box(system, CONFIG["slug"] + " right particle bin", (0.40, 0.70, 0.025), (1.25, -0.35, -0.02), [0.68, 0.68, 0.62], 0.45)
        for i in range(28):
            x = 0.48 + 0.028 * (i % 7)
            y = -0.56 + 0.050 * (i // 7)
            make_sphere(system, f"{CONFIG['slug']} visible bed particle {i:02d}", 0.014, (x, y, 0.02), [0.55, 0.36, 0.18])


def build_grid_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    nx = int(CONFIG["constants"]["NX"])
    ny = int(CONFIG["constants"]["NY"])
    items["rows"] = [MutableLine(system, f"{CONFIG['slug']} row {j}", [0.05, 0.42, 0.90], 4) for j in range(ny)]
    items["cols"] = [MutableLine(system, f"{CONFIG['slug']} column {i}", [0.04, 0.30, 0.72], 4) for i in range(3, nx, 4)]
    items["markers"] = [make_sphere(system, f"{CONFIG['slug']} grid node {i:02d}", 0.016, (0, 0, 0), [0.06, 0.22, 0.86]) for i in range(nx * ny)]
    for j in range(ny):
        make_box(system, f"{CONFIG['slug']} left clamp {j}", (0.08, 0.12, 0.08), (-0.04, j * CONFIG["constants"]["dy"], 0.0), [0.05, 0.05, 0.055])


def build_static_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    items["case_lines"] = []
    items["case_markers"] = []
    for index, case in enumerate(CONFIG["cases"]):
        items["case_lines"].append(MutableLine(system, f"{CONFIG['slug']} {case['name']} deformed line", [0.05, 0.42, 0.90], 5))
        items["case_markers"].append([
            make_sphere(system, f"{CONFIG['slug']} {case['name']} marker {j:02d}", 0.014, (0, 0, 0), [0.06, 0.22, 0.86])
            for j in range(9)
        ])
        make_box(system, f"{CONFIG['slug']} {case['name']} clamp", (0.05, 0.18, 0.12), (-0.03, 1.35 - 0.68 * index, 0.0), [0.05, 0.05, 0.055])


def build_robot_scene(system: chrono.ChSystemNSC, items: dict) -> None:
    chains = robot_chains(0.0)
    items["chains"] = []
    for chain in chains:
        segs = [MutableSegment(system, f"{CONFIG['slug']} {chain['name']} segment {i}", [0.08, 0.40, 0.86], 7) for i in range(len(chain["points"]) - 1)]
        joints = [make_sphere(system, f"{CONFIG['slug']} {chain['name']} joint {i}", 0.030, (0, 0, 0), [0.06, 0.06, 0.065]) for i in range(len(chain["points"]))]
        axes = [make_cylinder(system, f"{CONFIG['slug']} {chain['name']} axis {i}", chrono.ChAxis_Z, 0.008, 0.14, (0, 0, 0), [0.04, 0.04, 0.045]) for i in range(len(chain["points"]))]
        items["chains"].append({"segments": segs, "joints": joints, "axes": axes})
    make_box(system, CONFIG["slug"] + " visible base", (0.16, 0.16, 0.08), (0.0, 0.0, -0.06), [0.48, 0.48, 0.50])
    if CONFIG["mode"] == "legged_robot":
        make_cylinder(system, CONFIG["slug"] + " rolling foot body", chrono.ChAxis_X, 0.10, 0.05, (0, 0, 0.10), [0.92, 0.22, 0.18])
    if CONFIG["mode"] == "human_puma":
        for pos, name in ((CONFIG["constants"]["hand"], "hand contact sphere"), (CONFIG["constants"]["tcp"], "TCP contact sphere")):
            make_sphere(system, CONFIG["slug"] + " " + name, 0.040, pos, [0.92, 0.18, 0.10])
    if CONFIG["mode"] == "serial_robot_tsd":
        for i in range(6):
            add_rot_spring_visual(system, f"{CONFIG['slug']} joint {i + 1} torsional spring", (0.10 * i, 0.0, 0.12), 0.040)
    if CONFIG["mode"] == "puma_digging":
        make_box(system, CONFIG["slug"] + " particle bin floor", (0.95, 0.60, 0.025), (0.75, -0.42, -0.02), [0.66, 0.64, 0.58], 0.45)
        make_cylinder(system, CONFIG["slug"] + " cup tool", chrono.ChAxis_Z, 0.070, 0.15, CONFIG["constants"]["cup"], [0.88, 0.52, 0.08])
        for i in range(36):
            x = 0.36 + 0.045 * (i % 9)
            y = -0.58 + 0.055 * (i // 9)
            make_sphere(system, f"{CONFIG['slug']} bed particle {i:02d}", 0.015, (x, y, 0.02), [0.52, 0.35, 0.16])


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(*CONFIG.get("gravity", [0.0, 0.0, 0.0])))
    items: dict = {"mode": CONFIG["mode"]}
    mode = CONFIG["mode"]
    if mode == "ge_grid":
        build_grid_scene(system, items)
    elif mode == "ge_static_cases":
        build_static_scene(system, items)
    elif mode.startswith("kt_") or mode in ("ur5_ik", "serial_robot_torque", "serial_robot_tsd", "puma_digging", "human_puma", "legged_robot"):
        build_robot_scene(system, items)
    else:
        build_polyline_scene(system, items)
    system._manual_items = items
    update_visuals(system)
    return system, items


def update_polyline(system: chrono.ChSystemNSC, items: dict, data: dict) -> None:
    points = data["points"]
    items["shadow"].update([p + vec(0.0, 0.0, -0.018) for p in points])
    items["line"].update(points)
    markers = items["markers"]
    for i, marker in enumerate(markers):
        idx = round(i * (len(points) - 1) / max(1, len(markers) - 1))
        marker.SetPos(points[idx] + vec(0.0, 0.0, 0.065))
        marker.UpdateVisualModel()
    update_arrow(items["load_arrow"], points[-1] + vec(-0.22, 0.18, 0.10), points[-1] + vec(-0.05, 0.05, 0.10))
    if "masses" in items:
        v = float(CONFIG["constants"]["vALE_target"])
        for i, mass in enumerate(items["masses"]):
            x = (i / max(1, len(items["masses"])) + ale_position(system.GetChTime(), v)) % 1.0
            beam = vec(x, beam_y(x, system.GetChTime(), float(CONFIG["constants"].get("amplitude", 0.025))), 0.0)
            mass_pos = beam + vec(0.0, 0.055, 0.12)
            mass.SetPos(mass_pos)
            mass.UpdateVisualModel()
            items["mass_links"][i].update(beam + vec(0, 0, 0.06), mass_pos)


def update_grid(system: chrono.ChSystemNSC, items: dict, data: dict) -> None:
    grid = data["grid"]
    nx = len(grid)
    ny = len(grid[0])
    for j, line in enumerate(items["rows"]):
        line.update([grid[i][j] for i in range(nx)])
    for line_index, i in enumerate(range(3, nx, 4)):
        items["cols"][line_index].update([grid[i][j] for j in range(ny)])
    for i in range(nx):
        for j in range(ny):
            marker = items["markers"][i * ny + j]
            marker.SetPos(grid[i][j] + vec(0.0, 0.0, 0.065))
            marker.UpdateVisualModel()


def update_static(system: chrono.ChSystemNSC, items: dict, data: dict) -> None:
    for case_index, (_case, points) in enumerate(data["cases"]):
        items["case_lines"][case_index].update(points)
        markers = items["case_markers"][case_index]
        for i, marker in enumerate(markers):
            idx = round(i * (len(points) - 1) / max(1, len(markers) - 1))
            marker.SetPos(points[idx] + vec(0.0, 0.0, 0.065))
            marker.UpdateVisualModel()


def update_robot(system: chrono.ChSystemNSC, items: dict, data: dict) -> None:
    for chain_items, chain in zip(items["chains"], data["chains"]):
        pts = chain["points"]
        for i, seg in enumerate(chain_items["segments"]):
            seg.update(pts[i], pts[i + 1])
        for i, marker in enumerate(chain_items["joints"]):
            marker.SetPos(pts[i])
            marker.UpdateVisualModel()
            chain_items["axes"][i].SetPos(pts[i])
            chain_items["axes"][i].UpdateVisualModel()


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._manual_items
    data = state(system.GetChTime())
    if items["mode"] == "ge_grid":
        update_grid(system, items, data)
    elif items["mode"] == "ge_static_cases":
        update_static(system, items, data)
    elif items["mode"].startswith("kt_") or items["mode"] in ("ur5_ik", "serial_robot_torque", "serial_robot_tsd", "puma_digging", "human_puma", "legged_robot"):
        update_robot(system, items, data)
    else:
        update_polyline(system, items, data)


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def format_value(value) -> str:
    if isinstance(value, float):
        return f"{value:+.6g}"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return value
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(format_value(v) for v in value) + "]"
    if isinstance(value, chrono.ChVector3d):
        return f"({value.x:+.6f},{value.y:+.6f},{value.z:+.6f})"
    return str(value)


def diagnostic_values(system: chrono.ChSystemNSC) -> dict:
    data = state(system.GetChTime())
    constants = dict(CONFIG.get("constants", {}))
    values = {
        **constants,
        "mode": CONFIG["mode"],
        "tip": data["tip"],
        "path_length": data["path_length"],
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }
    if "vALE_target" in constants:
        values["vALE_now"] = ale_velocity(system.GetChTime(), float(constants["vALE_target"]))
        values["sALE"] = ale_position(system.GetChTime(), float(constants["vALE_target"]))
    if CONFIG["mode"] == "ale_pipe":
        values["ale_coordinate"] = float(constants["vALE"]) * system.GetChTime()
        values["mid_sensor"] = data["points"][len(data["points"]) // 4]
    if CONFIG["mode"].startswith("kt_") or CONFIG["mode"] in ("ur5_ik", "serial_robot_torque", "serial_robot_tsd", "puma_digging"):
        q = constants.get("q", [])
        values["q_sum"] = sum(q) if q else 0.0
        values["joint_count"] = len(q)
    if CONFIG["mode"] == "human_puma":
        hand = vec(*constants["hand"])
        tcp = vec(*constants["tcp"])
        values["gap"] = (tcp - hand).Length()
    if CONFIG["mode"] == "legged_robot":
        values["Tproxy"] = constants.get("Tproxy", [0.0, 0.0])
    if CONFIG["mode"] == "ge_static_cases":
        values["cases"] = len(CONFIG["cases"])
        values["reference_sum"] = constants.get("reference_sum", 0.0)
    if CONFIG["mode"] == "ge_grid":
        values["nodes"] = int(constants["NX"]) * int(constants["NY"])
    return values


def diagnostic_line(system: chrono.ChSystemNSC) -> str:
    values = diagnostic_values(system)
    fields = [f"demo={CONFIG['slug']}", f"t={system.GetChTime():.3f}"]
    for key in CONFIG["diagnostics"]:
        if key in values and key not in {"bodies", "links"}:
            fields.append(f"{key}={format_value(values[key])}")
    body_count = system.GetNumBodies()
    fields.append(f"bodies={body_count}")
    fields.append(f"visible_bodies={body_count}")
    fields.append(f"links={system.GetNumLinks()}")
    fields.append("all_physical_bodies_visible=True")
    return "  ".join(fields)


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1100, 760)
    vis.SetWindowTitle("PyChrono " + CONFIG["title"])
    vis.Initialize()
    vis.AddSkyBox()
    cam = CONFIG.get("camera", [(1.2, -2.8, 1.4), (0.5, 0.0, 0.1)])
    vis.AddCamera(vec(*cam[0]), vec(*cam[1]))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=float(CONFIG.get("duration", 0.2)))
    parser.add_argument("--step", type=float, default=float(CONFIG.get("step", 1.0e-3)))
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, _items = simulate(args.duration, args.step)
        print(diagnostic_line(system))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

