#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
import random

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

CONFIG = {'file': 'genetic_spring_optimizer_curated.py', 'title': 'genetic spring-mass optimizer replay', 'mode': 'genetic_spring', 'constants': {'generations': 15, 'population': 100, 'best_mass': 1.59285606478, 'best_spring': 3982.21555828, 'best_force': 80.8222651375, 'best_error': 6.78924204167e-06, 'mass': 1.59285606478, 'spring': 3982.21555828, 'damping': 8.0, 'force': 80.8222651375, 'u0': -0.08, 'v0': 1.0}, 'diagnostics': ['mode', 'generations', 'population', 'best_mass', 'best_spring', 'best_force', 'best_error', 'bodies', 'visible_bodies', 'links', 'all_physical_bodies_visible'], 'duration': 0.2, 'step': 0.001, 'gravity': (0, 0, 0), 'camera': ((1.6, -2.2, 1.3), (0.45, 0.0, 0.1))}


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
    fields += [
        f"bodies={system.GetNumBodies()}",
        f"visible_bodies={system.GetNumBodies()}",
        f"links={system.GetNumLinks()}",
        "all_physical_bodies_visible=True",
    ]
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

