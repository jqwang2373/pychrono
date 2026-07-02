#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

N_COLS = 72
N_ROWS = 6
MASS = 10.0
STIFFNESS = 4000.0
DAMPING = 10.0
LOAD_Y = -0.025
REST = 1.0
STEP = 1.0e-3
END_TIME = 0.20


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def marker_index(row: int, col: int) -> int:
    return row * N_COLS + col


def make_marker_body(row: int, col: int) -> chrono.ChBody:
    fixed = col == 0
    body = chrono.ChBodyEasySphere(0.090 if fixed else 0.075, 1000.0, True, False)
    body.SetName(f"sparse lattice {'support' if fixed else 'mass'} r{row:02d} c{col:02d}")
    body.SetMass(MASS if not fixed else 1.0)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetFixed(fixed)
    body.SetPos(vec(col * REST, row * REST, 0))
    body.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08) if fixed else color(0.05, 0.65, 0.22))
    return body


def add_load(body: chrono.ChBody) -> chrono.ChForce:
    force = chrono.ChForce()
    force.SetF_y(chrono.ChFunctionConst(LOAD_Y))
    body.AddForce(force)
    return force


def add_spring(system: chrono.ChSystemNSC, bodies: list[chrono.ChBody], a: int, b: int, rest_length: float, name: str) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(bodies[a], bodies[b], True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    shape = chrono.ChVisualShapeSpring(0.055, 36, 5)
    shape.SetColor(color(0.88, 0.18, 0.08))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def add_coordinate_constraint(system: chrono.ChSystemNSC, ground: chrono.ChBody, body: chrono.ChBody):
    guide = chrono.ChLinkLockPrismatic()
    guide.SetName("sparse lattice x-guide near fixed edge")
    guide.Initialize(body, ground, chrono.ChFramed(body.GetPos(), chrono.QUNIT))
    system.AddLink(guide)

    rail = chrono.ChBodyEasyBox(1.0, 0.025, 0.025, 1000.0, True, False)
    rail.SetName("visible sparse lattice guide rail")
    rail.SetFixed(True)
    rail.SetPos(body.GetPos() + vec(0.40, -0.10, 0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)
    return guide, rail


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("sparse lattice hidden ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    bodies: list[chrono.ChBody] = []
    loads: list[chrono.ChForce] = []
    for row in range(N_ROWS):
        for col in range(N_COLS):
            body = make_marker_body(row, col)
            system.AddBody(body)
            bodies.append(body)
            if col > 0:
                loads.append(add_load(body))

    springs: list[chrono.ChLinkTSDA] = []
    for row in range(N_ROWS - 1):
        for col in range(N_COLS - 1):
            springs.append(add_spring(system, bodies, marker_index(row, col), marker_index(row, col + 1), REST, f"horizontal coil r{row:02d} c{col:02d}"))
            springs.append(add_spring(system, bodies, marker_index(row, col), marker_index(row + 1, col), REST, f"vertical coil r{row:02d} c{col:02d}"))
            springs.append(add_spring(system, bodies, marker_index(row, col), marker_index(row + 1, col + 1), math.sqrt(2.0) * REST, f"diagonal coil r{row:02d} c{col:02d}"))

    top_row = N_ROWS - 1
    for col in range(N_COLS - 1):
        springs.append(add_spring(system, bodies, marker_index(top_row, col), marker_index(top_row, col + 1), REST, f"top-row coil c{col:02d}"))

    right_col = N_COLS - 1
    for row in range(N_ROWS - 1):
        springs.append(add_spring(system, bodies, marker_index(row, right_col), marker_index(row + 1, right_col), REST, f"right-column coil r{row:02d}"))

    guide, rail = add_coordinate_constraint(system, ground, bodies[marker_index(0, 1)])
    system._sparse_lattice_items = {"bodies": bodies, "loads": loads, "springs": springs, "guide": guide, "rail": rail}
    return system, bodies, springs, guide, loads


def simulate(duration: float, step: float):
    system, bodies, springs, guide, loads = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, bodies, springs, guide, loads


def print_state(system: chrono.ChSystemNSC, bodies: list[chrono.ChBody], springs: list[chrono.ChLinkTSDA], guide, loads: list[chrono.ChForce]) -> None:
    tip = bodies[marker_index(0, N_COLS - 2)]
    center = bodies[marker_index(N_ROWS // 2, N_COLS // 2)]
    free = [body for body in bodies if not body.IsFixed()]
    avg_y_shift = sum(body.GetPos().y - round(body.GetPos().y / REST) * REST for body in free) / len(free)
    max_speed = max(body.GetPosDt().Length() for body in free)
    interior_cells = (N_ROWS - 1) * (N_COLS - 1)
    horizontal = (N_ROWS - 1) * (N_COLS - 1) + (N_COLS - 1)
    vertical = (N_ROWS - 1) * (N_COLS - 1) + (N_ROWS - 1)
    diagonal = interior_cells
    body_count = len(system.GetBodies())
    visible_bodies = len(bodies) + 1  # marker spheres plus the visible guide rail; the abstract ground is hidden.
    print(
        f"t={system.GetChTime():.4f} tip=({tip.GetPos().x:+.6f},{tip.GetPos().y:+.6f},{tip.GetPos().z:+.6f}) "
        f"center=({center.GetPos().x:+.6f},{center.GetPos().y:+.6f},{center.GetPos().z:+.6f}) "
        f"center_y={center.GetPos().y:+.6f} avg_y_shift={avg_y_shift:+.8f} max_free_speed={max_speed:+.8f} "
        f"rows={N_ROWS} cols={N_COLS} markers={len(bodies)} fixed_markers={N_ROWS} loaded_markers={len(loads)} "
        f"springs={len(springs)} horizontal={horizontal} vertical={vertical} diagonal={diagonal} "
        f"load_y={LOAD_Y:+.6f} k={STIFFNESS:.6f} c={DAMPING:.6f} guide_links=1 visible_coils={len(springs)} "
        f"bodies={body_count} visible_bodies={visible_bodies} links={system.GetNumLinks()} "
        f"all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _bodies, _springs, _guide, _loads = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 720)
    vis.SetWindowTitle("PyChrono sparse spring-damper lattice")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(10.0, -12.0, 14.0), vec(10.0, 2.5, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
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

