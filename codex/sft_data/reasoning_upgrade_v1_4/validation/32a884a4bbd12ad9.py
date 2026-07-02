#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


MASS = 5.0
STIFFNESS = 5000.0
DAMPING = 80.0
LOAD = 1.0
STEP = 1.0e-3
END_TIME = 1.0


class NonlinearCoordinateSpring(chrono.ForceFunctor):
    def evaluate(self, time, rest_length, length, vel, link):  # noqa: ANN001
        displacement = length - rest_length
        return -(0.1 * STIFFNESS * displacement + STIFFNESS * displacement**3 + DAMPING * vel)


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def spring_law(displacement: float, velocity: float) -> float:
    return -(0.1 * STIFFNESS * displacement + STIFFNESS * displacement**3 + DAMPING * velocity)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("nonlinear coordinate spring ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    anchor = chrono.ChVisualShapeSphere(0.035)
    anchor.SetColor(color(0.08, 0.08, 0.08))
    ground.AddVisualShape(anchor, chrono.ChFramed(chrono.ChVector3d(0, 0, 0)))
    rail = chrono.ChVisualShapeBox(0.25, 0.012, 0.012)
    rail.SetColor(color(0.45, 0.45, 0.45))
    ground.AddVisualShape(rail, chrono.ChFramed(chrono.ChVector3d(0.07, -0.13, 0)))
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.055, 1000, True, False)
    mass.SetName("nonlinear coordinate spring mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("x coordinate guide")
    slider.Initialize(mass, ground, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.SetName("nonlinear coordinate spring-damper")
    spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(0)
    spring._nonlinear_force_functor = NonlinearCoordinateSpring()
    spring.RegisterForceFunctor(spring._nonlinear_force_functor)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 80, 10)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    side_spring = chrono.ChLinkTSDA()
    side_spring.SetName("offset coordinate spring visual")
    side_spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0.13, 0), chrono.ChVector3d(0, 0.38, 0))
    side_spring.SetSpringCoefficient(0)
    side_spring.SetDampingCoefficient(0)
    side_shape = chrono.ChVisualShapeSpring(0.045, 90, 10)
    side_shape.SetColor(color(0.85, 0.18, 0.12))
    side_spring.AddVisualShape(side_shape)
    system.AddLink(side_spring)

    load = chrono.ChForce()
    load.SetF_x(chrono.ChFunctionConst(LOAD))
    mass.AddForce(load)
    return system, {"ground": ground, "mass": mass, "slider": slider, "spring": spring, "side_spring": side_spring}


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_x: float, max_force: float, max_speed: float) -> dict:
    mass = items["mass"]
    spring = items["spring"]
    x = mass.GetPos().x
    vx = mass.GetPosDt().x
    model_force = spring_law(x, vx)
    spring_force = spring.GetForce()
    speed = mass.GetPosDt().Length()
    guide_error = abs(mass.GetPos().y) + abs(mass.GetPos().z)
    return {
        "pos": mass.GetPos(),
        "vel": mass.GetPosDt(),
        "x": x,
        "vx": vx,
        "spring_length": spring.GetLength(),
        "spring_velocity": spring.GetVelocity(),
        "spring_force": spring_force,
        "model_force": model_force,
        "load": LOAD,
        "max_abs_x": max(max_x, abs(x)),
        "max_abs_force": max(max_force, abs(spring_force), abs(model_force)),
        "speed": speed,
        "max_speed": max(max_speed, speed),
        "guide_error": guide_error,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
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
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} "
        f"links={state['links']} all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono nonlinear coordinate spring")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.10, 0.28, 0.62), chrono.ChVector3d(0.05, 0, 0))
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

