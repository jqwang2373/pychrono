#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


OFFSET = 0.1
STEP = 1.0e-3
END_TIME = 1.0
MASS = 5.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def offset_at(time: float) -> float:
    t = min(max(time, 0.0), 1.0)
    return 0.5 * (1.0 - math.cos(0.5 * math.pi * t)) * OFFSET


def offset_velocity(time: float) -> float:
    t = min(max(time, 0.0), 1.0)
    return 0.25 * math.pi * OFFSET * math.sin(0.5 * math.pi * t)


def make_offset_function() -> chrono.ChFunctionInterp:
    func = chrono.ChFunctionInterp()
    for i in range(101):
        t = i / 100.0
        func.AddPoint(t, offset_at(t))
    func.SetExtrapolate(True)
    return func


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("coordinate motor ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    rail = chrono.ChVisualShapeBox(0.22, 0.012, 0.012)
    rail.SetColor(color(0.45, 0.45, 0.45))
    ground.AddVisualShape(rail, chrono.ChFramed(chrono.ChVector3d(0.05, -0.11, 0)))
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.055, 1000, True, False)
    mass.SetName("coordinate motor mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    motor = chrono.ChLinkMotorLinearPosition()
    motor.SetName("x coordinate position motor")
    motor.Initialize(mass, ground, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    motor.SetMotionFunction(make_offset_function())
    system.AddLink(motor)
    return system, {"ground": ground, "mass": mass, "motor": motor}


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_error: float, max_speed_error: float) -> dict:
    mass = items["mass"]
    time = system.GetChTime()
    target = offset_at(time)
    target_v = offset_velocity(time)
    coordinate = mass.GetPos().x
    velocity = mass.GetPosDt().x
    error = coordinate - target
    speed_error = velocity - target_v
    return {
        "coordinate": coordinate,
        "offset": target,
        "error": error,
        "velocity": velocity,
        "offset_velocity": target_v,
        "speed_error": speed_error,
        "max_abs_error": max(max_error, abs(error)),
        "max_abs_speed_error": max(max_speed_error, abs(speed_error)),
        "pos": mass.GetPos(),
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_error = 0.0
    max_speed_error = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_error, max_speed_error)
        max_error = state["max_abs_error"]
        max_speed_error = state["max_abs_speed_error"]
        system.DoStepDynamics(step)
    return system, items, diagnostics(system, items, max_error, max_speed_error)


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"coordinate={state['coordinate']:+.8f} offset={state['offset']:+.8f} "
        f"error={state['error']:+.8e} max_abs_error={state['max_abs_error']:+.8e} "
        f"velocity={state['velocity']:+.8f} offset_velocity={state['offset_velocity']:+.8f} "
        f"speed_error={state['speed_error']:+.8e} max_abs_speed_error={state['max_abs_speed_error']:+.8e} "
        f"pos={vector_text(state['pos'])} offset_amplitude={OFFSET:+.3f} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} "
        f"links={state['links']} all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono coordinate motor offset")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.08, 0.25, 0.55), chrono.ChVector3d(0.04, 0, 0))
    vis.AddTypicalLights()

    max_error = 0.0
    max_speed_error = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_error, max_speed_error)
        max_error = state["max_abs_error"]
        max_speed_error = state["max_abs_speed_error"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_error, max_speed_error))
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

