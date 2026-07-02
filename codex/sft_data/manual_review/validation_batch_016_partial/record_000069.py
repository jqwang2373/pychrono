#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"


NODES_X = 6
NODES_Y = 4
REST = 1.0
MASS = 0.5
STIFFNESS = 1000.0
DAMPING = 5.0
STEP = 1.0e-3
END_TIME = 2.0


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def node_index(row: int, col: int) -> int:
    return row * NODES_X + col


def make_node(row: int, col: int) -> chrono.ChBody:
    fixed = col == 0 or col == NODES_X - 1
    body = chrono.ChBodyEasySphere(0.045 if fixed else 0.055, 1000.0, True, False)
    body.SetName(f"grid {'fixed' if fixed else 'free'} node r{row} c{col}")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetFixed(fixed)
    body.SetPos(vec(col * REST, row * REST, 0))
    body.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.085) if fixed else color(0.10, 0.35, 0.90))
    return body


def add_spring(system: chrono.ChSystemNSC, bodies: list[chrono.ChBody], a: int, b: int, rest_length: float, name: str) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(bodies[a], bodies[b], True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    shape = chrono.ChVisualShapeSpring(0.035, 70, 10)
    shape.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))

    bodies: list[chrono.ChBody] = []
    for row in range(NODES_Y):
        for col in range(NODES_X):
            body = make_node(row, col)
            system.AddBody(body)
            bodies.append(body)

    springs: list[chrono.ChLinkTSDA] = []
    for row in range(NODES_Y):
        for col in range(NODES_X - 1):
            springs.append(add_spring(system, bodies, node_index(row, col), node_index(row, col + 1), REST, f"horizontal coil r{row} c{col}"))
    for row in range(NODES_Y - 1):
        for col in range(NODES_X):
            springs.append(add_spring(system, bodies, node_index(row, col), node_index(row + 1, col), REST, f"vertical coil r{row} c{col}"))
    diagonal = math.sqrt(2.0) * REST
    for row in range(NODES_Y - 1):
        for col in range(NODES_X - 1):
            springs.append(add_spring(system, bodies, node_index(row, col), node_index(row + 1, col + 1), diagonal, f"forward diagonal coil r{row} c{col}"))
            springs.append(add_spring(system, bodies, node_index(row, col + 1), node_index(row + 1, col), diagonal, f"backward diagonal coil r{row} c{col}"))

    plate = chrono.ChBodyEasyBox((NODES_X - 1) * REST + 0.4, 0.020, 0.020, 1000.0, True, False)
    plate.SetName("fixed-column visual support rail")
    plate.SetFixed(True)
    plate.SetPos(vec(0.5 * (NODES_X - 1) * REST, -0.25, -0.08))
    plate.GetVisualShape(0).SetColor(color(0.42, 0.42, 0.42))
    system.AddBody(plate)
    return system, bodies, springs


def simulate(duration: float, step: float):
    system, bodies, springs = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, bodies, springs


def print_state(system: chrono.ChSystemNSC, bodies: list[chrono.ChBody], springs: list[chrono.ChLinkTSDA]) -> None:
    center = bodies[node_index(NODES_Y // 2, NODES_X // 2)]
    free = [body for body in bodies if not body.IsFixed()]
    avg_z = sum(body.GetPos().z for body in free) / len(free)
    min_z = min(body.GetPos().z for body in free)
    max_speed = max(body.GetPosDt().Length() for body in free)
    horizontal = NODES_Y * (NODES_X - 1)
    vertical = (NODES_Y - 1) * NODES_X
    diagonal = 2 * (NODES_Y - 1) * (NODES_X - 1)
    print(
        f"t={system.GetChTime():.4f} center=({center.GetPos().x:+.6f},{center.GetPos().y:+.6f},{center.GetPos().z:+.6f}) "
        f"avg_free_z={avg_z:+.6f} min_free_z={min_z:+.6f} max_free_speed={max_speed:+.6f} "
        f"nodes={len(bodies)} fixed_nodes={len(bodies)-len(free)} free_nodes={len(free)} "
        f"springs={len(springs)} horizontal={horizontal} vertical={vertical} diagonal={diagonal} "
        f"k={STIFFNESS:.6f} c={DAMPING:.6f} rest={REST:.6f} visible_coils={len(springs)} "
        f"bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _bodies, _springs = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono 6x4 spring-mass grid")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.5, 2.0, 8.0), vec(2.5, 1.5, 0.0))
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
