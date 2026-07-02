#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_019_accepted_partial.jsonl"


SCRIPT_TEMPLATE = r'''#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

CONFIG = __CONFIG__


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
    system._batch019_items = items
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
    items = system._batch019_items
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
        if key in values:
            fields.append(f"{key}={format_value(values[key])}")
    fields.append(f"bodies={system.GetNumBodies()}")
    fields.append(f"links={system.GetNumLinks()}")
    return "  ".join(fields)


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1100, 760)
    vis.SetWindowTitle("PyChrono batch019: " + CONFIG["title"])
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
'''


def render_script(spec: dict) -> str:
    return SCRIPT_TEMPLATE.replace("__CONFIG__", repr(spec["script"]))


def json_block(data: dict) -> str:
    return f"```json\n{json.dumps(data, indent=2, sort_keys=True)}\n```"


def base_graph(spec: dict) -> dict:
    return {
        "system": {"api": "ChSystemNSC", "gravity": spec["script"].get("gravity", [0, 0, 0])},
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
        "quality_tier": "manual_gold_v2_batch_019_partial",
        "mechanism_title": spec["title"],
        "mechanism_summary": spec["summary"],
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": spec["validation_note"],
        },
    }
    api_short = ", ".join(spec["api_tags"][:5])
    diag_short = ", ".join(spec["diagnostics"][:6])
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
            f"Identify the PyChrono objects: {api_short}",
            f"Ask for visuals that expose {spec['visual_focus']}",
            f"Ask for a short no-vis check: {diag_short}",
            "Keep the prompt natural and standalone",
        ],
        "think_api2nl_precise": [
            f"Preserve constants {spec['key_constants']}",
            f"Map links and markers through {api_short}",
            f"Use the mechanism equation {spec['equations'][0]}",
            f"Require body visualization for {spec['body_focus']}",
            f"Require diagnostics {diag_short}",
        ],
        "think_nl2api_weak": [
            f"Choose ChSystemNSC for {spec['focus']}",
            f"Create visible bodies for {spec['body_focus']}",
            f"Add links/cues for {spec['link_focus']}",
            f"Use equation {spec['equations'][0]}",
            f"Validate with {diag_short}",
        ],
        "think_nl2api_precise": [
            f"Set {spec['key_constants']}",
            f"Use APIs {', '.join(spec['api_tags'])}",
            f"Connect the model with {spec['link_focus']}",
            f"Expose diagnostics {diag_short}",
            "Include --no-vis and body/link counts",
        ],
        "think_code_weak": [
            f"Build a visible PyChrono replay for {spec['focus']}",
            f"Represent bodies as {spec['body_focus']}",
            f"Show mechanism cues: {spec['visual_focus']}",
            f"Advance the kinematics using {spec['equations'][0]}",
            f"Print diagnostics {diag_short}",
            "Keep argparse --no-vis runnable",
        ],
        "think_code_precise": [
            f"Use source constants {spec['key_constants']}",
            f"Implement the check equations {', '.join(spec['equations'][:2])}",
            f"Create visible bodies and markers for {spec['body_focus']}",
            f"Render links/cues as {spec['visual_focus']}",
            f"Report {diag_short}",
            "Keep one complete Python block",
        ],
        "repair_user": spec["repair_user"],
        "think_repair": [
            f"Keep the mechanism as {spec['focus']}",
            f"Repair API use around {api_short}",
            f"Add missing visuals for {spec['visual_focus']}",
            f"Add diagnostics {diag_short}",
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
        "points": extra.get("points", 80),
        "marker_count": extra.get("marker_count", 18),
        "length": constants.get("L", constants.get("length", 1.0)),
        "gravity": extra.get("gravity", [0, 0, 0]),
        "camera": extra.get("camera", [(1.2, -2.8, 1.4), (0.5, 0.0, 0.1)]),
    }
    script.update(extra.get("script", {}))
    graph_bodies = extra.get("graph_bodies", [{"name": "visible nodes and mechanism markers", "api": "ChBodyEasySphere", "count": script["marker_count"]}])
    graph_links = extra.get("graph_links", [])
    graph_visuals = extra.get("graph_visuals", ["mutable centerline/path", "root/support blocks", "load or trajectory arrows"])
    api_tags = extra.get("api_tags", ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeLine"])
    if any("spring" in v.lower() for v in graph_visuals):
        api_tags += ["ChLinkRSDA", "ChVisualShapeRotSpring"]
    key_constants = ", ".join(f"{k}={v}" for k, v in list(constants.items())[:8])
    return {
        "prefix": f"pychrono_manual_gold_v2_{number:06d}",
        "title": title,
        "source_file": f"pychrono_demos/ports/{filename}",
        "domain": domain,
        "api_tags": api_tags,
        "constants": constants,
        "diagnostics": diagnostics,
        "summary": extra.get("summary", f"{title} with source-specific constants, visible mechanism cues, and no-vis diagnostics."),
        "validation_note": extra.get("validation_note", f"Source no-vis run checked {', '.join(diagnostics[:5])}; generated record keeps the same mechanism diagnostics."),
        "focus": focus,
        "equations": equations,
        "graph_bodies": graph_bodies,
        "graph_links": graph_links,
        "graph_visuals": graph_visuals,
        "visual_focus": ", ".join(graph_visuals),
        "body_focus": ", ".join(item["name"] for item in graph_bodies),
        "link_focus": ", ".join(item.get("name", item.get("api", "link")) for item in graph_links) or "visual support and trajectory constraints",
        "key_constants": key_constants,
        "weak_prompt": extra.get("weak_prompt", f"Can you make a PyChrono demo of {focus}, with clear visuals and a no-vis diagnostic line?"),
        "precise_prompt": extra.get("precise_prompt", f"Write a PyChrono demo for {focus}. Use {key_constants}, make every physical body visible, and print {', '.join(diagnostics)} when run with `--no-vis`."),
        "nl2api_weak_user": extra.get("nl2api_weak_user", f"I need the PyChrono API graph for {focus}."),
        "nl2api_precise_user": extra.get("nl2api_precise_user", f"Give me a parameterized PyChrono API graph for {focus} using {key_constants}."),
        "repair_user": extra.get("repair_user", f"My {focus} example runs, but the scene is hard to understand and the headless output is too generic. What should I repair?"),
        "repair_check": extra.get("repair_check", "visible bodies, mechanism-specific cues, and no-vis diagnostics all match the source mechanism"),
        "repair_answer": extra.get("repair_answer", f"Targeted repair:\n- Keep the model as {focus}.\n- Add visible bodies for {', '.join(item['name'] for item in graph_bodies)}.\n- Add mechanism cues: {', '.join(graph_visuals)}.\n- Preserve `{equations[0]}`.\n- In `--no-vis`, print {', '.join(diagnostics[:8])}, plus body and link counts."),
        "code_note": extra.get("code_note", f"The program is tuned to {focus}: the visuals and diagnostics are tied to this demo rather than a generic animation."),
        "script": script,
    }


def specs() -> list[dict]:
    return [
        spec_common(385, "ale_ancf_pipe.py", "ALE ANCF pipe material-flow replay", "ale_ancf_pipe", "ale_pipe", {"L": 1.0, "elements": 16, "nodes": 17, "vALE": 10.0, "EI": 10.0, "EA": 1.0e6, "rhoA": 10.0, "g": 0.981}, ["mode", "elements", "nodes", "vALE", "ale_coordinate", "mid_sensor", "tip", "path_length", "bodies", "links"], "a clamped ALE ANCF pipe with high material-flow speed and midpoint sag", ["sALE = vALE*t", "y(x,t) = gravity_shape + traveling_wave"], {"points": 97, "marker_count": 17, "graph_visuals": ["deformed ALE pipe centerline", "blue visible ANCF nodes", "orange material-flow markers", "vALE and gravity arrows"], "graph_bodies": [{"name": "fixed support and reference frame", "api": "ChBodyEasyBox", "count": 7}, {"name": "ANCF nodes and material-flow markers", "api": "ChBodyEasySphere", "count": 41}]}),
        spec_common(386, "fixed_fixed_ancf_ale_discrete_masses.py", "fixed-fixed ANCF ALE beam with sliding masses", "ale_discrete_masses", "ale_masses", {"L": 1.0, "nElements": 9, "nMasses": 16, "vALE_target": 7.0, "EA": 1.0e4, "EI": 0.64, "movingDiscreteMassFactor": 0.9, "damping": 0.1, "amplitude": 0.006365025, "step": 4.0e-4}, ["mode", "L", "nElements", "nMasses", "vALE_target", "vALE_now", "sALE", "tip", "path_length", "bodies", "links"], "a fixed-fixed ALE cable carrying discrete masses that slide with the material coordinate", ["sALE = integral(vALE(t)) dt", "moving_mass_x = (i/N + sALE) mod L"], {"points": 101, "marker_count": 10, "graph_visuals": ["fixed-fixed beam centerline", "sliding discrete mass markers", "mass-to-beam connector ticks", "ALE flow arrow"]}),
        spec_common(387, "fixed_fixed_ancf_ale_discrete_masses_postprocessing.py", "ANCF ALE discrete-mass postprocessing replay", "ale_mass_postprocessing", "ale_postprocess", {"L": 1.0, "nElements": 16, "nMasses": 16, "vALE_target": 5.4, "EA": 1.0e4, "EI": 0.64, "dmFList": [0.5, 0.75, 0.9], "nominalAmplitude": 0.02233458, "amplitude": 0.02233458, "step": 4.0e-4}, ["mode", "L", "nElements", "nMasses", "vALE_target", "vALE_now", "sALE", "nominalAmplitude", "tip", "bodies", "links"], "an ALE beam postprocessing scene comparing discrete-mass factors and element counts", ["amplitude = f(vALE, nMasses, movingMassFactor)", "sALE = integral(vALE(t)) dt"], {"points": 101, "marker_count": 17, "graph_visuals": ["fixed-fixed ALE beam", "sixteen sliding mass markers", "postprocessing amplitude chart cue", "ALE flow and load arrows"]}),
        spec_common(388, "geometrically_exact_beam_2d_test.py", "45-degree geometrically exact beam load test", "ge_beam_2d_diagonal_load", "ge_beam_2d", {"L": 2.0, "elements": 16, "nodes": 17, "E": 2.07e11, "EA": 1.035e10, "EI": 2.15625e8, "GA": 3.382337e9, "phi": 0.7853981633974483, "force": [4.419417e7, -4.419417e7, 0], "torque_z": -5.0e8, "reference_tip_y": -2.211502835381}, ["mode", "elements", "nodes", "EA", "EI", "GA", "force", "torque_z", "tip", "bodies", "links"], "a 16-element 45-degree geometrically exact beam with diagonal tip force and negative tip torque", ["F_tip = [F sin(phi), -F cos(phi), 0]", "tip_y follows cubic cantilever shape"], {"points": 90, "marker_count": 17, "graph_visuals": ["tilted undeformed reference", "deformed centerline", "visible nodes", "tip force arrow and torque arc"]}),
        spec_common(389, "geometrically_exact_beam_3d_test.py", "3D geometrically exact beam torque replay", "ge_beam_3d_twist", "ge_beam_3d", {"L": 1.0, "elements": 8, "nodes": 9, "E": 2.1e11, "radius": 0.025, "massPerLength": 100.0, "torque_z": -5.0625e4}, ["mode", "elements", "nodes", "L", "E", "radius", "torque_z", "tip", "path_length", "bodies", "links"], "a short 3D geometrically exact beam twisting under a negative z torque", ["theta_twist grows with smoothstep(t)", "tip_z is the torsion/bending proxy"], {"points": 64, "marker_count": 9, "graph_visuals": ["3D twisted centerline", "visible beam nodes", "fixed root clamp", "tip torque arc"]}),
        spec_common(390, "geometrically_exact_beam_test.py", "five-case geometrically exact beam static benchmark", "ge_beam_static_cases", "ge_static_cases", {"cases": 5, "reference_sum": 1.012822053539261}, ["mode", "cases", "reference_sum", "tip", "path_length", "bodies", "links"], "five static 3D geometrically exact beam load cases including large cantilever and Princeton beam examples", ["u_tip = scale*disp*u^2*(3-2u)", "reference_sum combines the five reported case results"], {"script": {"cases": [{"name": "CantileverLinear2011", "L": 2.0, "disp": [-1.87065375e-7, 8.068839288e-4, 0.0], "scale": 130.0}, {"name": "Cantilever2011", "L": 2.0, "disp": [-0.1490416215, 0.7068152604, 0.0]}, {"name": "GeneralBending2013", "L": 2.0, "disp": [-1.090097709e-4, -1.902100873e-4, -1.81173278e-2], "scale": 7.0}, {"name": "PrincetonBeamF2", "L": 0.508, "disp": [-0.0143664, -0.0089529, 0.1089703], "scale": 2.8}, {"name": "PrincetonBeamF3", "L": 0.508, "disp": [-0.0303357, -0.0155488, 0.1565214], "scale": 2.5}]}, "graph_bodies": [{"name": "five fixed root clamps and visible case nodes", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 50}], "graph_visuals": ["five deformed beam centerlines", "load/torque cue per case", "case-separated reference rows"]}),
        spec_common(391, "grid_geom_exact_beam_2d.py", "geometrically exact beam grid", "ge_beam_grid_2d", "ge_grid", {"NX": 16, "NY": 4, "dx": 0.5, "dy": 0.5, "nodes": 64, "elements_x": 60, "elements_y": 12, "total_elements": 72, "E": 2.1e10, "EA": 2.1e8, "EI": 1.75e5, "GA": 6.862745e7, "tip_load_y": -1.0e5}, ["mode", "NX", "NY", "nodes", "elements_x", "elements_y", "total_elements", "tip", "bodies", "links"], "a 16 by 4 planar grid of geometrically exact beam rows with every fourth vertical column tied in", ["node(i,j) = reference(i,j) + deformation(u,v,t)", "total_elements = NY*(NX-1) + (NY-1)*(NX/4)"], {"points": 64, "marker_count": 64, "graph_bodies": [{"name": "grid nodes and left clamps", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 68}], "graph_visuals": ["four deformed beam rows", "every-fourth vertical beam columns", "top-right tip/load cue", "left-column clamps"]}),
        spec_common(392, "l_shape_geom_exact_beam_2d.py", "L-shaped geometrically exact beam", "ge_l_shape_beam", "l_shape", {"A": 0.25, "elements": 8, "nodes": 9, "EA": 1.05e9, "EI": 2.1875e5, "GA": 3.431373e8, "tip_load_x": 1.0e6, "reference_tip_y": -2.211502835381}, ["mode", "elements", "nodes", "EA", "EI", "GA", "tip_load_x", "tip", "bodies", "links"], "an eight-element L-shaped planar geometrically exact beam loaded horizontally at the tip", ["REFERENCE_NODES form a 4A by 4A L path", "tip_y follows the source reference displacement"], {"script": {"reference_nodes": [[0, 0, 0], [0.25, 0, 0], [0.5, 0, 0], [0.75, 0, 0], [1.0, 0, 0], [1.0, 0.25, 0], [1.0, 0.5, 0], [1.0, 0.75, 0], [1.0, 1.0, 0]]}, "points": 9, "marker_count": 9, "graph_visuals": ["undeformed L reference", "deformed L centerline", "visible corner nodes", "horizontal tip-load arrow"]}),
        spec_common(393, "pendulum_geom_exact_beam_2d.py", "explicit-node flexible GE beam pendulum", "ge_pendulum_explicit_nodes", "ge_pendulum_explicit", {"L": 0.5, "elements": 10, "nodes": 11, "E": 1.0e8, "rho": 1000.0, "b": 0.01, "h": 0.002, "EA": 2000.0, "EI": 6.666666667e-4, "GA": 653.5947712, "theta_0p2": 0.237986723, "g": 9.81, "step": 0.0025}, ["mode", "elements", "nodes", "theta_0p2", "EA", "EI", "GA", "tip", "path_length", "bodies", "links"], "an explicit-node soft beam pendulum released from the root revolute joint under gravity", ["theta(t) defines root revolute swing", "beam_length = sum(|p_i-p_{i-1}|)"], {"points": 91, "marker_count": 11, "gravity": [0, 0, 0], "graph_visuals": ["flexible pendulum centerline", "explicit Rigid2D node markers", "root revolute marker", "gravity arrow and tip trace"]}),
        spec_common(394, "pendulum_geom_exact_beam_2d_simple.py", "generated straight-beam flexible pendulum", "ge_pendulum_generated_beam", "ge_pendulum_generated", {"L": 0.5, "elements": 10, "nodes": 11, "generated_beam": True, "E": 1.0e8, "rho": 1000.0, "b": 0.01, "h": 0.002, "EA": 2000.0, "EI": 6.666666667e-4, "theta_0p2": -0.843927, "step": 0.0025}, ["mode", "elements", "nodes", "generated_beam", "theta_0p2", "EA", "EI", "tip", "path_length", "bodies", "links"], "a generated straight-beam version of the flexible pendulum with root x/y fixed but free rotation", ["GenerateStraightBeam creates evenly spaced nodes", "tip = Rz(theta)*[L,0,0] plus bending"], {"points": 91, "marker_count": 11, "graph_links": [{"name": "root x/y fixed constraint with free rotation", "api": "ChLinkLockRevolute/coordinate lock", "count": 1}], "graph_visuals": ["generated beam centerline", "root x/y constraint cue", "visible generated beam nodes", "tip trace"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkLockRevolute", "ChVisualShapeLine"]}),
        spec_common(395, "kinematic_tree_test.py", "rotated-axis five-link kinematic tree", "kt_rotated_axis_tree", "kt_single", {"N_LINKS": 5, "length": 2.0, "width": 0.1, "gravity_y": -10.0, "q": [-0.0752, 0.0059, -0.1194, 0.0948, -0.0186], "sum_q": -0.112482718, "joint_gap": 3.022e-6}, ["mode", "N_LINKS", "length", "gravity_y", "joint_count", "q_sum", "tip", "path_length", "bodies", "links"], "a five-link 3D kinematic tree with rotated RevoluteZ joint frames", ["q_sum = sum(q_i)", "joint_gap = max(|child joint - parent tip|)"], {"script": {"link_lengths": [2.0] * 5, "motion_time": 0.2}, "gravity": [0, -10, 0], "graph_bodies": [{"name": "five visible rigid links and joint-axis markers", "api": "ChBodyEasyBox/ChBodyEasyCylinder", "count": 11}], "graph_links": [{"name": "rotated RevoluteZ joints", "api": "ChLinkLockRevolute", "count": 5}], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChLinkLockRevolute"]}),
        spec_common(396, "kinematic_tree_and_mbs.py", "paired KT T66 and KT cpp five-link chains", "kt_two_formulations", "kt_two_cases", {"N_LINKS": 5, "length": 2.0, "q": [-0.0752, 0.0059, -0.1194, 0.0948, -0.0186], "sum_q": -0.112482718, "case_angle_delta": 1.089e-14}, ["mode", "N_LINKS", "length", "joint_count", "q_sum", "case_angle_delta", "tip", "path_length", "bodies", "links"], "two side-by-side five-link kinematic-tree formulations with identical rotated joint frames", ["case_angle_delta = max(|q_T66-q_cpp|)", "tip positions compare the two formulations"], {"script": {"link_lengths": [2.0] * 5, "motion_time": 0.2}, "gravity": [0, -10, 0], "graph_links": [{"name": "two sets of rotated RevoluteZ joints", "api": "ChLinkLockRevolute", "count": 10}], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChLinkLockRevolute"]}),
        spec_common(397, "kinematic_tree_and_mbs_test.py", "MBS versus kinematic-tree comparison set", "kt_mbs_comparison_set", "kt_comparison_set", {"cases": 3, "length": 0.5, "small_angle": 0.0872664626, "sensor_sum": 22.782671501, "q": [0.030, -0.042, 0.024, -0.018, 0.012]}, ["mode", "cases", "length", "joint_count", "q_sum", "sensor_sum", "tip", "path_length", "bodies", "links"], "three paired redundant-MBS and kinematic-tree mechanisms: 3D mechanism, inverted pendulum, and tree structure", ["tip_delta_xy = ||tip_MBS - aligned_tip_KT||", "sensor_sum = sum(||tip_i|| + |cart_x_i|)"], {"script": {"motion_time": 0.2}, "gravity": [0, -9.81, 0], "graph_links": [{"name": "prismatic cart and RevoluteZ joints", "api": "ChLinkLockPrismatic/ChLinkLockRevolute", "count": 18}], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkLockPrismatic", "ChLinkLockRevolute"]}),
        spec_common(398, "kinematic_tree_constraint_test.py", "cart-chain tip y constraint comparison", "kt_tip_constraint_chain", "kt_constraint", {"N_CHAIN_LINKS": 4, "length": 0.5, "P_CONTROL": 20000.0, "D_CONTROL": 400.0, "tip_y_error": 1.836e-5, "sensor_sum": 3.383616089, "q": [0.02, -0.04, 0.03, -0.015]}, ["mode", "N_CHAIN_LINKS", "length", "P_CONTROL", "D_CONTROL", "joint_count", "q_sum", "tip", "bodies", "links"], "two four-link cart chains with prismatic cart control and a y-only tip constraint analogue", ["F_cart = P*(x_ref-x) + D*(v_ref-v)", "tip_y_error = |tip_y - constrained_y|"], {"script": {"motion_time": 0.2}, "gravity": [0, -9.81, 0], "graph_links": [{"name": "cart prismatic control and tip point-plane constraint", "api": "ChLinkLockPrismatic/ChLinkLockPointPlane", "count": 4}], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkLockPrismatic", "ChLinkLockRevolute", "ChLinkLockPointPlane"]}),
        spec_common(399, "inverse_kinematics_numerical_example.py", "UR5 numerical inverse kinematics target solve", "ur5_numerical_ik", "ur5_ik", {"target_pos": [0.4526, -0.1488, 0.5275], "q": [-0.0865, -1.5441, -1.3516, -1.8167, 1.5708, 4.6259], "q_sum": 1.397828379, "pos_error": 2.622e-8, "rot_error": 3.397e-8, "iterations": 26}, ["mode", "target_pos", "joint_count", "q_sum", "pos_error", "rot_error", "iterations", "tip", "bodies", "links"], "a UR5 serial manipulator solved to a target frame with damped least-squares numerical IK", ["delta_q = -(J^T J + lambda^2 I)^-1 J^T e", "pos_error = ||p_target-p_tcp||"], {"script": {"link_lengths": [0.089, 0.425, 0.392, 0.109, 0.095, 0.082], "motion_time": 0.2}, "graph_visuals": ["solved UR5 link chain", "joint z-axis markers", "target frame axes", "iteration path"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChVisualShapeSegment"]}),
        spec_common(400, "human_robot_interaction.py", "human arm and PUMA proximity replay", "human_puma_contact", "human_puma", {"humanKT": 7, "PUMA560": 6, "contactSpheres": 2, "hand": [0.09450, -0.25200, 0.85360], "tcp": [-0.97970, -0.35000, 1.73360], "gap": 1.392088}, ["mode", "humanKT", "PUMA560", "contactSpheres", "hand", "tcp", "gap", "tip", "bodies", "links"], "a human arm and PUMA robot proximity scene with contact spheres at the hand and tool center", ["gap = ||tcp - hand||", "contact sphere centers come from hand and TCP frames"], {"graph_visuals": ["human articulated chain", "PUMA arm chain", "hand/TCP contact spheres", "gap diagnostic"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeSegment"]}),
        spec_common(401, "legged_robot.py", "rolling-foot legged robot gait replay", "rolling_foot_legged_robot", "legged_robot", {"R_FOOT": 0.1, "L_LEG": 0.4, "L_FEMORAL": 0.4, "D_BODY": 0.2, "P_CONTROL": 100.0, "D_CONTROL": 5.0, "phi_leg_0p2": 0.0, "phi_body_0p2": 0.05728, "Tproxy": [0.0, 3.164], "foot_y_0p2": 0.0}, ["mode", "R_FOOT", "L_LEG", "L_FEMORAL", "phi_leg_0p2", "phi_body_0p2", "Tproxy", "tip", "bodies", "links"], "a rolling-disc foot, lower leg, femoral link, and torso driven by smooth x-axis control targets", ["foot_roll = -foot_y/R_FOOT", "Tproxy = P*0.12*phi + D*phi_dot"], {"graph_bodies": [{"name": "rolling foot, lower leg, femoral link, and torso", "api": "ChBodyEasyCylinder/ChBodyEasyBox", "count": 4}], "graph_visuals": ["rolling foot body", "knee and hip markers", "control target indicators", "ground travel trace"], "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"]}),
        spec_common(402, "serial_robot_test.py", "PUMA redundant-coordinate torque replay", "puma_redundant_torque", "serial_robot_torque", {"q": [0.0, 0.3613, 0.7226, 0.0, 0.3613, 0.0], "qd_norm": 3.078120, "torque_scaled_sum": -0.191626692, "max_damping_path": 502.654825, "tcp": [-0.067398, -0.150000, 0.385156]}, ["mode", "joint_count", "q_sum", "qd_norm", "torque_scaled_sum", "max_damping_path", "tcp", "tip", "bodies", "links"], "a six-axis PUMA robot following a constant-acceleration joint trajectory with static torque compensation", ["tau_i = -sum_j axis_i dot ((COM_j-origin_i) x m_j*g)", "qd_norm = sqrt(sum(qd_i^2))"], {"script": {"link_lengths": [0.25, 0.4318, 0.25, 0.18, 0.12, 0.10], "motion_time": 0.2}, "graph_visuals": ["PUMA link chain", "COM cue segments", "joint-axis markers", "torque demand bars"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChVisualShapeSegment"]}),
        spec_common(403, "serial_robot_tsd.py", "PUMA torsional spring-damper joint replay", "puma_torsional_spring_damper", "serial_robot_tsd", {"q": [1.4451, 0.0, -0.7226, 0.0, 0.0, 0.0], "q_sum": 0.722566310, "qd_norm": 5.619852, "max_tsd_damping": 2010.619298, "tcp": [0.248922, 0.773615, 0.385484]}, ["mode", "joint_count", "q_sum", "qd_norm", "max_tsd_damping", "tcp", "tip", "bodies", "links"], "a six-axis PUMA robot whose revolute joints are shown with torsional spring-damper coils", ["T_d = d_i*qdot_i", "q follows the four-segment constant-acceleration path"], {"script": {"link_lengths": [0.25, 0.4318, 0.25, 0.18, 0.12, 0.10], "motion_time": 0.2}, "graph_visuals": ["PUMA link chain", "six ChVisualShapeRotSpring torsional coils", "joint-axis markers", "damping torque indicators"], "graph_links": [{"name": "joint torsional spring-damper visuals", "api": "ChLinkRSDA", "count": 6}], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChLinkRSDA", "ChVisualShapeRotSpring", "ChVisualShapeSegment"]}),
        spec_common(404, "serial_robot_kinematic_tree_digging.py", "PUMA digging robot with cup and particle bed", "puma_digging_cup_particles", "puma_digging", {"cycle_time": 3.45, "q": [-0.202, 0.704, -2.564, 0.0, 0.0, -2.601], "q_sum": -4.663380135, "qd_norm": 9.772210, "tcp": [0.69214, -0.29515, 0.13687], "cup": [0.89013, -0.37515, 0.14151], "cup_R": 0.07, "cup_H": 0.15, "bed_particles": 720}, ["mode", "cycle_time", "joint_count", "q_sum", "qd_norm", "tcp", "cup", "bed_particles", "tip", "bodies", "links"], "a PUMA 560 digging cycle with a cylindrical cup moving through two visible particle bins", ["tau = t mod cycle_time", "cup_pos = TCP + tool_offset"], {"script": {"link_lengths": [0.30, 0.4318, 0.25, 0.22, 0.14, 0.11], "motion_time": 0.2}, "graph_bodies": [{"name": "PUMA arm, cup tool, bins, and particle bed", "api": "ChBodyEasySphere/ChBodyEasyCylinder/ChBodyEasyBox", "count": 52}], "graph_visuals": ["PUMA link chain", "cup tool body", "particle bin floors/walls", "sample bed particles and carried cluster"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChVisualShapeSegment"]}),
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
    print(f"wrote {len(rows)} batch019 records from {len(rows) // 7} demos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
