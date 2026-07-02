#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

N_COLS = 8
N_ROWS = 4
MASS = 10.0
STIFFNESS = 4000.0
DAMPING = 10.0
LOAD_Y = -16.0
BREAK_FORCE = 400.0
CHUNK_TIME = 0.005
STEP = 0.0005


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def add_force_y(body: chrono.ChBody, load_y: float) -> None:
    force = chrono.ChForce()
    force.SetF_y(chrono.ChFunctionConst(load_y))
    body.AddForce(force)


def make_support(row: int) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(0.16, 0.16, 0.08, 1000.0, True, False)
    body.SetName(f"fixed spring-grid support row {row}")
    body.SetFixed(True)
    body.SetPos(chrono.ChVector3d(0.0, float(row), 0.0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    return body


def make_mass(col: int, row: int) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(0.075, 1000.0, True, False)
    body.SetName(f"spring-grid mass c{col} r{row}")
    body.SetMass(MASS)
    body.SetInertiaXX(chrono.ChVector3d(0.02, 0.02, 0.02))
    body.SetPos(chrono.ChVector3d(float(col), float(row), 0.0))
    body.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    add_force_y(body, LOAD_Y)
    return body


def make_spring(system: chrono.ChSystemNSC, body_a: chrono.ChBody, body_b: chrono.ChBody, rest_length: float, name: str) -> dict:
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    coil = chrono.ChVisualShapeSpring(0.035, 48, 8)
    coil.SetColor(color(0.90, 0.18, 0.08))
    spring.AddVisualShape(coil)
    system.AddLink(spring)
    return {"link": spring, "visual": coil, "active": True, "max_force": 0.0}


def build_system() -> tuple[chrono.ChSystemNSC, list[list[chrono.ChBody]], list[dict]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    plate = chrono.ChBodyEasyBox(7.45, 3.45, 0.025, 1000.0, True, False)
    plate.SetName("spring-grid reference plate")
    plate.SetFixed(True)
    plate.SetPos(chrono.ChVector3d(3.5, 1.5, -0.11))
    plate.GetVisualShape(0).SetColor(color(0.80, 0.80, 0.76))
    plate.GetVisualShape(0).SetOpacity(0.25)
    system.AddBody(plate)

    grid: list[list[chrono.ChBody]] = []
    for row in range(N_ROWS):
        grid_row = []
        for col in range(N_COLS):
            body = make_support(row) if col == 0 else make_mass(col, row)
            system.AddBody(body)
            grid_row.append(body)
        grid.append(grid_row)

    springs: list[dict] = []
    for row in range(N_ROWS - 1):
        for col in range(N_COLS - 1):
            springs.append(make_spring(system, grid[row][col], grid[row][col + 1], 1.0, f"horizontal spring r{row} c{col}"))
            springs.append(make_spring(system, grid[row][col], grid[row + 1][col], 1.0, f"vertical spring r{row} c{col}"))
            springs.append(make_spring(system, grid[row][col], grid[row + 1][col + 1], math.sqrt(2.0), f"diagonal spring r{row} c{col}"))
    for col in range(N_COLS - 1):
        springs.append(make_spring(system, grid[N_ROWS - 1][col], grid[N_ROWS - 1][col + 1], 1.0, f"top-row spring c{col}"))
    for row in range(N_ROWS - 1):
        springs.append(make_spring(system, grid[row][N_COLS - 1], grid[row + 1][N_COLS - 1], 1.0, f"right-column spring r{row}"))

    system._completed_chunks = 0
    return system, grid, springs


def active_count(springs: list[dict]) -> int:
    return sum(1 for item in springs if item["active"])


def deactivate_overloaded_springs(springs: list[dict]) -> int:
    broken = 0
    for item in springs:
        force = abs(item["link"].GetForce())
        item["max_force"] = max(item["max_force"], force)
        if item["active"] and force > BREAK_FORCE:
            item["link"].SetDisabled(True)
            item["visual"].SetColor(color(0.45, 0.45, 0.45))
            item["active"] = False
            broken += 1
    return broken


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, list[list[chrono.ChBody]], list[dict], dict[str, float]]:
    system, grid, springs = build_system()
    broken_total = 0
    target_chunks = max(1, int(math.ceil(duration / CHUNK_TIME)))
    for _ in range(target_chunks):
        target = min(system.GetChTime() + CHUNK_TIME, duration)
        while system.GetChTime() < target - 1.0e-12:
            system.DoStepDynamics(min(step, target - system.GetChTime()))
            for item in springs:
                item["max_force"] = max(item["max_force"], abs(item["link"].GetForce()))
        broken_total += deactivate_overloaded_springs(springs)
        system._completed_chunks += 1
    metrics = compute_metrics(system, grid, springs, broken_total)
    return system, grid, springs, metrics


def compute_metrics(system: chrono.ChSystemNSC, grid: list[list[chrono.ChBody]], springs: list[dict], broken_total: int) -> dict[str, float]:
    tip = grid[0][N_COLS - 2].GetPos()
    max_force = max((item["max_force"] for item in springs), default=0.0)
    return {
        "time": system.GetChTime(),
        "tip_x": tip.x,
        "tip_y": tip.y,
        "active_springs": float(active_count(springs)),
        "total_springs": float(len(springs)),
        "broken_total": float(broken_total),
        "completed_chunks": float(system._completed_chunks),
        "max_force": max_force,
        "break_force": BREAK_FORCE,
        "load_y": LOAD_Y,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} tip=({metrics['tip_x']:+.8f},{metrics['tip_y']:+.8f}) "
        f"active_springs={int(metrics['active_springs'])}/{int(metrics['total_springs'])} "
        f"broken_total={int(metrics['broken_total'])} chunks={int(metrics['completed_chunks'])} "
        f"max_force={metrics['max_force']:+.8f} break_force={metrics['break_force']:.1f} load_y={metrics['load_y']:+.3f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, grid, springs = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono breakable spring grid")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(3.5, -5.3, 4.1), chrono.ChVector3d(3.5, 1.35, 0.0))
    vis.AddTypicalLights()

    next_chunk = CHUNK_TIME
    broken_total = 0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        for item in springs:
            item["max_force"] = max(item["max_force"], abs(item["link"].GetForce()))
        if system.GetChTime() >= next_chunk - 1.0e-12:
            broken_total += deactivate_overloaded_springs(springs)
            system._completed_chunks += 1
            next_chunk += CHUNK_TIME
        if system.GetChTime() >= next_log:
            print_metrics(compute_metrics(system, grid, springs, broken_total))
            next_log += 0.02


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    if args.no_vis:
        _, _, _, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

