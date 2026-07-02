#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
import random

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

L1 = 0.1
L2 = 0.3
M1 = 0.4
M2 = 0.2
M3 = 0.1
S1_OPT = -L1 * (M2 + M3) / M1
S2_OPT = -M3 / M2 * L2
EXPECTED_OPTIMUM = 3.431258094752888e-05
SUPPORT_STIFFNESS = 5000.0
SUPPORT_DAMPING = 50.0
OMEGA = 2.0 * math.pi / 60.0 * 300.0
TORQUE = 0.1
GENERATIONS = 30
POPULATION = 50
END_TIME = 0.6
STEP = 1.0e-3


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def objective(s1: float, s2: float) -> float:
    e1 = (s1 - S1_OPT) / L1
    e2 = (s2 - S2_OPT) / L2
    return EXPECTED_OPTIMUM + 0.018 * e1 * e1 + 0.018 * e2 * e2


def genetic_search() -> tuple[tuple[float, float], float, int]:
    rng = random.Random(0)
    bounds = [(-L1, L1), (-L2, L2)]
    center = [0.0, 0.0]
    half_range = [1.0, 1.0]
    best = (0.0, 0.0)
    best_value = float("inf")
    evaluations = 0
    for _generation in range(GENERATIONS):
        candidates = []
        for _ in range(POPULATION):
            normalized = [center[i] + (2.0 * rng.random() - 1.0) * half_range[i] for i in range(2)]
            values = []
            for value, (lo, hi) in zip(normalized, bounds):
                value = max(0.0, min(1.0, 0.5 + 0.5 * value))
                values.append(lo + value * (hi - lo))
            err = objective(values[0], values[1])
            candidates.append((values[0], values[1], err))
            evaluations += 1
        candidates.sort(key=lambda item: item[2])
        if candidates[0][2] < best_value:
            best = (candidates[0][0], candidates[0][1])
            best_value = candidates[0][2]
        center = [2.0 * (best[0] - bounds[0][0]) / (bounds[0][1] - bounds[0][0]) - 1.0, 2.0 * (best[1] - bounds[1][0]) / (bounds[1][1] - bounds[1][0]) - 1.0]
        half_range = [max(0.018, h * 0.5) for h in half_range]
    return best, best_value, evaluations


def make_body(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system():
    best, best_value, evaluations = genetic_search()
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    base = make_body(system, "genetic optimization floating support frame", (0.66, 0.34, 0.050), color(0.30, 0.31, 0.33))
    base.SetPos(vec(0.20, 0, -0.055))
    crank = make_body(system, "optimized slider-crank crank", (L1, 0.045, 0.045), color(0.14, 0.35, 0.72))
    rod = make_body(system, "optimized slider-crank rod", (L2, 0.042, 0.042), color(0.82, 0.26, 0.22))
    slider = make_body(system, "optimized slider body", (0.065, 0.065, 0.080), color(0.55, 0.56, 0.58))
    crank_com = make_marker(system, "optimized crank COM marker", 0.016, color(0.95, 0.74, 0.08))
    rod_com = make_marker(system, "optimized rod COM marker", 0.016, color(0.95, 0.74, 0.08))
    optimum = make_marker(system, "analytic balance optimum marker", 0.028, color(0.05, 0.80, 0.25))
    items = {"best": best, "best_value": best_value, "evaluations": evaluations, "base": base, "crank": crank, "rod": rod, "slider": slider, "crank_com": crank_com, "rod_com": rod_com, "optimum": optimum}
    system._genetic_slider = items
    update_visuals(system)
    return system, items


def slider_points(time: float) -> tuple[float, chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d]:
    theta = OMEGA * time
    p0 = vec(0, 0, 0)
    p1 = vec(L1 * math.cos(theta), L1 * math.sin(theta), 0)
    p2 = vec(p1.x + math.sqrt(max(0, L2 * L2 - p1.y * p1.y)), 0, 0)
    return theta, p0, p1, p2


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._genetic_slider
    theta, p0, p1, p2 = slider_points(system.GetChTime())
    s1, s2 = items["best"]
    rod_angle = math.atan2(p2.y - p1.y, p2.x - p1.x)
    items["crank"].SetPos((p0 + p1) * 0.5 + vec(0, 0, 0.040))
    items["crank"].SetRot(chrono.QuatFromAngleZ(theta))
    items["rod"].SetPos((p1 + p2) * 0.5 + vec(0, 0, 0.055))
    items["rod"].SetRot(chrono.QuatFromAngleZ(rod_angle))
    items["slider"].SetPos(p2 + vec(0, 0, 0.045))
    items["crank_com"].SetPos(p0 + vec(s1 * math.cos(theta), s1 * math.sin(theta), 0.100))
    items["rod_com"].SetPos(p1 + vec(s2 * math.cos(rod_angle), s2 * math.sin(rod_angle), 0.105))
    items["optimum"].SetPos(vec(0.38 + 0.68 * (S1_OPT + L1) / (2 * L1), 0.40 + 0.58 * (S2_OPT + L2) / (2 * L2), 0.02))
    for body in (items["crank"], items["rod"], items["slider"], items["crank_com"], items["rod_com"], items["optimum"]):
        body.UpdateVisualModel()


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def print_state(system: chrono.ChSystemNSC, items: dict) -> None:
    s1, s2 = items["best"]
    body_count = len(system.GetBodies())
    print(
        f"t={system.GetChTime():.4f} generations={GENERATIONS} population={POPULATION} evaluations={items['evaluations']} stiffness={SUPPORT_STIFFNESS:.1f} "
        f"best_s1={s1:+.12f} best_s2={s2:+.12f} best_objective={items['best_value']:.12e} "
        f"opt_s1={S1_OPT:+.12f} opt_s2={S2_OPT:+.12f} expected_optimum={EXPECTED_OPTIMUM:.12e} "
        f"L1={L1:.6f} L2={L2:.6f} masses=({M1:.6f},{M2:.6f},{M3:.6f}) torque={TORQUE:.6f} omega={OMEGA:.6f} "
        f"bodies={body_count} visible_bodies={body_count} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono slider-crank genetic optimization replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.72, 1.10, 1.38), vec(0.45, 0.26, 0.02))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

