#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


STIFFNESS = 2000.0
DAMPING = STIFFNESS * 0.01
LOAD = 1.0
MASS = 1.0
STEP = 1.0e-3
END_TIME = 1.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def make_ground(system: chrono.ChSystemNSC) -> chrono.ChBody:
    ground = chrono.ChBody()
    ground.SetName("prismatic TSDA ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)

    rail = chrono.ChVisualShapeBox(0.85, 0.022, 0.022)
    rail.SetColor(color(0.38, 0.38, 0.38))
    ground.AddVisualShape(rail, chrono.ChFramed(chrono.ChVector3d(0.18, -0.13, 0)))

    anchor = chrono.ChVisualShapeSphere(0.035)
    anchor.SetColor(color(0.08, 0.08, 0.08))
    ground.AddVisualShape(anchor, chrono.ChFramed(chrono.ChVector3d(0, 0, 0)))
    system.AddBody(ground)
    return ground


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    ground = make_ground(system)

    slider = chrono.ChBodyEasyBox(0.12, 0.08, 0.08, 1000, True, False)
    slider.SetName("loaded prismatic slider")
    slider.SetMass(MASS)
    slider.SetInertiaXX(chrono.ChVector3d(1, 1, 1))
    slider.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(slider)

    prismatic = chrono.ChLinkLockPrismatic()
    prismatic.SetName("x-axis prismatic guide")
    prismatic.Initialize(slider, ground, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(prismatic)

    spring = chrono.ChLinkTSDA()
    spring.SetName("physical linear spring-damper")
    spring.Initialize(slider, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(0.0)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 80, 10)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    side_spring = chrono.ChLinkTSDA()
    side_spring.SetName("offset coil spring visual")
    side_spring.Initialize(slider, ground, True, chrono.ChVector3d(0, 0.14, 0), chrono.ChVector3d(0, 0.40, 0))
    side_spring.SetSpringCoefficient(0)
    side_spring.SetDampingCoefficient(0)
    side_shape = chrono.ChVisualShapeSpring(0.045, 90, 10)
    side_shape.SetColor(color(0.85, 0.18, 0.12))
    side_spring.AddVisualShape(side_shape)
    system.AddLink(side_spring)

    force = chrono.ChForce()
    force.SetF_x(chrono.ChFunctionConst(LOAD))
    slider.AddForce(force)
    return system, {"ground": ground, "slider": slider, "prismatic": prismatic, "spring": spring, "side_spring": side_spring}


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_x: float, max_force: float, max_speed: float) -> dict:
    slider = items["slider"]
    spring = items["spring"]
    x = slider.GetPos().x
    vx = slider.GetPosDt().x
    force = spring.GetForce()
    model_force = -STIFFNESS * x - DAMPING * vx
    speed = slider.GetPosDt().Length()
    return {
        "pos": slider.GetPos(),
        "vel": slider.GetPosDt(),
        "x": x,
        "vx": vx,
        "spring_length": spring.GetLength(),
        "spring_velocity": spring.GetVelocity(),
        "spring_force": force,
        "model_force": model_force,
        "load": LOAD,
        "max_abs_x": max(max_x, abs(x)),
        "max_abs_force": max(max_force, abs(force), abs(model_force)),
        "speed": speed,
        "max_speed": max(max_speed, speed),
        "guide_error": abs(slider.GetPos().y) + abs(slider.GetPos().z),
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_x = 0.0
    max_force = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_x, max_force, max_speed)
        max_x = state["max_abs_x"]
        max_force = state["max_abs_force"]
        max_speed = state["max_speed"]
        system.DoStepDynamics(step)
    return system, items, diagnostics(system, items, max_x, max_force, max_speed)


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"pos={vector_text(state['pos'])} vel={vector_text(state['vel'])} "
        f"x={state['x']:+.8f} vx={state['vx']:+.8f} "
        f"spring_length={state['spring_length']:+.8f} spring_velocity={state['spring_velocity']:+.8f} "
        f"spring_force={state['spring_force']:+.8f} model_force={state['model_force']:+.8f} "
        f"load={state['load']:+.8f} max_abs_x={state['max_abs_x']:+.8f} "
        f"max_abs_force={state['max_abs_force']:+.8f} speed={state['speed']:+.8f} "
        f"max_speed={state['max_speed']:+.8f} guide_error={state['guide_error']:+.8e} "
        f"k={STIFFNESS:+.1f} c={DAMPING:+.1f} mass={MASS:+.1f} "
        f"bodies={state['bodies']} visible_bodies={state['bodies']} "
        f"links={state['links']} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono prismatic TSDA slider")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.08, 0.25, 0.58), chrono.ChVector3d(0.04, 0, 0))
    vis.AddTypicalLights()

    max_x = 0.0
    max_force = 0.0
    max_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_x, max_force, max_speed)
        max_x = state["max_abs_x"]
        max_force = state["max_abs_force"]
        max_speed = state["max_speed"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_x, max_force, max_speed))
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

