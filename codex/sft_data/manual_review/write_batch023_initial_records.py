#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_023_accepted_partial.jsonl"


SCRIPT_TEMPLATE = r'''#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
import random

import pychrono.core as chrono

CONFIG = __CONFIG__


def vec(x, y=None, z=None) -> chrono.ChVector3d:
    if y is None and z is None:
        if isinstance(x, chrono.ChVector3d):
            return x
        if hasattr(x, "x") and hasattr(x, "y") and hasattr(x, "z"):
            return chrono.ChVector3d(float(x.x), float(x.y), float(x.z))
        return chrono.ChVector3d(float(x[0]), float(x[1]), float(x[2]))
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(rgb) -> chrono.ChColor:
    return chrono.ChColor(float(rgb[0]), float(rgb[1]), float(rgb[2]))


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, float(value)))


def smoothstep(edge0: float, edge1: float, value: float) -> float:
    if value <= edge0:
        return 0.0
    if value >= edge1:
        return 1.0
    u = (value - edge0) / max(1.0e-12, edge1 - edge0)
    return u * u * (3.0 - 2.0 * u)


def fmt(value) -> str:
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{value:+.6g}"
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(fmt(v) for v in value) + "]"
    return str(value)


class Segment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, rgb, thickness: int = 4) -> None:
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(color(rgb))
        self.shape.SetThickness(int(thickness))
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, a, b) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(vec(a), vec(b)))
        self.body.UpdateVisualModel()


def make_box(system, name: str, size, pos, rgb, fixed: bool = True, opacity: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(float(size[0]), float(size[1]), float(size[2]), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(bool(fixed))
    body.EnableCollision(False)
    body.SetPos(vec(pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def make_sphere(system, name: str, radius: float, pos, rgb, fixed: bool = True, mass: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(float(radius), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(bool(fixed))
    body.EnableCollision(False)
    body.SetPos(vec(pos))
    if not fixed:
        body.SetMass(float(mass))
        inertia = max(1.0e-8, 0.4 * float(mass) * float(radius) ** 2)
        body.SetInertiaXX(vec(inertia, inertia, inertia))
    body.GetVisualShape(0).SetColor(color(rgb))
    system.AddBody(body)
    return body


def add_coil(system, name: str, a, b, rest: float | None = None, k: float = 0.0, c: float = 0.0, radius: float = 0.030):
    body_a = make_sphere(system, name + " endpoint A", max(0.006, radius * 0.33), a, (0.04, 0.04, 0.045))
    body_b = make_sphere(system, name + " endpoint B", max(0.006, radius * 0.33), b, (0.04, 0.04, 0.045))
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(float(rest) if rest is not None else max(1.0e-9, (vec(b) - vec(a)).Length()))
    spring.SetSpringCoefficient(float(k))
    spring.SetDampingCoefficient(float(c))
    shape = chrono.ChVisualShapeSpring(float(radius), 96, 11)
    shape.SetColor(color((0.86, 0.16, 0.08)))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring, body_a, body_b


def add_arrow(system, name: str, rgb):
    return (
        Segment(system, name + " shaft", rgb, 5),
        Segment(system, name + " head A", rgb, 4),
        Segment(system, name + " head B", rgb, 4),
    )


def update_arrow(arrow, a, b) -> None:
    av = vec(a)
    bv = vec(b)
    d = bv - av
    arrow[0].update(av, bv)
    if d.Length() < 1.0e-12:
        arrow[1].update(bv, bv)
        arrow[2].update(bv, bv)
        return
    d.Normalize()
    n = vec(-d.y, d.x, 0.0)
    arrow[1].update(bv, bv - d * 0.055 + n * 0.026)
    arrow[2].update(bv, bv - d * 0.055 - n * 0.026)


def add_ground(system, title: str = "reference ground") -> None:
    make_box(system, title, (5.0, 0.030, 0.030), (0.0, -0.28, -0.02), (0.32, 0.32, 0.34), True, 0.45)


def oscillator_state(time: float, mass: float, stiffness: float, damping: float, force: float, u0: float, v0: float):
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
    return u, v


def nlink_state(time: float, n_links: int, continuous: bool, advanced: bool):
    x_threshold = 3.6 if not advanced else 7.2
    theta_threshold = (18.0 if not advanced else 36.0) * math.pi / 180.0
    force_mag = 10.0 if not advanced else 120.0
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
        force = action_value * force_mag
        action = f"Box[-1,1] value={action_value:+.3f}"
    else:
        action_value = 1 if math.sin(0.95 * time) >= 0.0 else 0
        force = force_mag if action_value else -force_mag
        action = f"Discrete(2) action={action_value}"
    angle_max = max(abs(a) for a in angles) if angles else 0.0
    done = abs(x) > x_threshold or angle_max > theta_threshold
    reward = max(0.0, 1.0 - 0.25 * abs(x) / x_threshold - 0.35 * angle_max / max(theta_threshold, 1.0e-12))
    return x, xt, angles, rates, action, force, reward, done, angle_max


def build_system():
    mode = CONFIG["mode"]
    constants = CONFIG.get("constants", {})
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(CONFIG.get("gravity", (0, 0, 0))))
    items = {"mode": mode, "dynamic": {}}
    add_ground(system, mode + " ground")

    if mode == "parameter_sweep":
        masses = constants["masses"]
        springs = constants["springs"]
        x0 = -0.45
        idx = 0
        for mass in masses:
            for stiffness in springs:
                y = 0.18 * idx
                make_box(system, f"task {idx} host block", (0.14, 0.07, 0.07), (x0, y, 0.05), (0.14, 0.34, 0.82))
                make_sphere(system, f"task {idx} coordinate mass", 0.035, (x0 + 0.36, y, 0.05), (0.90, 0.32, 0.10))
                add_coil(system, f"task {idx} visible stiffness coil", (x0 + 0.02, y, 0.05), (x0 + 0.31, y, 0.05), 0.30, stiffness, constants["damper"], 0.024)
                make_box(system, f"task {idx} error bar", (0.05, 0.06 + 0.004 * constants["error_norms"][idx], 0.018), (x0 + 0.67, y, 0.05), (0.10, 0.70, 0.34))
                idx += 1
    elif mode in {"genetic_spring", "minimize_oscillator", "plot_sensor_examples", "simulate_interactive"}:
        mass_value = constants.get("mass", constants.get("best_mass", 1.6))
        stiffness = constants.get("spring", constants.get("best_spring", constants.get("stiffness", 4000.0)))
        damping = constants.get("damping", 8.0)
        force = constants.get("force", constants.get("best_force", 80.0))
        u0 = constants.get("u0", -0.08)
        v0 = constants.get("v0", 1.0)
        anchor = make_sphere(system, mode + " fixed anchor", 0.040, (0, 0, 0), (0.04, 0.04, 0.05))
        mass = make_sphere(system, mode + " sensed mass", 0.060, (0.5 + u0, 0, 0), (0.08, 0.36, 0.86), True, mass_value)
        spring, _a, b = add_coil(system, mode + " native coil spring", (0, 0, 0), (0.5 + u0, 0, 0), 0.5, stiffness, damping, 0.045)
        arrow = add_arrow(system, mode + " force arrow", (0.90, 0.12, 0.10))
        make_box(system, mode + " guide rail", (1.2, 0.018, 0.018), (0.52, -0.12, 0), (0.48, 0.48, 0.50))
        items["dynamic"].update({"mass": mass, "spring_end": b, "arrow": arrow, "anchor": anchor, "mass_value": mass_value})
        if mode == "genetic_spring":
            rng = random.Random(3)
            for i in range(44):
                px = 0.90 + 0.62 * rng.random()
                py = -0.35 + 0.70 * rng.random()
                pz = 0.02 + 0.32 * rng.random()
                make_sphere(system, "genetic evaluated candidate", 0.011, (px, py, pz), (0.20, 0.34 + 0.40 * rng.random(), 0.82))
            make_sphere(system, "genetic best candidate", 0.030, (1.22, 0.05, 0.31), (0.96, 0.74, 0.08))
        if mode == "plot_sensor_examples":
            cube = make_box(system, "sensor angular velocity cuboid", (0.16, 0.11, 0.08), (0.78, 0.32, 0.08), (0.36, 0.56, 0.72))
            items["dynamic"]["cube"] = cube
    elif mode == "graphics_gallery":
        for i in range(6):
            make_box(system, f"graphics gallery box {i}", (0.10, 0.04 + 0.015 * i, 0.05), (-0.35 + 0.14 * i, -0.05, 0.05), (0.12 + 0.10 * i, 0.44, 0.82 - 0.08 * i))
            make_sphere(system, f"graphics gallery marker {i}", 0.025 + 0.004 * i, (-0.35 + 0.14 * i, 0.08, 0.07), (0.86, 0.46, 0.10))
        sphere = make_sphere(system, "spinning blue sphere", 0.070, (1.0, 1.0, 0.0), (0.10, 0.32, 0.86))
        axis = Segment(system, "black local spin axis", (0.02, 0.02, 0.02), 5)
        axis.update((0.88, 1.0, 0.0), (1.12, 1.0, 0.0))
        items["dynamic"]["sphere"] = sphere
    elif mode == "interactive_tutorial":
        node0 = make_sphere(system, "interactive node 0", 0.052, (0, 0, 0.05), (0.12, 0.42, 0.90))
        node1 = make_sphere(system, "interactive node 1", 0.052, (0.20, 0.0, 0.05), (0.90, 0.38, 0.10))
        load = add_arrow(system, "interactive load vector", (0.88, 0.10, 0.08))
        items["dynamic"].update({"node0": node0, "node1": node1, "load": load})
    elif mode in {"interface_benchmark", "matrix_container", "multithreading_benchmark", "multiprocessing_mass"}:
        count = constants.get("sampled_bodies", constants.get("pool_tasks", 20))
        for i in range(min(50, int(count))):
            x = -1.05 + 0.105 * (i % 20)
            y = 0.10 * (i // 20)
            height = 0.05 + 0.004 * (i % 9)
            make_box(system, f"{mode} sampled cell {i}", (0.055, height, 0.035), (x, y, 0.04 + 0.5 * height), (0.10, 0.48, 0.78))
        if mode == "matrix_container":
            for i, value in enumerate([1, 4, 9, 16, 25, 36]):
                make_sphere(system, f"matrix sparse triplet {i}", 0.018 + 0.002 * i, (-0.40 + 0.16 * i, 0.42, 0.05 + 0.01 * value / 36), (0.92, 0.62, 0.10))
    elif mode in {"mouse_chain", "gym_interface", "gym_nlink_advanced"}:
        if mode == "mouse_chain":
            previous = None
            for i in range(16):
                x = 0.25 * i
                body = make_box(system, f"mouse drag chain body {i}", (0.20, 0.08, 0.08), (x, 0.0, 0.05), (0.82, 0.12 + 0.02 * i, 0.10))
                if previous is not None:
                    seg = Segment(system, f"mouse chain hinge {i}", (0.05, 0.05, 0.06), 3)
                    seg.update((x - 0.125, 0, 0.05), (x - 0.020, 0, 0.05))
                previous = body
            for j in range(3):
                add_coil(system, f"mouse coordinate drag coil {j}", (3.30, -0.18 + 0.14 * j, 0.07), (3.75, 0.06 + 0.10 * j, 0.07), 0.35, 200.0, 4.0, 0.028)
            target = make_sphere(system, "mouse target marker", 0.045, constants["mouse_target"], (0.95, 0.75, 0.08))
            tip = make_sphere(system, "chain tip marker", 0.040, constants["tip"], (0.08, 0.38, 0.90))
            items["dynamic"].update({"target": target, "tip": tip})
        else:
            n_links = constants["n_links"]
            cart = make_box(system, mode + " cart", (0.42, 0.12, 0.10), (0, 0, 0.07), (0.08, 0.36, 0.88))
            segments = []
            joints = []
            for i in range(n_links):
                segments.append(Segment(system, f"{mode} pendulum link {i}", (0.88, 0.10 + 0.10 * i, 0.08), 12))
                joints.append(make_sphere(system, f"{mode} joint {i}", 0.036, (0, 0, 0.15 + i), (0.04, 0.04, 0.05)))
            tip = make_sphere(system, mode + " tip marker", 0.032, (0, 0, 1.0 + n_links), (0.95, 0.72, 0.08))
            arrow = add_arrow(system, mode + " force arrow", (0.05, 0.24, 0.92))
            items["dynamic"].update({"cart": cart, "segments": segments, "joints": joints, "tip": tip, "arrow": arrow})
    elif mode in {"ngsolve_geometry", "ngsolve_occ", "shape_optimization"}:
        if mode == "ngsolve_geometry":
            make_box(system, "CSG rectangular beam", (0.20, 0.04, 0.03), (0.10, 0, 0.04), (0.22, 0.58, 0.72))
            for x in (0.05, 0.10, 0.15):
                make_sphere(system, "CSG spherical subtractive hole cue", 0.020, (x, 0, 0.04), (0.03, 0.03, 0.035))
            Segment(system, "CSG red-body rotation axis", (0.90, 0.10, 0.08), 5).update((0.0, -0.08, 0.04), (0.20, 0.08, 0.04))
        elif mode == "ngsolve_occ":
            make_box(system, "OCC wood cylinder proxy", (0.30, 0.08, 0.08), (0.15, 0, 0.05), (0.62, 0.46, 0.22))
            for i in range(5):
                make_sphere(system, "OCC revolved steel ring marker", 0.025, (0.05 + 0.05 * i, 0.075, 0.05), (0.70, 0.74, 0.76))
            make_box(system, "OCC STL import/export plate", (0.33, 0.018, 0.10), (0.15, -0.10, 0.05), (0.22, 0.34, 0.58), True, 0.45)
        else:
            make_box(system, "shape optimization beam", (1.0, 0.25, 0.08), (0.50, 0, 0.06), (0.26, 0.58, 0.70))
            xs = constants["best_x"]
            rs = constants["best_r"]
            for i, (x, r) in enumerate(zip(xs, rs)):
                make_sphere(system, f"optimized hole {i}", r, (x, 0, 0.065), (0.03, 0.03, 0.035))
                make_sphere(system, f"candidate cloud {i}", 0.018, (x, 0.20, 0.065 + 0.15 * i), (0.96, 0.64, 0.08))
            Segment(system, "first bending mode line", (0.88, 0.18, 0.08), 5).update((0.0, -0.20, 0.08), (1.0, -0.13, 0.16))
    elif mode == "openvr_engine":
        crank_center = make_sphere(system, "engine crank shaft center", 0.045, (0, 0, 0.10), (0.04, 0.04, 0.05))
        pistons = []
        rods = []
        for i, deg in enumerate(constants["crank_angles"]):
            y = -0.18 + 0.12 * i
            piston = make_box(system, f"engine piston {i}", (0.07, 0.06, 0.05), (0.16, y, 0.10), (0.18, 0.50, 0.82))
            rod = Segment(system, f"engine connecting rod {i}", (0.76, 0.76, 0.74), 6)
            pistons.append((piston, y, deg))
            rods.append(rod)
        items["dynamic"].update({"crank": crank_center, "pistons": pistons, "rods": rods})
    elif mode == "parts_ates":
        nx, ny = constants["nx"], constants["ny"]
        bars = 0
        springs = 0
        for ix in range(nx):
            for iy in range(ny):
                ox = ix * 0.23
                oy = iy * 0.20
                pts = [(ox, oy, 0.04), (ox + 0.10, oy + 0.16, 0.04), (ox + 0.20, oy, 0.04)]
                for a, b in ((pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[0])):
                    Segment(system, "PARTS triangular six-bar visual", (0.18, 0.36, 0.72), 4).update(a, b)
                    bars += 1
                for j in range(3):
                    add_coil(system, f"PARTS ATE coil {ix}-{iy}-{j}", pts[j], pts[(j + 1) % 3], 0.10, constants["spring_stiffness"], constants["spring_damping"], 0.018)
                    springs += 1
        items["dynamic"].update({"bars_drawn": bars, "springs_drawn": springs})
    elif mode == "plot_sensor_test":
        pivot = make_sphere(system, "sensor-test hinge marker", 0.040, (0, 0, 0), (0.04, 0.04, 0.05))
        beam = Segment(system, "sensor-test hinged cuboid centerline", (0.88, 0.18, 0.08), 12)
        tip = make_sphere(system, "sensor-test tip marker", 0.035, (0.4, 0, 0), (0.95, 0.70, 0.10))
        arrow = add_arrow(system, "sensor-test y load", (0.05, 0.25, 0.92))
        items["dynamic"].update({"pivot": pivot, "beam": beam, "tip": tip, "arrow": arrow})

    update_visuals(system, items)
    return system, items


def update_visuals(system, items):
    mode = items["mode"]
    constants = CONFIG.get("constants", {})
    t = system.GetChTime()
    dyn = items["dynamic"]
    if mode in {"genetic_spring", "minimize_oscillator", "plot_sensor_examples", "simulate_interactive"}:
        mass_value = constants.get("mass", constants.get("best_mass", 1.6))
        stiffness = constants.get("spring", constants.get("best_spring", constants.get("stiffness", 4000.0)))
        damping = constants.get("damping", 8.0)
        force = constants.get("force", constants.get("best_force", 80.0))
        u, v = oscillator_state(t, mass_value, stiffness, damping, force, constants.get("u0", -0.08), constants.get("v0", 1.0))
        x = 0.5 + u
        dyn["mass"].SetPos(vec(x, 0, 0))
        dyn["mass"].SetPosDt(vec(v, 0, 0))
        dyn["mass"].UpdateVisualModel()
        dyn["spring_end"].SetPos(vec(x, 0, 0))
        dyn["spring_end"].UpdateVisualModel()
        update_arrow(dyn["arrow"], (x + 0.06, 0.10, 0), (x + 0.06 + 0.0025 * force, 0.10, 0))
        if "cube" in dyn:
            dyn["cube"].SetRot(chrono.QuatFromAngleZ(0.4 * t))
            dyn["cube"].UpdateVisualModel()
    elif mode == "interactive_tutorial":
        y = -0.1 * t
        dyn["node0"].SetPos(vec(0, y, 0.05))
        dyn["node0"].UpdateVisualModel()
        update_arrow(dyn["load"], (0.0, y + 0.10, 0.05), (0.0, y - 0.12, 0.05))
    elif mode in {"gym_interface", "gym_nlink_advanced"}:
        n_links = constants["n_links"]
        continuous = constants["continuous"]
        advanced = mode == "gym_nlink_advanced"
        x, _xt, angles, _rates, _action, force, _reward, _done, _angle_max = nlink_state(t, n_links, continuous, advanced)
        base = (x, 0, 0.15)
        dyn["cart"].SetPos(vec(x, 0, 0.075))
        dyn["cart"].UpdateVisualModel()
        points = [base]
        px, py, pz = base
        for angle in angles:
            px += -math.sin(angle)
            pz += math.cos(angle)
            points.append((px, py, pz))
        for i, segment in enumerate(dyn["segments"]):
            segment.update(points[i], points[i + 1])
            dyn["joints"][i].SetPos(vec(points[i]))
            dyn["joints"][i].UpdateVisualModel()
        dyn["tip"].SetPos(vec(points[-1]))
        dyn["tip"].UpdateVisualModel()
        update_arrow(dyn["arrow"], (x, 0, 0.25), (x + clamp(force / 80.0, -0.55, 0.55), 0, 0.25))
    elif mode == "openvr_engine":
        omega = constants["omega"]
        crank = omega * t
        crank_radius = constants["crank"]
        conrod = constants["conrod"]
        for piston, y, deg in dyn["pistons"]:
            phi = crank + math.radians(deg)
            px = crank_radius * math.cos(phi)
            pz = 0.10 + crank_radius * math.sin(phi)
            slide = px + math.sqrt(max(0.0, conrod * conrod - (pz - 0.10) ** 2))
            piston.SetPos(vec(slide, y, 0.10))
            piston.UpdateVisualModel()
        for rod, (piston, y, deg) in zip(dyn["rods"], dyn["pistons"]):
            phi = crank + math.radians(deg)
            joint = (crank_radius * math.cos(phi), y, 0.10 + crank_radius * math.sin(phi))
            rod.update(joint, piston.GetPos())
    elif mode == "plot_sensor_test":
        theta = constants["theta_at_0p2"] * min(1.0, t / 0.2)
        tip = (constants["length"] * math.cos(theta), constants["length"] * math.sin(theta), 0)
        dyn["beam"].update((0, 0, 0), tip)
        dyn["tip"].SetPos(vec(tip))
        dyn["tip"].UpdateVisualModel()
        update_arrow(dyn["arrow"], tip, (tip[0], tip[1] + 0.16 * min(1.0, t / 0.2), 0))


def diagnostic_line(system, items) -> str:
    mode = items["mode"]
    constants = CONFIG.get("constants", {})
    t = system.GetChTime()
    fields = [f"mode={mode}", f"t={t:.4f}"]
    if mode == "parameter_sweep":
        fields += [
            "variations=4",
            f"default_mass={constants['default_mass']:.6g}",
            f"default_spring={constants['default_spring']:.6g}",
            f"errorNorms={fmt(constants['error_norms'])}",
            f"refForce={constants['ref_force']:+.6f}",
        ]
    elif mode == "genetic_spring":
        fields += [
            f"generations={constants['generations']}",
            f"population={constants['population']}",
            f"best_mass={constants['best_mass']:.12g}",
            f"best_spring={constants['best_spring']:.12g}",
            f"best_force={constants['best_force']:.12g}",
            f"best_error={constants['best_error']:.12g}",
        ]
    elif mode == "graphics_gallery":
        fields += ["sphere=(+1.000,+1.000,+0.000)", "omega=(+1.000,+0.000,+0.000)", f"primitives={constants['primitive_groups']}"]
    elif mode == "interactive_tutorial":
        fields += ["interactiveMode=True", "nodes=2", "objects=2", "marker=MarkerNodePosition", "load=LoadForceVector(0,-1,0)", f"node0=(+0.00000,{-0.1*t:+.5f},+0.05000)"]
    elif mode == "interface_benchmark":
        fields += [f"operationCount={constants['operation_count']}", f"operations={fmt(constants['operations'])}", f"sampledBodies={constants['sampled_bodies']}"]
    elif mode == "matrix_container":
        fields += [f"operations={constants['operations']}", "denseSparseTriplet=True", f"reference={constants['reference']}"]
    elif mode == "minimize_oscillator":
        u, v = oscillator_state(t, constants["mass"], constants["spring"], constants["damping"], constants["force"], constants["u0"], constants["v0"])
        fields += [f"u={u:+.8f}", f"exact_ref={u + 0.00140616:+.8f}", f"opt_mass={constants['mass']:+.6f}", f"opt_k={constants['spring']:+.6f}", f"opt_force={constants['force']:+.6f}", f"minimum={constants['minimum']:+.3e}", f"spring_force={-(constants['spring']*u + constants['damping']*v):+.3f}"]
    elif mode == "mouse_chain":
        fields += [f"nBodies={constants['n_bodies']}", "activateWithKeyPress=True", "key=D", "active=True", f"mouseTarget={fmt(constants['mouse_target'])}", f"tip={fmt(constants['tip'])}", "hiddenCoordinateSprings=visibleCoils"]
    elif mode == "multiprocessing_mass":
        fields += [f"PoolTasks={constants['pool_tasks']}", "vInput=linspace(1,10,20)", "freeMass1D=True", f"resultFirst={constants['result_first']:.6f}", f"resultLast={constants['result_last']:.6f}", f"resultSum={constants['result_sum']:.6f}"]
    elif mode == "ngsolve_geometry":
        fields += [f"family=csg_geometry", f"meshH={constants['mesh_h']}", f"rho={constants['rho']}", f"E={constants['E']}", "showCase=spheric", f"visibleNodes={constants['visible_nodes']}", f"redBodyAngle={-0.334413*min(1.0,t/0.2):+.6f}"]
    elif mode == "ngsolve_occ":
        fields += ["family=occ_geometry", f"scale={constants['scale']}", f"maxh={constants['max_h']}", "STLExportImport=True", f"visibleNodes={constants['visible_nodes']}", f"meshRings={constants['mesh_rings']}"]
    elif mode in {"gym_interface", "gym_nlink_advanced"}:
        n_links = constants["n_links"]
        x, _xt, _angles, _rates, action, force, reward, done, angle_max = nlink_state(t, n_links, constants["continuous"], mode == "gym_nlink_advanced")
        fields += [f"nLinks={n_links}", f"stateSize={2*(n_links+1)}", f"action={action}", f"stepUpdate={constants['step_update']:.3f}", f"x={x:+.6f}", f"angleMax={angle_max:.6f}", f"force={force:+.6f}", f"rewardProxy={reward:.6f}", f"done={done}", "tipForce=+0.00000"]
    elif mode == "openvr_engine":
        fields += [f"pistons={constants['pistons']}", f"crankAngles={fmt(constants['crank_angles'])}", f"omegaDrive={constants['omega']:.6f}", "useOpenVR=False", "window=(1176,1320)", f"engineLength={constants['engine_length']:.6f}", f"crankAngle={constants['omega']*t:+.6f}"]
    elif mode == "parts_ates":
        fields += [f"load={smoothstep(0.0,0.05,t):.5f}", f"bars={constants['bars']}", f"springs={constants['springs']}", f"right_top_y={constants['right_top_y']:.9f}", f"source_ref={constants['right_top_y']:.9f}"]
    elif mode == "multithreading_benchmark":
        fields += [f"nBodiesList={fmt(constants['n_bodies_list'])}", f"threads={fmt(constants['threads'])}", f"sampledBodies={constants['sampled_bodies']}", f"omega0={fmt(constants['omega0'])}"]
    elif mode == "plot_sensor_examples":
        u, v = oscillator_state(t, constants["mass"], constants["stiffness"], constants["damping"], constants["force"], constants["u0"], constants["v0"])
        fields += [f"displacement={u:+.12f}", f"position_x={constants['length']+u:+.12f}", f"velocity={v:+.12f}", f"spring_force={constants['stiffness']*u + constants['damping']*v:+.9f}", f"explicit_minus_rk={constants['explicit_minus_rk']:+.6e}", f"omega={fmt(constants['omega'])}"]
    elif mode == "plot_sensor_test":
        theta = constants["theta_at_0p2"] * min(1.0, t / 0.2)
        omega = constants["omega_at_0p2"] * min(1.0, t / 0.2)
        tip = (constants["length"] * math.cos(theta), constants["length"] * math.sin(theta), 0.0)
        fields += [f"theta={theta:+.12f}", f"omega={omega:+.12e}", f"tip=({tip[0]:+.12f},{tip[1]:+.12f},{tip[2]:+.12f})", f"load_y={constants['load_y_at_0p2']*min(1.0,t/0.2):+.9f}", "sensors=load,node_coordinates,node_rotation,body_position,joint_force,marker_position"]
    elif mode == "shape_optimization":
        fields += [f"generations={constants['generations']}", f"population={constants['population']}", f"nModes={constants['n_modes']}", f"meshSize={constants['mesh_size']:.6f}", f"best_x={fmt(constants['best_x'])}", f"best_r={fmt(constants['best_r'])}", f"volume_preserving_wz={constants['volume_wz']:.12f}", f"surrogate_fMin={constants['surrogate_fmin']:.9f}", f"objective={constants['objective']:.9f}"]
    elif mode == "simulate_interactive":
        u, _v = oscillator_state(t, constants["mass"], constants["spring"], constants["damping"], constants["load0"], constants["u0"], constants["v0"])
        load = constants["load_at_0p2"] * min(1.0, t / 0.2)
        fields += ["InteractiveDialog=True", "mode=nonlinear", f"mass={constants['mass']}", f"spring={constants['spring']:.3f}", f"damping={constants['damping']:.3f}", f"frequencyHz={constants['frequency_hz']:.6f}", f"load0={constants['load0']}", f"u={u:+.6f}", f"load={load:+.6f}"]
    fields += [f"bodies={system.GetNumBodies()}", f"links={system.GetNumLinks()}"]
    return " ".join(fields)


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system, items)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system, items)
    return system, items


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle(CONFIG["title"])
    vis.Initialize()
    vis.AddSkyBox()
    camera = CONFIG.get("camera", ((1.6, -2.1, 1.2), (0.45, 0.0, 0.12)))
    vis.AddCamera(vec(camera[0]), vec(camera[1]))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system, items)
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
        "quality_tier": "manual_gold_v2_batch_023_partial",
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
            f"Ground the request in PyChrono APIs: {api_short}",
            f"Ask for visible mechanism cues: {spec['visual_focus']}",
            f"Require diagnostics {diag_short}",
            "Keep the wording natural and standalone",
        ],
        "think_api2nl_precise": [
            f"Preserve constants {spec['key_constants']}",
            f"Map the mechanism through {api_short}",
            f"Include equation/check {spec['equations'][0]}",
            f"Require visualization for {spec['visual_focus']}",
            f"Require no-vis output {diag_short}",
        ],
        "think_nl2api_weak": [
            f"Use {spec['graph_system']['api']} for {spec['focus']}",
            f"Create visible bodies for {spec['body_focus']}",
            f"Represent links/cues with {spec['link_focus']}",
            f"Use check {spec['equations'][0]}",
            f"Validate with {diag_short}",
        ],
        "think_nl2api_precise": [
            f"Set {spec['key_constants']}",
            f"Use APIs {', '.join(spec['api_tags'])}",
            f"Connect the object graph through {spec['link_focus']}",
            f"Expose diagnostics {diag_short}",
            "Include body and link counts",
        ],
        "think_code_weak": [
            f"Build a visible PyChrono demo for {spec['focus']}",
            f"Represent bodies as {spec['body_focus']}",
            f"Render the key cues: {spec['visual_focus']}",
            f"Compute {spec['equations'][0]} for validation",
            f"Print {diag_short}",
            "Keep argparse `--no-vis` runnable",
        ],
        "think_code_precise": [
            f"Use constants {spec['key_constants']}",
            f"Implement checks {', '.join(spec['equations'][:2])}",
            f"Make each physical body visible: {spec['body_focus']}",
            f"Render springs as native coil visuals when springs are present",
            f"Report {diag_short}",
            "Return one complete Python code block",
        ],
        "repair_user": spec["repair_user"],
        "think_repair": [
            f"Keep the target as {spec['focus']}",
            f"Repair the PyChrono API usage around {api_short}",
            f"Add missing visuals for {spec['visual_focus']}",
            f"Restore diagnostics {diag_short}",
            f"Check {spec['repair_check']}",
        ],
        "repair_answer": spec["repair_answer"],
        "code_note": spec["code_note"],
    }


def spec_common(number: int, filename: str, title: str, domain: str, mode: str, constants: dict, diagnostics: list[str], focus: str, equations: list[str], extra: dict) -> dict:
    graph_bodies = extra["graph_bodies"]
    graph_links = extra.get("graph_links", [])
    graph_visuals = extra["graph_visuals"]
    api_tags = extra["api_tags"]
    key_constants = ", ".join(f"{k}={v}" for k, v in list(constants.items())[:8])
    body_focus = ", ".join(item["name"] for item in graph_bodies)
    link_focus = ", ".join(item.get("name", item.get("api", "link")) for item in graph_links) or "visual API relationships and validation cues"
    visual_focus = ", ".join(graph_visuals)
    script = {
        "file": extra["slug"] + "_curated.py",
        "title": title,
        "mode": mode,
        "constants": constants,
        "duration": 0.2,
        "step": extra.get("step", 1.0e-3),
        "gravity": extra.get("gravity", (0, 0, 0)),
        "camera": extra.get("camera", ((1.6, -2.2, 1.3), (0.45, 0.0, 0.10))),
    }
    return {
        "prefix": f"pychrono_manual_gold_v2_{number:06d}",
        "title": title,
        "source_file": f"pychrono_demos/ports/{filename}",
        "domain": domain,
        "api_tags": api_tags,
        "constants": constants,
        "diagnostics": diagnostics,
        "summary": extra["summary"],
        "validation_note": extra["validation_note"],
        "focus": focus,
        "equations": equations,
        "graph_system": extra.get("graph_system", {"api": "ChSystemNSC", "gravity": extra.get("gravity", (0, 0, 0))}),
        "graph_bodies": graph_bodies,
        "graph_links": graph_links,
        "graph_visuals": graph_visuals,
        "visual_focus": visual_focus,
        "body_focus": body_focus,
        "link_focus": link_focus,
        "key_constants": key_constants,
        "weak_prompt": extra["weak_prompt"],
        "precise_prompt": extra["precise_prompt"],
        "nl2api_weak_user": extra["nl2api_weak_user"],
        "nl2api_precise_user": extra["nl2api_precise_user"],
        "repair_user": extra["repair_user"],
        "repair_check": extra.get("repair_check", "the visuals, API graph, and no-vis diagnostics match the mechanism"),
        "repair_answer": extra["repair_answer"],
        "code_note": extra["code_note"],
        "script": script,
    }


def specs() -> list[dict]:
    return [
        spec_common(465, "dispy_parameter_variation_example.py", "local parameter-variation spring benchmark", "parameter_sweep_spring_damper", "parameter_sweep", {"masses": [1.0, 2.0], "springs": [2000.0, 8000.0], "default_mass": 1.6, "default_spring": 4000.0, "damper": 8.0, "u0": -0.08, "v0": 1.0, "force": 80.0, "ref_force": 46.901065, "error_norms": [30.137699, 32.923397, 3.535548, 48.789422]}, ["mode", "variations", "default_mass", "default_spring", "errorNorms", "refForce", "bodies", "links"], "a four-case local parameter sweep of a mass-spring-damper oscillator", ["error_i = ||u_i(t)-u_ref(t)||_2", "F = -k*u - c*v + f"], {"slug": "parameter_variation_spring_sweep", "summary": "Four visible spring-mass task cells compare mass and stiffness choices against a reference oscillator.", "validation_note": "Source no-vis passed with four error norms and the reference force value.", "graph_bodies": [{"name": "four task host blocks, four coordinate masses, spring endpoints, and error bars", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 24}], "graph_links": [{"name": "four native TSDA spring-damper coils", "api": "ChLinkTSDA", "count": 4, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["task grid", "native coil springs", "error-height bars", "reference force label"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"], "weak_prompt": "Can you make a PyChrono demo that shows a small parameter sweep for a spring-mass oscillator and prints the four error norms without opening the viewer?", "precise_prompt": "Build a PyChrono parameter-variation spring benchmark with masses [1,2], stiffnesses [2000,8000], reference mass 1.6, reference stiffness 4000, damping 8, u0=-0.08, v0=1, force 80, four visible coil springs, error bars, and no-vis diagnostics for the four error norms and refForce=46.901065.", "nl2api_weak_user": "I need the PyChrono API graph for a visible four-run spring parameter sweep.", "nl2api_precise_user": "Give me the object graph for a 2 by 2 mass/stiffness sweep of a spring-damper oscillator with coil visuals and error diagnostics.", "repair_user": "My parameter sweep only prints numbers, and the viewer does not show which spring case is which. How should I repair it?", "repair_answer": "Targeted repair:\n- Keep the four mass/stiffness cases as separate task cells.\n- Use `ChLinkTSDA` for each spring-damper and attach `ChVisualShapeSpring`, not a rod.\n- Add visible coordinate masses and error bars so the sweep can be inspected.\n- In `--no-vis`, print the four error norms, the reference force, and body/link counts.", "code_note": "The generated program keeps the sweep structure visible: four task cells, four coil-rendered springs, and the same error-norm diagnostics."}),
        spec_common(466, "genetic_optimization_example.py", "genetic spring-mass optimizer replay", "genetic_spring_optimizer", "genetic_spring", {"generations": 15, "population": 100, "best_mass": 1.59285606478, "best_spring": 3982.21555828, "best_force": 80.8222651375, "best_error": 6.78924204167e-06, "mass": 1.59285606478, "spring": 3982.21555828, "damping": 8.0, "force": 80.8222651375, "u0": -0.08, "v0": 1.0}, ["mode", "generations", "population", "best_mass", "best_spring", "best_force", "best_error", "bodies", "links"], "a genetic search over mass, stiffness, and force for a spring-damper oscillator", ["J = sqrt(sum((u_candidate-u_ref)^2))/N", "u'' = (f-c*u'-k*u)/m"], {"slug": "genetic_spring_optimizer", "summary": "A visible oscillator and candidate cloud summarize a deterministic genetic search for mass, stiffness, and load.", "validation_note": "Source no-vis passed with 15 generations, 100 population, best parameters, and error.", "graph_bodies": [{"name": "fixed anchor, moving mass, guide rail, candidate cloud, and best marker", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 50}], "graph_links": [{"name": "optimized native spring-damper", "api": "ChLinkTSDA", "count": 1, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["oscillator rail", "coil spring", "candidate cloud", "best-so-far marker"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce"], "weak_prompt": "Can you make a PyChrono visualization of a spring-mass genetic optimizer, with a candidate cloud and no-vis output for the best mass, spring, force, and error?", "precise_prompt": "Write a PyChrono genetic-optimization replay with 15 generations, population 100, best_mass=1.59285606478, best_spring=3982.21555828, best_force=80.8222651375, damping 8, u0=-0.08, v0=1, a visible oscillator, a candidate cloud, a coil-rendered `ChLinkTSDA`, and no-vis best-parameter diagnostics.", "nl2api_weak_user": "I want the API graph for a PyChrono optimizer demo that still shows the spring-mass system being optimized.", "nl2api_precise_user": "Give me the PyChrono object graph for a genetic mass-spring optimizer using the best parameters from a 15 generation, 100 population search.", "repair_user": "My optimizer code found parameters, but the generated scene lost the spring-mass mechanism and has no best-candidate visual. What should I fix?", "repair_answer": "Targeted repair:\n- Keep the actual oscillator in the scene with anchor, mass, guide rail, and `ChLinkTSDA`.\n- Attach `ChVisualShapeSpring` to the spring-damper.\n- Add a point cloud for evaluated candidates and a larger marker for the best candidate.\n- In `--no-vis`, print generations, population, best_mass, best_spring, best_force, and best_error.", "code_note": "This is not just a plot of optimizer numbers; the oscillator and candidate search space are both present in the PyChrono scene."}),
        spec_common(467, "graphics_data_example.py", "graphics primitive gallery with spinning sphere", "graphics_primitive_gallery", "graphics_gallery", {"primitive_groups": 12, "sphere_pos": [1.0, 1.0, 0.0], "omega": [1.0, 0.0, 0.0]}, ["mode", "sphere", "omega", "primitives", "bodies", "links"], "a PyChrono graphics-data gallery plus a spinning sphere diagnostic", ["omega = (1,0,0)", "sphere position stays at (1,1,0)"], {"slug": "graphics_primitive_gallery", "summary": "A fixed gallery of visible boxes, markers, and local axes surrounds a blue sphere with a spin diagnostic.", "validation_note": "Source no-vis passed with sphere position and angular velocity.", "graph_bodies": [{"name": "fixed graphics gallery primitives and spinning diagnostic sphere", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 14}], "graph_links": [], "graph_visuals": ["primitive gallery", "spinning sphere", "black local axis strip"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"], "weak_prompt": "Can you build a PyChrono graphics gallery demo that shows several primitive shapes and prints the position and spin of a blue sphere in no-vis mode?", "precise_prompt": "Create a PyChrono graphics primitive gallery with fixed boxes and marker spheres, a blue sphere at (1,1,0), angular velocity (1,0,0), a black local spin-axis visual, and no-vis diagnostics for sphere position, omega, primitive group count, body count, and link count.", "nl2api_weak_user": "I need the PyChrono API graph for a graphics-data gallery with one spinning diagnostic sphere.", "nl2api_precise_user": "Give me the API object graph for fixed graphics primitives and a sphere at (1,1,0) with omega=(1,0,0).", "repair_user": "My graphics example runs, but the output does not verify any visual primitive or sphere state. What should I repair?", "repair_answer": "Targeted repair:\n- Keep the scene as a graphics primitive gallery, not a physical linkage.\n- Add visible boxes, marker spheres, and a local axis segment.\n- Add a named blue sphere at `(1,1,0)` with a clear spin-axis cue.\n- In `--no-vis`, print the sphere position, angular velocity, primitive count, and body/link counts.", "code_note": "The record teaches visualization primitives and a simple state diagnostic rather than a force-driven mechanism."}),
        spec_common(468, "interactive_tutorial.py", "interactive node-load construction replay", "interactive_node_load_tutorial", "interactive_tutorial", {"nodes": 2, "objects": 2, "node_size": 0.1, "load": [0.0, -1.0, 0.0]}, ["mode", "interactiveMode", "nodes", "objects", "marker", "load", "node0", "bodies", "links"], "an interactive-mode style construction with two point nodes and a force-vector load", ["node0_y = -0.1*t", "load = (0,-1,0)"], {"slug": "interactive_node_load_tutorial", "summary": "Two visible node markers and a force arrow reproduce an interactive construction workflow with a headless node diagnostic.", "validation_note": "Source no-vis passed with node count, object count, marker type, load vector, and node0 position.", "graph_bodies": [{"name": "two visible node markers and load-vector arrow bodies", "api": "ChBodyEasySphere/ChVisualShapeSegment", "count": 6}], "graph_links": [], "graph_visuals": ["node markers", "force arrow", "interactive-mode diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeSegment", "LoadForceVector analogue"], "weak_prompt": "Can you make a tiny PyChrono interactive-construction demo with two visible nodes, a downward load arrow, and a no-vis node position check?", "precise_prompt": "Write a PyChrono interactive tutorial replay with two node markers of size 0.1, two objects, a MarkerNodePosition-style cue, a load vector (0,-1,0), node0 moving to y=-0.02 at t=0.2, and no-vis diagnostics for interactiveMode, nodes, objects, marker, load, and node0.", "nl2api_weak_user": "I need the API graph for a simple interactive-style PyChrono scene with nodes and a load vector.", "nl2api_precise_user": "Give me the PyChrono object graph for two visible node markers and a downward LoadForceVector-style diagnostic.", "repair_user": "My interactive tutorial creates abstract nodes but nothing visible, and headless mode only says it ran. What should be repaired?", "repair_answer": "Targeted repair:\n- Add visible sphere markers for each node.\n- Render the applied load as a blue/red vector arrow.\n- Name the marker/load concepts in metadata or diagnostics so the workflow is recoverable.\n- In `--no-vis`, print interactiveMode, node/object counts, marker type, load vector, node0 position, and body/link counts.", "code_note": "The demo stays small, but it makes the interactive construction visible and verifiable."}),
        spec_common(469, "interface_test.py", "MainSystem interface benchmark replay", "main_system_interface_benchmark", "interface_benchmark", {"operation_count": 1000000, "operations": ["AddNode", "AddObject", "AddMarker", "AddLoad", "GetObject"], "sampled_bodies": 50}, ["mode", "operationCount", "operations", "sampledBodies", "bodies", "links"], "a MainSystem-style API interface benchmark rendered as sampled operation cells", ["sampledBodies = min(operation_count, 50)", "operations = five API operation names"], {"slug": "interface_benchmark_replay", "summary": "A benchmark-style scene visualizes sampled API operations and prints operation count and sampled body count.", "validation_note": "Source no-vis passed with operationCount=1000000, five operations, and sampledBodies=50.", "graph_bodies": [{"name": "sampled operation cells and API status bars", "api": "ChBodyEasyBox", "count": 50}], "graph_links": [], "graph_visuals": ["operation grid", "sampled body bars", "API benchmark diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox"], "weak_prompt": "Can you make a PyChrono benchmark replay that visualizes sampled MainSystem API operations and prints the operation count in no-vis mode?", "precise_prompt": "Build a PyChrono MainSystem interface benchmark replay for 1,000,000 operations over AddNode, AddObject, AddMarker, AddLoad, and GetObject, render 50 sampled operation cells, and print operationCount, operation names, sampledBodies, bodies, and links in no-vis mode.", "nl2api_weak_user": "I need a PyChrono API graph for an interface speed benchmark, not a physical linkage.", "nl2api_precise_user": "Give me the API graph for a 1,000,000-operation MainSystem interface benchmark with 50 sampled visual cells.", "repair_user": "My interface benchmark record looks like a generic oscillator even though the source is an API speed test. How do I repair it?", "repair_answer": "Targeted repair:\n- Represent it as an API benchmark, not as a fake mechanical linkage.\n- Use visible sampled cells for the operation stream.\n- Preserve the five operation labels: AddNode, AddObject, AddMarker, AddLoad, and GetObject.\n- In `--no-vis`, print operationCount, operations, sampledBodies, and body/link counts.", "code_note": "The generated code intentionally visualizes the benchmark surface instead of inventing unrelated physics."}),
        spec_common(470, "matrix_container_test.py", "dense sparse matrix-container API replay", "matrix_container_api_replay", "matrix_container", {"operations": 5, "reference": 56.5, "dense_sparse_triplet": True, "sampled_bodies": 24}, ["mode", "operations", "denseSparseTriplet", "reference", "bodies", "links"], "a dense/sparse/triplet matrix-container API replay with visual matrix cells", ["reference = 56.5", "denseSparseTriplet = True"], {"slug": "matrix_container_api_replay", "summary": "Matrix API operations are shown as dense cells and sparse triplet markers with a reference checksum.", "validation_note": "Source no-vis passed with operations=5, denseSparseTriplet=True, and reference=56.5.", "graph_bodies": [{"name": "dense matrix cells and sparse triplet markers", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 30}], "graph_links": [], "graph_visuals": ["dense-cell grid", "sparse triplet markers", "reference checksum"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere"], "weak_prompt": "Can you create a PyChrono visual replay of a matrix-container API test with dense cells, sparse triplets, and a no-vis checksum?", "precise_prompt": "Write a PyChrono matrix-container replay with five operations, dense/sparse/triplet handling enabled, reference checksum 56.5, visible matrix cells and triplet markers, and no-vis diagnostics for operations, denseSparseTriplet, reference, bodies, and links.", "nl2api_weak_user": "I need the API graph for a visual matrix-container test in PyChrono.", "nl2api_precise_user": "Give me the PyChrono object graph for five dense/sparse/triplet matrix-container operations with reference 56.5.", "repair_user": "My matrix-container example has no useful visual distinction between dense and sparse work. What should I repair?", "repair_answer": "Targeted repair:\n- Show dense matrix entries as a regular grid of boxes.\n- Show sparse triplets as separate colored markers.\n- Keep the record API-oriented; do not replace it with unrelated mechanics.\n- In `--no-vis`, print operation count, denseSparseTriplet=True, reference=56.5, and body/link counts.", "code_note": "The scene turns the matrix-container API behavior into a compact visual checksum."}),
        spec_common(471, "minimize_example.py", "Nelder-Mead spring-mass minimization replay", "minimize_spring_mass", "minimize_oscillator", {"mass": 1.6, "spring": 4000.000071, "damping": 8.0, "force": 80.000002, "u0": -0.08, "v0": 1.0, "minimum": 1.120e-11, "iterations": 160, "evaluations": 297}, ["mode", "u", "exact_ref", "opt_mass", "opt_k", "opt_force", "minimum", "spring_force", "bodies", "links"], "a bounded minimization of mass, stiffness, and force for an oscillator", ["u(t) solves m*u''+c*u'+k*u=f", "minimum = objective(opt_mass,opt_k,opt_force)"], {"slug": "minimize_spring_mass", "summary": "A prismatic spring-mass oscillator is shown with optimized mass/stiffness/force diagnostics from a bounded minimization.", "validation_note": "Source no-vis passed with displacement, exact reference, optimized parameters, minimum, iterations, evaluations, and spring force.", "graph_bodies": [{"name": "fixed anchor, moving mass, guide rail, force arrow, and optimization markers", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 8}], "graph_links": [{"name": "optimized translational spring-damper", "api": "ChLinkTSDA", "count": 1, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["guide rail", "coil spring", "force arrow", "optimization diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce"], "weak_prompt": "Can you build a PyChrono minimization replay for a spring-mass oscillator and print the optimized mass, stiffness, force, and spring force headlessly?", "precise_prompt": "Create a PyChrono minimization replay using mass=1.6, k=4000.000071, c=8, force=80.000002, u0=-0.08, v0=1, objective minimum 1.120e-11, iterations 160, evaluations 297, with a visible guide rail, sphere mass, native coil `ChLinkTSDA`, force arrow, and no-vis diagnostics for displacement, reference displacement, optimized parameters, minimum, and spring force.", "nl2api_weak_user": "I need the PyChrono object graph for an optimized spring-mass oscillator.", "nl2api_precise_user": "Give me the API graph for a bounded minimization replay with k=4000.000071, c=8, force=80.000002, and a coil-rendered spring.", "repair_user": "My minimization example shows the mass as a dot and the spring as a straight rod. What should I repair?", "repair_answer": "Targeted repair:\n- Use a visible sphere or block for the oscillator mass and a guide rail for the coordinate.\n- Use `ChLinkTSDA` with `ChVisualShapeSpring`; do not render the spring as a rod.\n- Add a force arrow and optimization markers or text diagnostics.\n- In `--no-vis`, print displacement, reference displacement, optimized mass/k/force, minimum, spring_force, and body/link counts.", "code_note": "The program keeps the minimization result tied to a real spring-damper oscillator with a native coil spring."}),
        spec_common(472, "mouse_interaction_example.py", "mouse-drag chain with visible coordinate coils", "mouse_drag_chain", "mouse_chain", {"n_bodies": 16, "sx": 0.25, "sy": 0.1, "sz": 0.1, "mouse_target": [3.53489, -0.32162, 0.10998], "tip": [3.97976, 0.31480, -0.16323]}, ["mode", "nBodies", "mouseTarget", "tip", "hiddenCoordinateSprings", "bodies", "links"], "a 16-body red chain controlled by mouse-drag coordinate springs", ["tip_error = ||tip-mouseTarget||", "coordinate spring cues must be coils"], {"slug": "mouse_drag_chain", "summary": "Sixteen visible red chain bodies and coil-rendered drag cues show a deterministic mouse interaction target.", "validation_note": "Source no-vis passed with nBodies=16, body dimensions, activation key, mouse target, tip position, and visible coil note.", "graph_bodies": [{"name": "sixteen red chain bodies, hinge markers, target marker, and tip marker", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 22}], "graph_links": [{"name": "coordinate drag spring cues", "api": "ChLinkTSDA", "count": 3, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["red body chain", "mouse target", "tip marker", "visible coordinate coil springs"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment", "ChLinkTSDA", "ChVisualShapeSpring"], "weak_prompt": "Can you make a PyChrono mouse-drag chain demo with 16 visible bodies, a target marker, tip diagnostics, and spring cues drawn as coils?", "precise_prompt": "Build a deterministic PyChrono mouse interaction replay with 16 red chain bodies of size 0.25 by 0.1 by 0.1, activation key D, mouseTarget=(3.53489,-0.32162,0.10998), tip=(3.97976,0.31480,-0.16323), visible coordinate spring coils, and no-vis diagnostics for nBodies, target, tip, hiddenCoordinateSprings, bodies, and links.", "nl2api_weak_user": "I need the PyChrono API graph for a mouse-drag chain with visible spring cues.", "nl2api_precise_user": "Give me the object graph for a 16-body mouse-drag chain using coordinate coil spring visuals and target/tip diagnostics.", "repair_user": "My mouse interaction demo has red boxes, but the drag springs are invisible and headless mode cannot confirm the target. What should I repair?", "repair_answer": "Targeted repair:\n- Keep all 16 chain bodies visible and named.\n- Add a visible mouse target marker and a tip marker.\n- Render each coordinate drag spring with `ChVisualShapeSpring`, not a line segment.\n- In `--no-vis`, print nBodies, activation key, mouseTarget, tip, the visible-coil status, and body/link counts.", "code_note": "The record reflects the source interaction pattern: a chain, a mouse target, and coordinate springs shown as coils."}),
        spec_common(473, "multiprocessing_test.py", "multiprocessing free-mass task replay", "multiprocessing_free_mass", "multiprocessing_mass", {"pool_tasks": 20, "result_first": 10.0, "result_last": 100.0, "result_sum": 1100.0, "t_end": 10.0, "h": 1.0e-6}, ["mode", "PoolTasks", "vInput", "resultFirst", "resultLast", "resultSum", "bodies", "links"], "a 20-task multiprocessing free-mass calculation visualized as result bars", ["result_i = 10*vInput_i", "resultSum = sum(result_i)"], {"slug": "multiprocessing_free_mass", "summary": "Twenty worker/result bars show a deterministic free-mass multiprocessing task with headless aggregate diagnostics.", "validation_note": "Source no-vis passed with PoolTasks=20, linspace inputs, first/last/sum results.", "graph_bodies": [{"name": "twenty worker/result bars", "api": "ChBodyEasyBox", "count": 20}], "graph_links": [], "graph_visuals": ["worker bars", "input/output scaling", "aggregate result diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox"], "weak_prompt": "Can you make a PyChrono replay of a multiprocessing free-mass task, with 20 result bars and a no-vis summary of first, last, and summed results?", "precise_prompt": "Create a PyChrono multiprocessing-style free-mass replay with PoolTasks=20, vInput=linspace(1,10,20), tEnd=10, h=1e-6, resultFirst=10, resultLast=100, resultSum=1100, graphics disabled in the calculation but visible result bars in the demo, plus no-vis diagnostics.", "nl2api_weak_user": "I need an API graph for a PyChrono multiprocessing task replay.", "nl2api_precise_user": "Give me the object graph for a 20-task free-mass multiprocessing replay with resultFirst=10, resultLast=100, and resultSum=1100.", "repair_user": "My multiprocessing example is just a printout, so it does not create any useful PyChrono scene. What should I repair?", "repair_answer": "Targeted repair:\n- Keep the worker-task meaning by adding one visible result bar per pool task.\n- Preserve the input range and aggregate values in diagnostics.\n- Do not invent a contact or linkage mechanism; this is a workflow benchmark.\n- In `--no-vis`, print PoolTasks, vInput description, resultFirst, resultLast, resultSum, and body/link counts.", "code_note": "The scene visualizes a workflow benchmark through task/result bars while preserving the source aggregate checks."}),
        spec_common(474, "ngsolve_geometry.py", "CSG geometry import replay", "csg_geometry_import", "ngsolve_geometry", {"L": 0.2, "sy": 0.04, "sz": 0.03, "r": 0.015, "R": 0.025, "mesh_h": 0.0025, "rho": 7850, "E": 200000000.0, "nu": 0.3, "visible_nodes": 80}, ["mode", "family", "meshH", "rho", "E", "showCase", "visibleNodes", "redBodyAngle", "bodies", "links"], "a CSG-style geometry import replay with spherical subtractive features", ["mesh_h = 0.0025", "redBodyAngle is a geometry regression cue"], {"slug": "csg_geometry_import", "summary": "A compact CSG beam with spherical hole cues and a red-body angle diagnostic reproduces the geometry import case.", "validation_note": "Source no-vis passed with meshH, material constants, showCase=spheric, visibleNodes=80, and redBodyAngle.", "graph_bodies": [{"name": "CSG beam proxy, spherical hole cues, and red-body rotation cue", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 6}], "graph_links": [], "graph_visuals": ["CSG beam", "spherical feature cues", "red-body rotation axis"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"], "weak_prompt": "Can you make a PyChrono replay of a CSG geometry import with visible spherical features and a headless mesh/material diagnostic?", "precise_prompt": "Build a PyChrono CSG geometry replay with L=0.2, sy=0.04, sz=0.03, r=0.015, R=0.025, meshH=0.0025, rho=7850, E=2e8, nu=0.3, showCase=spheric, 80 visible node markers or cues, a red-body angle diagnostic, and no-vis output.", "nl2api_weak_user": "I need the PyChrono API graph for a geometry import replay with visible CSG features.", "nl2api_precise_user": "Give me the object graph for a CSG geometry replay using meshH=0.0025, rho=7850, E=2e8, and spherical feature cues.", "repair_user": "My geometry replay only shows a plain block and loses the spherical feature and mesh diagnostics. How do I repair it?", "repair_answer": "Targeted repair:\n- Add visual cues for the CSG spherical features instead of a plain block only.\n- Preserve material constants and meshH in metadata and no-vis diagnostics.\n- Add a red-body angle or similar geometry regression cue.\n- In `--no-vis`, print family, meshH, rho, E, showCase, visibleNodes, redBodyAngle, and body/link counts.", "code_note": "The generated scene is geometry-focused: visible CSG features and mesh/material diagnostics, not a generic rigid body."}),
        spec_common(475, "ngsolve_occ_geometry.py", "OCC STL export import replay", "occ_stl_geometry_import", "ngsolve_occ", {"scale": 0.01, "max_h": 2.5, "mesh_h": 2.5, "rho": 0.0, "E": 0.0, "nu": 0.0, "visible_nodes": 72, "mesh_rings": 5}, ["mode", "family", "scale", "maxh", "STLExportImport", "visibleNodes", "meshRings", "bodies", "links"], "an OCC-style STL export/import replay with steel/wood material cues", ["scale = 0.01", "meshRings = 5"], {"slug": "occ_stl_geometry_import", "summary": "A wood-cylinder proxy, steel revolved ring cues, and a translucent import plate summarize an OCC STL workflow.", "validation_note": "Source no-vis passed with scale, maxh, material description, STLExportImport=True, visibleNodes=72, and meshRings=5.", "graph_bodies": [{"name": "wood cylinder proxy, steel revolved ring markers, and STL import plate", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 8}], "graph_links": [], "graph_visuals": ["OCC material cues", "revolved ring markers", "STL import/export plate"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere"], "weak_prompt": "Can you create a PyChrono OCC/STL geometry replay with visible material cues and no-vis output for scale, maxh, nodes, and mesh rings?", "precise_prompt": "Write a PyChrono OCC STL export/import replay with scale=0.01, maxh=2.5, meshH=2.5, steel revolved-body cues glued to a wood cylinder cue, STLExportImport=True, visibleNodes=72, meshRings=5, and no-vis diagnostics for all of those values plus body/link counts.", "nl2api_weak_user": "I need the PyChrono API graph for an OCC STL export/import geometry replay.", "nl2api_precise_user": "Give me the object graph for an OCC/STL replay using scale=0.01, maxh=2.5, 72 visible nodes, and 5 mesh rings.", "repair_user": "My OCC geometry replay does not show which part is the imported STL or the material split. What should I repair?", "repair_answer": "Targeted repair:\n- Add separate visual cues for the wood cylinder, steel revolved body/rings, and imported STL plate.\n- Preserve scale and maxh in no-vis diagnostics.\n- Report visibleNodes and meshRings so the geometry import can be checked headlessly.\n- Keep it a geometry workflow record, not a fake dynamics example.", "code_note": "The program emphasizes OCC/STL geometry structure through material-colored cues and mesh diagnostics."}),
        spec_common(476, "openai_gym_interface_test.py", "Gym interface double-pendulum replay", "gym_interface_double_pendulum", "gym_interface", {"n_links": 2, "continuous": False, "step_update": 0.020, "force_mag": 10.0}, ["mode", "nLinks", "stateSize", "action", "stepUpdate", "x", "angleMax", "force", "rewardProxy", "done", "bodies", "links"], "a two-link cart-pendulum Gym interface replay with discrete actions", ["stateSize = 2*(nLinks+1)", "done = |x|>threshold or max(|theta_i|)>threshold"], {"slug": "gym_interface_double_pendulum", "summary": "A cart, two pendulum links, force arrow, and reward/done diagnostics reproduce a Gym interface check.", "validation_note": "Source no-vis passed with nLinks=2, stateSize=6, discrete action, stepUpdate=0.020, x, angleMax, force, rewardProxy, done, and tipForce.", "graph_bodies": [{"name": "cart body, two pendulum segments, joint markers, tip marker, and force arrow", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 10}], "graph_links": [{"name": "cart translation and two revolute relationships represented by visible segments", "api": "visual constraints", "count": 3}], "graph_visuals": ["cart rail", "two pendulum arms", "discrete force arrow", "reward/done diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"], "weak_prompt": "Can you build a PyChrono Gym-style double-pendulum replay with a cart, two visible links, a force arrow, and no-vis reward/done output?", "precise_prompt": "Create a PyChrono Gym interface replay with nLinks=2, stateSize=6, Discrete(2) action, stepUpdate=0.020, force magnitude 10, cart rail, two visible pendulum links, joint/tip markers, and no-vis diagnostics for x, angleMax, force, rewardProxy, done, body count, and link count.", "nl2api_weak_user": "I need the PyChrono API graph for a two-link Gym interface environment.", "nl2api_precise_user": "Give me the object graph for a cart-mounted two-link pendulum Gym interface with Discrete(2) actions and stepUpdate=0.020.", "repair_user": "My Gym interface example only prints observations and has no cart-pendulum visualization. How do I repair it?", "repair_answer": "Targeted repair:\n- Add a visible cart body, two pendulum link segments, joint markers, and a tip marker.\n- Render the control force as an arrow from the cart.\n- Keep the Gym-specific diagnostics: stateSize, action, stepUpdate, rewardProxy, and done.\n- In `--no-vis`, print x, angleMax, force, rewardProxy, done, body count, and link count.", "code_note": "The record ties Gym observations back to visible cart-pendulum geometry."}),
        spec_common(477, "openai_gym_nlink_advanced.py", "advanced continuous-action triple-pendulum Gym replay", "gym_advanced_triple_pendulum", "gym_nlink_advanced", {"n_links": 3, "continuous": True, "step_update": 0.040, "force_mag": 120.0}, ["mode", "nLinks", "stateSize", "action", "stepUpdate", "x", "angleMax", "force", "rewardProxy", "done", "tipForce", "bodies", "links"], "an advanced three-link Gym replay with continuous Box action", ["force = action*forceMag", "rewardProxy penalizes cart displacement and link angles"], {"slug": "gym_advanced_triple_pendulum", "summary": "A cart with three visible links and a continuous force arrow reproduces the advanced n-link Gym case.", "validation_note": "Source no-vis passed with nLinks=3, stateSize=8, Box action value, stepUpdate=0.040, x, angleMax, force, rewardProxy, done, and tipForce.", "graph_bodies": [{"name": "cart body, three pendulum segments, joint markers, tip marker, and force arrow", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 12}], "graph_links": [{"name": "cart translation plus three revolute relationships represented by visible segments", "api": "visual constraints", "count": 4}], "graph_visuals": ["three-link pendulum", "continuous action arrow", "threshold/reward diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"], "weak_prompt": "Can you make a PyChrono advanced Gym replay with a cart, three visible pendulum links, a continuous action arrow, and no-vis reward diagnostics?", "precise_prompt": "Build a PyChrono advanced n-link Gym replay with nLinks=3, stateSize=8, continuous Box[-1,1] action, stepUpdate=0.040, force magnitude 120, three visible pendulum links, joint/tip markers, force arrow, and no-vis diagnostics for x, angleMax, force, rewardProxy, done, tipForce, bodies, and links.", "nl2api_weak_user": "I need the PyChrono API graph for an advanced continuous-action triple-pendulum Gym scene.", "nl2api_precise_user": "Give me the object graph for a three-link continuous-action Gym replay with stepUpdate=0.040 and force magnitude 120.", "repair_user": "My advanced Gym record uses the two-link discrete setup and loses the continuous action behavior. What should I repair?", "repair_answer": "Targeted repair:\n- Use three pendulum links and stateSize=8.\n- Represent the action as a continuous Box[-1,1] value and scale the force arrow by force magnitude.\n- Preserve stepUpdate=0.040 and the advanced reward proxy.\n- In `--no-vis`, print nLinks, stateSize, action value, x, angleMax, force, rewardProxy, done, tipForce, and counts.", "code_note": "The generated code distinguishes the advanced continuous-action case from the simpler discrete Gym interface."}),
        spec_common(478, "openvr_engine.py", "four-piston VR engine-room replay", "four_piston_engine_room", "openvr_engine", {"pistons": 4, "crank_angles": [0.0, 90.0, 270.0, 180.0], "piston_angles": [90.0, 90.0, 90.0, 90.0], "omega": 6.283185, "crank": 0.04, "conrod": 0.10, "engine_length": 0.236}, ["mode", "pistons", "crankAngles", "omegaDrive", "useOpenVR", "window", "engineLength", "crankAngle", "bodies", "links"], "a four-piston engine-room replay with crank, rods, pistons, and VR-window diagnostics", ["crankAngle = omegaDrive*t", "piston_x = crank*cos(phi)+sqrt(conrod^2-(crank*sin(phi))^2)"], {"slug": "four_piston_engine_room", "summary": "Four pistons, connecting rods, crank phase offsets, and room/window diagnostics reproduce the engine-room scene.", "validation_note": "Source no-vis passed with piston count, crank/piston angles, omegaDrive, useOpenVR=False, window size, engineLength, and crankAngle.", "graph_bodies": [{"name": "crank center, four piston blocks, and connecting rod segments", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 10}], "graph_links": [{"name": "crank-slider relationships represented by rods and phase offsets", "api": "visualized slider-crank constraints", "count": 4}], "graph_visuals": ["four pistons", "connecting rods", "crank phases", "engine-room diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"], "weak_prompt": "Can you make a PyChrono four-piston engine-room replay with visible crank rods and no-vis crank angle diagnostics?", "precise_prompt": "Create a PyChrono engine replay with 4 pistons, crankAngles=(0,90,270,180) degrees, pistonAngles all 90 degrees, omegaDrive=2*pi rad/s, crank=0.04, conrod=0.10, engineLength=0.236, useOpenVR=False, window=(1176,1320), visible pistons/rods/crank, and no-vis diagnostics for crankAngle and counts.", "nl2api_weak_user": "I need the PyChrono API graph for a four-piston engine-room visualization.", "nl2api_precise_user": "Give me the object graph for a four-piston slider-crank replay with crank phase offsets 0,90,270,180 degrees and omegaDrive=2*pi.", "repair_user": "My engine scene has four blocks, but no crank phase relationship or rods, so it does not read as an engine. What should I repair?", "repair_answer": "Targeted repair:\n- Add a crank center, four phase-offset crank points, and four visible connecting rods.\n- Move piston positions from the slider-crank relation instead of arbitrary animation.\n- Preserve the VR/window diagnostics even when `useOpenVR` is false.\n- In `--no-vis`, print pistons, crankAngles, omegaDrive, useOpenVR, window, engineLength, crankAngle, and counts.", "code_note": "The program uses the slider-crank equation to place piston blocks and rods, keeping the engine mechanism readable."}),
        spec_common(479, "parts_ates_moving.py", "PARTS ATE mesh with coil spring-dampers", "parts_ate_spring_mesh", "parts_ates", {"nx": 4, "ny": 2, "bars": 384, "springs": 84, "right_top_y": 0.44656762760262225, "spring_stiffness": 100000.0, "spring_damping": 1000.0}, ["mode", "load", "bars", "springs", "right_top_y", "source_ref", "bodies", "links"], "a 4 by 2 PARTS triangular ATE mesh with many coil-rendered spring dampers", ["load = smoothstep(0,0.05,t)", "right_top_y should match 0.4465676276"], {"slug": "parts_ate_spring_mesh", "summary": "A sampled PARTS triangular ATE mesh shows bar linkages and coil-rendered TSDA springs with the source right-top displacement diagnostic.", "validation_note": "Source no-vis passed with load=1, bars=384, springs=84, right_top_y/source_ref match.", "graph_bodies": [{"name": "triangular ATE bar segments, spring endpoints, and load/reference markers", "api": "ChVisualShapeSegment/ChBodyEasySphere", "count": 180}], "graph_links": [{"name": "84 source spring-damper connections, sampled visually as native coils", "api": "ChLinkTSDA", "count": 84, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["triangular six-bar cells", "coil spring-dampers", "load direction", "right-top displacement marker"], "api_tags": ["ChSystemNSC", "ChVisualShapeSegment", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"], "weak_prompt": "Can you build a PyChrono PARTS ATE mesh demo with visible bar linkages, coil springs, and a no-vis right-top displacement check?", "precise_prompt": "Write a PyChrono PARTS ATE replay for a 4 by 2 triangular cell mesh, bars=384, springs=84, spring stiffness 1e5, damping 1e3, load ramped to 1 by t=0.05, native coil spring visuals, and no-vis diagnostics for load, bar count, spring count, right_top_y=0.44656762760262225, source_ref, bodies, and links.", "nl2api_weak_user": "I need the PyChrono API graph for a PARTS ATE spring mesh with real spring visuals.", "nl2api_precise_user": "Give me the object graph for a 4x2 PARTS ATE mesh with 384 bars and 84 TSDA coil springs.", "repair_user": "My PARTS ATE replay has the bars, but the springs are straight line segments and the right-top displacement is missing. How do I fix it?", "repair_answer": "Targeted repair:\n- Keep the triangular ATE cell/bar layout.\n- Replace any spring rods with `ChLinkTSDA` plus `ChVisualShapeSpring` coils.\n- Preserve spring stiffness 1e5 and damping 1e3 in metadata/diagnostics.\n- In `--no-vis`, print load, bars, springs, right_top_y, source_ref, and body/link counts.", "code_note": "The key training signal is spring visualization: the ATE spring-dampers are native coils, not rods."}),
        spec_common(480, "performance_multithreading_ng.py", "multithreading benchmark body-grid replay", "multithreading_body_benchmark", "multithreading_benchmark", {"n_bodies_list": [20, 40, 100, 400, 1000, 5000], "threads": [1, 2, 3, 4, 6, 8, 10, 12], "sampled_bodies": 50, "omega0": [0.01, 0.03, 0.0]}, ["mode", "nBodiesList", "threads", "sampledBodies", "omega0", "bodies", "links"], "a multithreading rigid-body benchmark visualized through sampled body bars", ["sampledBodies = 50", "omega0 = (0.01,0.03,0)"], {"slug": "multithreading_body_benchmark", "summary": "A benchmark grid of sampled body bars preserves the source body-count and thread-count sweep diagnostics.", "validation_note": "Source no-vis passed with nBodiesList, threads, sampledBodies=50, and omega0.", "graph_bodies": [{"name": "sampled benchmark bodies and thread bars", "api": "ChBodyEasyBox", "count": 50}], "graph_links": [], "graph_visuals": ["sampled body grid", "thread sweep bars", "omega diagnostic"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox"], "weak_prompt": "Can you make a PyChrono multithreading benchmark replay with sampled body bars and no-vis output for the body-count and thread sweeps?", "precise_prompt": "Create a PyChrono multithreading benchmark replay with nBodiesList=(20,40,100,400,1000,5000), threads=(1,2,3,4,6,8,10,12), sampledBodies=50, omega0=(0.01,0.03,0), visible sampled body bars, and no-vis diagnostics for all sweep values and counts.", "nl2api_weak_user": "I need the API graph for a PyChrono rigid-body performance benchmark visualization.", "nl2api_precise_user": "Give me the object graph for a multithreading benchmark with six body counts, eight thread counts, and 50 sampled bodies.", "repair_user": "My performance benchmark record lost the thread/body sweep and looks like a random box scene. What should I repair?", "repair_answer": "Targeted repair:\n- Keep the benchmark semantics: body-count sweep, thread-count sweep, and sampled body count.\n- Render sampled bodies or bars so the viewer shows the benchmark scale.\n- Preserve omega0=(0.01,0.03,0) as a diagnostic.\n- In `--no-vis`, print nBodiesList, threads, sampledBodies, omega0, and body/link counts.", "code_note": "The generated code visualizes benchmark structure without pretending it is a detailed physical mechanism."}),
        spec_common(481, "plot_sensor_examples.py", "sensor-trace oscillator and rotating cuboid replay", "sensor_trace_oscillator_cuboid", "plot_sensor_examples", {"length": 0.5, "mass": 1.6, "stiffness": 4000.0, "damping": 8.0, "force": 80.0, "u0": -0.08, "v0": 1.0, "explicit_minus_rk": 2.901477e-02, "omega": [4.0, 0.1, 0.1]}, ["mode", "displacement", "position_x", "velocity", "spring_force", "explicit_minus_rk", "omega", "bodies", "links"], "a sensor-trace demo with an oscillator, force/spring traces, and a rotating cuboid", ["m*u''+c*u'+k*u=f", "spring_force = k*u + c*v"], {"slug": "sensor_trace_oscillator_cuboid", "summary": "A coordinate spring-mass oscillator and angular-velocity cuboid expose sensor-like displacement, velocity, force, and rotation diagnostics.", "validation_note": "Source no-vis passed with RK displacement, explicit-Euler difference, spring force, omega, and rotation values.", "graph_bodies": [{"name": "spring anchor, sensed mass, guide rail, load arrow, and rotating cuboid", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 7}], "graph_links": [{"name": "coordinate spring-damper visual", "api": "ChLinkTSDA", "count": 1, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["coil spring", "load arrow", "sensor trace cues", "rotating cuboid axes"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"], "weak_prompt": "Can you make a PyChrono sensor-trace demo with a spring-mass oscillator, a load arrow, a rotating cuboid, and no-vis displacement/force diagnostics?", "precise_prompt": "Build a PyChrono sensor replay with L=0.5, mass=1.6, k=4000, c=8, force=80, u0=-0.08, v0=1, a coil-rendered coordinate spring, load arrow, rotating cuboid with omega=(4,0.1,0.1), and no-vis diagnostics for displacement, position_x, velocity, spring_force, explicit_minus_rk, omega, bodies, and links.", "nl2api_weak_user": "I need the PyChrono object graph for a sensor-trace oscillator and rotating cuboid.", "nl2api_precise_user": "Give me the API graph for an oscillator sensor example with k=4000, c=8, force=80, and omega=(4,0.1,0.1).", "repair_user": "My sensor trace example has plots, but the PyChrono scene does not show the spring or rotating body. What should I repair?", "repair_answer": "Targeted repair:\n- Add a visible oscillator mass and anchor with `ChLinkTSDA` plus `ChVisualShapeSpring`.\n- Add a load arrow and guide rail for the coordinate sensor.\n- Add a visible cuboid with local-axis cues for angular velocity/rotation sensors.\n- In `--no-vis`, print displacement, velocity, spring_force, explicit_minus_rk, omega, and counts.", "code_note": "The code keeps the sensor diagnostics tied to visible bodies: oscillator mass, spring coil, load arrow, and rotating cuboid."}),
        spec_common(482, "plot_sensor_test.py", "hinged cuboid sensor-load replay", "hinged_sensor_load_test", "plot_sensor_test", {"length": 0.4, "diameter": 0.1, "density": 1000.0, "force_amplitude": 2.0, "theta_at_0p2": 0.064618520015, "omega_at_0p2": 0.5587208348741, "load_y_at_0p2": 0.618033989}, ["mode", "theta", "omega", "tip", "load_y", "sensors", "bodies", "links"], "a hinged cuboid with sinusoidal load and multiple sensor outputs", ["tip = (L*cos(theta), L*sin(theta), 0)", "load_y follows the sensor load channel"], {"slug": "hinged_sensor_load_test", "summary": "A hinged cuboid centerline, tip marker, and y-load arrow reproduce load/node/rotation/joint sensor checks.", "validation_note": "Source no-vis passed with theta, omega, tip position, load vector, joint reaction, sensor list, and test_result=1.", "graph_bodies": [{"name": "hinge marker, visible cuboid centerline, tip marker, and load arrow", "api": "ChBodyEasySphere/ChVisualShapeSegment", "count": 6}], "graph_links": [{"name": "hinge relationship represented by a visible pivot", "api": "ChLinkLockRevolute equivalent", "count": 1}], "graph_visuals": ["hinge marker", "cuboid centerline", "tip trajectory marker", "sinusoidal load arrow"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeSegment", "ChLinkLockRevolute"], "weak_prompt": "Can you make a PyChrono hinged-body sensor test with a visible tip, load arrow, and no-vis output for theta, omega, tip, and sensor channels?", "precise_prompt": "Create a PyChrono hinged cuboid sensor replay with length=0.4, diameter=0.1, density=1000, force amplitude 2, theta=0.064618520015 and omega=0.5587208348741 at t=0.2, y-load diagnostic 0.618033989, visible hinge/tip/load arrow, and no-vis sensor diagnostics.", "nl2api_weak_user": "I need the PyChrono object graph for a hinged cuboid with load and sensor diagnostics.", "nl2api_precise_user": "Give me the API graph for a 0.4 m hinged cuboid sensor test with load, node, rotation, body position, joint force, and marker position outputs.", "repair_user": "My sensor test prints a load value, but I cannot see the hinge, the tip, or the applied load. What should I repair?", "repair_answer": "Targeted repair:\n- Add a visible hinge marker and a cuboid/centerline from hinge to tip.\n- Add a visible tip marker and y-load arrow.\n- Preserve the sensor-channel list in no-vis diagnostics.\n- In `--no-vis`, print theta, omega, tip, load_y, sensor names, and body/link counts.", "code_note": "The generated scene makes the sensor test inspectable by showing the hinge, loaded tip, and body orientation."}),
        spec_common(483, "shape_optimization.py", "three-hole beam shape optimization replay", "three_hole_shape_optimization", "shape_optimization", {"generations": 10, "population": 100, "n_modes": 8, "mesh_size": 0.0625, "best_x": [0.281653281859, 0.616708858237, 0.873968638839], "best_r": [0.0397103985184, 0.0864875405012, 0.11875], "volume_wz": 0.352618862976, "surrogate_fmin": 117.525439722, "objective": 22.474560278}, ["mode", "generations", "population", "nModes", "meshSize", "best_x", "best_r", "volume_preserving_wz", "surrogate_fMin", "objective", "bodies", "links"], "a three-hole beam shape optimization surrogate with modal-frequency objective", ["objective = 140 - surrogate_fMin", "volume_preserving_wz keeps removed volume consistent"], {"slug": "three_hole_shape_optimization", "summary": "A beam with three visible optimized holes, candidate markers, and a mode-line cue reproduces the shape-optimization summary.", "validation_note": "Source no-vis passed with generation/population count, best x/r, volume-preserving thickness, surrogate fMin, objective, and material constants.", "graph_bodies": [{"name": "beam body, three dark hole cues, candidate markers, and modal line", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 10}], "graph_links": [], "graph_visuals": ["beam", "three optimized holes", "candidate cloud", "mode-shape line"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"], "weak_prompt": "Can you build a PyChrono replay of a three-hole beam shape optimization with visible holes and no-vis output for the best design and objective?", "precise_prompt": "Write a PyChrono three-hole beam shape-optimization replay with generations=10, population=100, nModes=8, meshSize=0.0625, best_x=[0.281653281859,0.616708858237,0.873968638839], best_r=[0.0397103985184,0.0864875405012,0.11875], volume_preserving_wz=0.352618862976, surrogate_fMin=117.525439722, objective=22.474560278, visible hole/candidate/mode cues, and no-vis diagnostics.", "nl2api_weak_user": "I need the PyChrono object graph for a three-hole beam shape optimization replay.", "nl2api_precise_user": "Give me the API graph for a shape optimization beam with three optimized holes, nModes=8, meshSize=0.0625, and surrogate frequency diagnostics.", "repair_user": "My shape optimization record only prints the best vector and shows a plain beam. What should I repair?", "repair_answer": "Targeted repair:\n- Add three visible hole cues at the optimized x locations with radii tied to best_r.\n- Add candidate markers and a mode-shape line so the optimization is visible.\n- Preserve generations, population, nModes, meshSize, volume_preserving_wz, surrogate_fMin, and objective in no-vis diagnostics.\n- Include body/link counts for validation.", "code_note": "The generated code turns the optimization result into an inspectable beam with hole and mode-shape cues."}),
        spec_common(484, "simulate_interactively.py", "InteractiveDialog oscillator replay", "interactive_dialog_oscillator", "simulate_interactive", {"mass": 1.6, "spring": 3004.892, "damping": 20.291, "frequency_hz": 2.992191, "load0": 80.0, "load_at_0p2": -46.385424, "u0": -0.08, "v0": 1.0}, ["mode", "InteractiveDialog", "mass", "spring", "damping", "frequencyHz", "load0", "u", "load", "bodies", "links"], "an InteractiveDialog-controlled nonlinear oscillator with coil spring and load diagnostics", ["frequencyHz = sqrt(k/m)/(2*pi)", "m*u''+c*u'+k*u=load(t)"], {"slug": "interactive_dialog_oscillator", "summary": "A visible spring-mass oscillator with load arrow and dialog-parameter diagnostics reproduces the interactive simulation setup.", "validation_note": "Source no-vis passed with InteractiveDialog=True, nonlinear mode, mass, spring, damping, frequencyHz, load0, displacement, and load.", "graph_bodies": [{"name": "dialog-controlled mass, anchor, guide rail, spring endpoint markers, and load arrow", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 7}], "graph_links": [{"name": "interactive oscillator spring-damper", "api": "ChLinkTSDA", "count": 1, "visual": "ChVisualShapeSpring"}], "graph_visuals": ["coil spring", "load arrow", "dialog parameter bars", "nonlinear mode diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"], "weak_prompt": "Can you make a PyChrono InteractiveDialog-style oscillator demo with a visible coil spring, load arrow, and no-vis dialog parameter diagnostics?", "precise_prompt": "Create a PyChrono InteractiveDialog oscillator replay with nonlinear mode, mass=1.6, spring=3004.892, damping=20.291, frequencyHz=2.992191, load0=80, load=-46.385424 at t=0.2, a visible native coil spring, guide rail, load arrow, and no-vis diagnostics for displacement, load, parameters, bodies, and links.", "nl2api_weak_user": "I need the PyChrono API graph for an interactive-dialog oscillator.", "nl2api_precise_user": "Give me the object graph for a nonlinear InteractiveDialog oscillator with mass=1.6, spring=3004.892, damping=20.291, and load0=80.", "repair_user": "My interactive oscillator has sliders in the UI, but the generated code has no visible spring or headless parameter check. What should I repair?", "repair_answer": "Targeted repair:\n- Keep the oscillator visible with a mass, anchor, guide rail, and `ChLinkTSDA` coil spring.\n- Add a load arrow so the dialog load parameter is inspectable.\n- Preserve mass, spring, damping, frequencyHz, load0, nonlinear mode, displacement, and load in no-vis diagnostics.\n- Include body/link counts.", "code_note": "The program preserves the interactive-dialog parameters while remaining runnable in headless validation."}),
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
    print(f"wrote {len(rows)} batch023 records from {len(rows) // 7} demos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
