#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


INERTIA = 1.0
INITIAL_PSI = 1.5
INITIAL_SPEED = 0.5
STEP = 1.0e-3
END_TIME = 1.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def update_visuals(items: dict) -> None:
    items["rotor"].SetRot(chrono.QuatFromAngleZ(items["shaft"].GetPos()))


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    shaft = chrono.ChShaft()
    shaft.SetInertia(INERTIA)
    shaft.SetPos(INITIAL_PSI)
    shaft.SetPosDt(INITIAL_SPEED)
    system.Add(shaft)

    rotor = chrono.ChBody()
    rotor.SetName("visual rotor for one-dimensional shaft")
    rotor.SetFixed(True)
    rotor.EnableCollision(False)
    disk = chrono.ChVisualShapeCylinder(0.22, 0.04)
    disk.SetColor(color(0.12, 0.38, 0.88))
    rotor.AddVisualShape(disk, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Y_TO_Z))
    mark = chrono.ChVisualShapeBox(0.32, 0.025, 0.025)
    mark.SetColor(color(0.92, 0.22, 0.12))
    rotor.AddVisualShape(mark, chrono.ChFramed(chrono.ChVector3d(0.13, 0, 0)))
    system.AddBody(rotor)
    items = {"shaft": shaft, "rotor": rotor}
    update_visuals(items)
    return system, items


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_error: float) -> dict:
    shaft = items["shaft"]
    time = system.GetChTime()
    exact = INITIAL_PSI + INITIAL_SPEED * time
    psi = shaft.GetPos()
    speed = shaft.GetPosDt()
    error = psi - exact
    wrapped = math.atan2(math.sin(psi), math.cos(psi))
    return {
        "psi": psi,
        "speed": speed,
        "exact": exact,
        "error": error,
        "max_abs_error": max(max_error, abs(error)),
        "wrapped": wrapped,
        "inertia": INERTIA,
        "initial_psi": INITIAL_PSI,
        "initial_speed": INITIAL_SPEED,
        "visual_bodies": 1,
        "system_bodies": system.GetNumBodies(),
        "visible_bodies": 1,
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_error = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_error)
        max_error = state["max_abs_error"]
        system.DoStepDynamics(step)
        update_visuals(items)
    return system, items, diagnostics(system, items, max_error)


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"psi={state['psi']:+.8f} speed={state['speed']:+.8f} "
        f"exact={state['exact']:+.8f} error={state['error']:+.8e} "
        f"max_abs_error={state['max_abs_error']:+.8e} wrapped={state['wrapped']:+.8f} "
        f"inertia={state['inertia']:+.3f} initial_psi={state['initial_psi']:+.3f} "
        f"initial_speed={state['initial_speed']:+.3f} "
        f"visual_bodies={state['visual_bodies']} system_bodies={state['system_bodies']} "
        f"visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono one-dimensional shaft inertia")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.35, 0.45, 1.25), chrono.ChVector3d(0, 0, 0))
    vis.AddTypicalLights()

    max_error = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_error)
        max_error = state["max_abs_error"]
        vis.BeginScene()
        update_visuals(items)
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_error))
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

