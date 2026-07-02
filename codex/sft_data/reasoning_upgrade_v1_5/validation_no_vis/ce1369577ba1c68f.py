#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"


CENTRAL_MASS = 1.0e25
SATELLITE_MASS = 1.0e3
ORBIT_RADIUS = 1.0e5
G_CONST = 6.6743e-11
CIRCULAR_SPEED = math.sqrt(G_CONST * CENTRAL_MASS / ORBIT_RADIUS)
END_TIME = 0.5 * math.pi * ORBIT_RADIUS / CIRCULAR_SPEED
STEP = END_TIME / 5000.0
VIS_SCALE = 1.0 / ORBIT_RADIUS


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def acceleration(pos: chrono.ChVector3d) -> chrono.ChVector3d:
    radius = max(pos.Length(), 1.0e-12)
    scale = -G_CONST * CENTRAL_MASS / radius**3
    return chrono.ChVector3d(scale * pos.x, scale * pos.y, scale * pos.z)


def scaled(pos: chrono.ChVector3d) -> chrono.ChVector3d:
    return chrono.ChVector3d(pos.x * VIS_SCALE, pos.y * VIS_SCALE, pos.z * VIS_SCALE)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    central = chrono.ChBodyEasySphere(0.08, 1000, True, False)
    central.SetName("fixed central gravity body")
    central.SetFixed(True)
    central.GetVisualShape(0).SetColor(color(0.95, 0.65, 0.08))
    system.AddBody(central)

    satellite = chrono.ChBodyEasySphere(0.035, 1000, True, False)
    satellite.SetName("scaled orbiting satellite")
    satellite.SetPos(scaled(chrono.ChVector3d(ORBIT_RADIUS, 0, 0)))
    satellite.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.90))
    system.AddBody(satellite)

    orbit = chrono.ChBody()
    orbit.SetName("unit-radius orbit guide")
    orbit.SetFixed(True)
    orbit.EnableCollision(False)
    orbit_line = chrono.ChLinePoly(160)
    for i in range(160):
        angle = 2.0 * math.pi * i / 159
        orbit_line.SetPoint(i, chrono.ChVector3d(math.cos(angle), math.sin(angle), 0))
    orbit_shape = chrono.ChVisualShapeLine()
    orbit_shape.SetLineGeometry(orbit_line)
    orbit_shape.SetColor(color(0.25, 0.25, 0.25))
    orbit.AddVisualShape(orbit_shape)
    system.AddBody(orbit)

    state = {"pos": chrono.ChVector3d(ORBIT_RADIUS, 0, 0), "vel": chrono.ChVector3d(0, CIRCULAR_SPEED, 0)}
    return system, {"central": central, "satellite": satellite, "orbit": orbit, "state": state}


def step_orbit(state: dict, dt: float) -> None:
    pos = state["pos"]
    vel = state["vel"]
    acc = acceleration(pos)
    vel = chrono.ChVector3d(vel.x + acc.x * dt, vel.y + acc.y * dt, vel.z + acc.z * dt)
    pos = chrono.ChVector3d(pos.x + vel.x * dt, pos.y + vel.y * dt, pos.z + vel.z * dt)
    state["pos"] = pos
    state["vel"] = vel


def energy(state: dict) -> float:
    pos = state["pos"]
    vel = state["vel"]
    radius = pos.Length()
    return 0.5 * SATELLITE_MASS * vel.Length2() - G_CONST * CENTRAL_MASS * SATELLITE_MASS / radius


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_radius_error: float, max_energy_error: float) -> dict:
    state = items["state"]
    pos = state["pos"]
    vel = state["vel"]
    radius = pos.Length()
    radius_error = radius - ORBIT_RADIUS
    speed = vel.Length()
    initial_energy = -0.5 * G_CONST * CENTRAL_MASS * SATELLITE_MASS / ORBIT_RADIUS
    energy_error = energy(state) - initial_energy
    angular_momentum_z = SATELLITE_MASS * (pos.x * vel.y - pos.y * vel.x)
    return {
        "pos": pos,
        "vel": vel,
        "radius": radius,
        "radius_error": radius_error,
        "max_abs_radius_error": max(max_radius_error, abs(radius_error)),
        "speed": speed,
        "circular_speed": CIRCULAR_SPEED,
        "speed_error": speed - CIRCULAR_SPEED,
        "energy": energy(state),
        "energy_error": energy_error,
        "max_abs_energy_error": max(max_energy_error, abs(energy_error)),
        "angular_momentum_z": angular_momentum_z,
        "y_over_r": pos.y / ORBIT_RADIUS,
        "visual_bodies": 3,
        "system_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_radius_error = 0.0
    max_energy_error = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_radius_error, max_energy_error)
        max_radius_error = state["max_abs_radius_error"]
        max_energy_error = state["max_abs_energy_error"]
        step_orbit(items["state"], step)
        items["satellite"].SetPos(scaled(items["state"]["pos"]))
        system.SetChTime(system.GetChTime() + step)
    return system, items, diagnostics(system, items, max_radius_error, max_energy_error)


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"pos={vector_text(state['pos'])} vel={vector_text(state['vel'])} "
        f"radius={state['radius']:+.8f} radius_error={state['radius_error']:+.8f} "
        f"max_abs_radius_error={state['max_abs_radius_error']:+.8f} "
        f"speed={state['speed']:+.8f} circular_speed={state['circular_speed']:+.8f} "
        f"speed_error={state['speed_error']:+.8f} energy_error={state['energy_error']:+.8f} "
        f"max_abs_energy_error={state['max_abs_energy_error']:+.8f} "
        f"angular_momentum_z={state['angular_momentum_z']:+.8e} y_over_r={state['y_over_r']:+.8f} "
        f"central_mass={CENTRAL_MASS:+.3e} satellite_mass={SATELLITE_MASS:+.3e} "
        f"visual_bodies={state['visual_bodies']} system_bodies={state['system_bodies']} links={state['links']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Newtonian orbit visualizer")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.4, 1.8, 1.4), chrono.ChVector3d(0.25, 0.25, 0))
    vis.AddTypicalLights()

    max_radius_error = 0.0
    max_energy_error = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_radius_error, max_energy_error)
        max_radius_error = state["max_abs_radius_error"]
        max_energy_error = state["max_abs_energy_error"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        step_orbit(items["state"], step)
        items["satellite"].SetPos(scaled(items["state"]["pos"]))
        system.SetChTime(system.GetChTime() + step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_radius_error, max_energy_error))
            next_log += duration / 4.0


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
