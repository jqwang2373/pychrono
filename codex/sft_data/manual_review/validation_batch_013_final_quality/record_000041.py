#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono

RECORD_VARIANT = "precise"


ANCHOR = chrono.ChVector3d(1.0, 1.0, 0.0)
MASS = 5.0
STIFFNESS = 5000.0
DAMPING_Y = STIFFNESS * 0.05
LOAD_Y = -5.0
STEP = 1.0e-3
END_TIME = 1.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def diagonal_matrix(values: list[float]) -> chrono.ChMatrix66d:
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for i, value in enumerate(values):
        matrix.SetItem(i, i, value)
    return matrix


def make_ground(system: chrono.ChSystemNSC) -> chrono.ChBody:
    ground = chrono.ChBody()
    ground.SetName("Cartesian bushing ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)

    anchor_shape = chrono.ChVisualShapeSphere(0.045)
    anchor_shape.SetColor(color(0.12, 0.12, 0.12))
    ground.AddVisualShape(anchor_shape, chrono.ChFramed(ANCHOR))

    rail = chrono.ChVisualShapeBox(0.02, 0.72, 0.02)
    rail.SetColor(color(0.48, 0.48, 0.48))
    ground.AddVisualShape(rail, chrono.ChFramed(chrono.ChVector3d(ANCHOR.x - 0.12, ANCHOR.y - 0.05, ANCHOR.z)))
    system.AddBody(ground)
    return ground


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    ground = make_ground(system)

    mass = chrono.ChBodyEasySphere(0.055, 1000, True, False)
    mass.SetName("Cartesian spring mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(ANCHOR)
    mass.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    system.AddBody(mass)

    k_matrix = diagonal_matrix([STIFFNESS, STIFFNESS, STIFFNESS, 0, 0, 0])
    r_matrix = diagonal_matrix([0, DAMPING_Y, 0, 0, 0, 0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName("Cartesian spring-damper bushing")
    bushing.Initialize(ground, mass, chrono.ChFramed(ANCHOR), k_matrix, r_matrix)
    system.AddLink(bushing)

    load = chrono.ChForce()
    load.SetF_y(chrono.ChFunctionConst(LOAD_Y))
    mass.AddForce(load)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.SetName("visible zero-force Cartesian coil")
    visual_spring.Initialize(
        mass,
        ground,
        True,
        chrono.ChVector3d(0.14, 0, 0),
        chrono.ChVector3d(ANCHOR.x + 0.14, ANCHOR.y + 0.30, ANCHOR.z),
    )
    visual_spring.SetRestLength(0.30)
    visual_spring.SetSpringCoefficient(0)
    visual_spring.SetDampingCoefficient(0)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 70, 9)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    visual_spring.AddVisualShape(spring_shape)
    system.AddLink(visual_spring)

    items = {"ground": ground, "mass": mass, "bushing": bushing, "visual_spring": visual_spring}
    return system, items


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_abs_error: float, max_speed: float) -> dict:
    mass = items["mass"]
    bushing = items["bushing"]
    displacement_y = mass.GetPos().y - ANCHOR.y
    static_y = LOAD_Y / STIFFNESS
    error_y = displacement_y - static_y
    force = bushing.GetForce()
    speed = mass.GetPosDt().Length()
    return {
        "pos": mass.GetPos(),
        "vel": mass.GetPosDt(),
        "uy": displacement_y,
        "static_y": static_y,
        "error_y": error_y,
        "max_abs_error": max(max_abs_error, abs(error_y)),
        "bushing_force": force,
        "speed": speed,
        "max_speed": max(max_speed, speed),
        "visual_length": items["visual_spring"].GetLength(),
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_abs_error = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_abs_error, max_speed)
        max_abs_error = state["max_abs_error"]
        max_speed = state["max_speed"]
        system.DoStepDynamics(step)
    state = diagnostics(system, items, max_abs_error, max_speed)
    return system, items, state


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    force = state["bushing_force"]
    print(
        f"t={system.GetChTime():.4f} "
        f"pos={vector_text(state['pos'])} vel={vector_text(state['vel'])} "
        f"uy={state['uy']:+.8f} static_y={state['static_y']:+.8f} "
        f"error_y={state['error_y']:+.8e} max_abs_error={state['max_abs_error']:+.8e} "
        f"bushing_force=({force.x:+.4f},{force.y:+.4f},{force.z:+.4f}) "
        f"speed={state['speed']:+.8f} max_speed={state['max_speed']:+.8f} "
        f"visual_length={state['visual_length']:+.8f} "
        f"k={STIFFNESS:+.1f} c_y={DAMPING_Y:+.1f} load_y={LOAD_Y:+.3f} "
        f"mass={MASS:+.3f} bodies={state['bodies']} links={state['links']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Cartesian bushing spring-damper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.0, 1.25, 1.45), chrono.ChVector3d(1.0, 0.92, 0))
    vis.AddTypicalLights()

    max_abs_error = 0.0
    max_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_abs_error, max_speed)
        max_abs_error = state["max_abs_error"]
        max_speed = state["max_speed"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_abs_error, max_speed))
            next_log += 0.25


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
