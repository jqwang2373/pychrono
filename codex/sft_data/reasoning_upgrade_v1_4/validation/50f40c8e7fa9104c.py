#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


STIFFNESS = 500.0
DAMPING_Y = STIFFNESS * 0.01
INITIAL_VY = 1000.0
MASS = 1.0
STEP = 1.0e-4
END_TIME = 0.05


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def diagonal_matrix(values: list[float]) -> chrono.ChMatrix66d:
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for i, value in enumerate(values):
        matrix.SetItem(i, i, value)
    return matrix


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("rigid-body bushing ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    anchor = chrono.ChVisualShapeSphere(0.035)
    anchor.SetColor(color(0.1, 0.1, 0.1))
    ground.AddVisualShape(anchor, chrono.ChFramed(chrono.ChVector3d(0, 0, 0)))
    system.AddBody(ground)

    body = chrono.ChBodyEasyBox(0.12, 0.12, 0.12, 1000, True, False)
    body.SetName("launched bushing body")
    body.SetMass(MASS)
    body.SetInertiaXX(chrono.ChVector3d(1, 1, 1))
    body.SetPosDt(chrono.ChVector3d(0, INITIAL_VY, 0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(body)

    k_matrix = diagonal_matrix([STIFFNESS, STIFFNESS, STIFFNESS, 0, 0, 0])
    r_matrix = diagonal_matrix([0, DAMPING_Y, 0, 0, 0, 0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName("translational bushing with y damping")
    bushing.Initialize(ground, body, chrono.ChFramed(chrono.ChVector3d(0, 0, 0)), k_matrix, r_matrix)
    system.AddLink(bushing)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.SetName("large bushing coil visual")
    visual_spring.Initialize(body, ground, True, chrono.ChVector3d(0.12, 0, 0), chrono.ChVector3d(0.12, 0, 0))
    visual_spring.SetSpringCoefficient(0)
    visual_spring.SetDampingCoefficient(0)
    shape = chrono.ChVisualShapeSpring(0.16, 140, 18)
    shape.SetColor(color(0.85, 0.18, 0.12))
    visual_spring.AddVisualShape(shape)
    system.AddLink(visual_spring)
    return system, {"ground": ground, "body": body, "bushing": bushing, "visual_spring": visual_spring}


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_y: float, max_speed: float, max_force: float) -> dict:
    body = items["body"]
    bushing = items["bushing"]
    pos = body.GetPos()
    vel = body.GetPosDt()
    force = bushing.GetForce()
    speed = vel.Length()
    elastic_energy = 0.5 * STIFFNESS * pos.Length2()
    kinetic_energy = 0.5 * MASS * vel.Length2()
    return {
        "pos": pos,
        "vel": vel,
        "y": pos.y,
        "vy": vel.y,
        "bushing_force": force,
        "max_abs_y": max(max_y, abs(pos.y)),
        "speed": speed,
        "max_speed": max(max_speed, speed),
        "max_force": max(max_force, force.Length()),
        "elastic_energy": elastic_energy,
        "kinetic_energy": kinetic_energy,
        "visual_length": items["visual_spring"].GetLength(),
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_y = 0.0
    max_speed = 0.0
    max_force = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_y, max_speed, max_force)
        max_y = state["max_abs_y"]
        max_speed = state["max_speed"]
        max_force = state["max_force"]
        system.DoStepDynamics(step)
    return system, items, diagnostics(system, items, max_y, max_speed, max_force)


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    force = state["bushing_force"]
    print(
        f"t={system.GetChTime():.4f} "
        f"pos={vector_text(state['pos'])} vel={vector_text(state['vel'])} "
        f"y={state['y']:+.8f} vy={state['vy']:+.8f} "
        f"bushing_force=({force.x:+.4f},{force.y:+.4f},{force.z:+.4f}) "
        f"max_abs_y={state['max_abs_y']:+.8f} speed={state['speed']:+.8f} "
        f"max_speed={state['max_speed']:+.8f} max_force={state['max_force']:+.8f} "
        f"elastic_energy={state['elastic_energy']:+.8f} kinetic_energy={state['kinetic_energy']:+.8f} "
        f"visual_length={state['visual_length']:+.8f} "
        f"k={STIFFNESS:+.1f} c_y={DAMPING_Y:+.1f} initial_vy={INITIAL_VY:+.1f} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} "
        f"links={state['links']} all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono rigid-body bushing launch")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.4, 1.3, 2.6), chrono.ChVector3d(0.1, 0.6, 0))
    vis.AddTypicalLights()

    max_y = 0.0
    max_speed = 0.0
    max_force = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_y, max_speed, max_force)
        max_y = state["max_abs_y"]
        max_speed = state["max_speed"]
        max_force = state["max_force"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_y, max_speed, max_force))
            next_log += 0.02


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, _items, state = simulate(args.duration, args.step)
        print_state(system, state)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

