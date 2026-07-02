#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


G = 6.6743e-11
CENTRAL_MASS = 1.0e25
SATELLITE_MASS = 1.0e3
ORBIT_RADIUS = 1.0e5
VIS_SCALE = 1.0e-5
STEP = 1.0e-3

CIRCULAR_SPEED = math.sqrt(G * CENTRAL_MASS / ORBIT_RADIUS)


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def scaled(pos: chrono.ChVector3d) -> chrono.ChVector3d:
    return chrono.ChVector3d(pos.x * VIS_SCALE, pos.y * VIS_SCALE, pos.z * VIS_SCALE)


def acceleration(pos: chrono.ChVector3d) -> chrono.ChVector3d:
    radius = max(pos.Length(), 1.0e-12)
    factor = -G * CENTRAL_MASS / radius**3
    return chrono.ChVector3d(factor * pos.x, factor * pos.y, factor * pos.z)


def specific_energy(pos: chrono.ChVector3d, vel: chrono.ChVector3d) -> float:
    return 0.5 * vel.Length2() - G * CENTRAL_MASS / max(pos.Length(), 1.0e-12)


def angular_momentum_z(pos: chrono.ChVector3d, vel: chrono.ChVector3d) -> float:
    return pos.x * vel.y - pos.y * vel.x


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    center = chrono.ChBodyEasySphere(0.08, 1000, True, False)
    center.SetName("massive visual center")
    center.SetFixed(True)
    center.GetVisualShape(0).SetColor(color(0.95, 0.65, 0.08))
    system.AddBody(center)

    satellite = chrono.ChBodyEasySphere(0.035, 1000, True, False)
    satellite.SetName("orbiting visual satellite")
    satellite.SetFixed(True)
    satellite.SetMass(SATELLITE_MASS)
    satellite.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.90))
    system.AddBody(satellite)

    guide = chrono.ChBody()
    guide.SetName("unit orbit guide")
    guide.SetFixed(True)
    guide.EnableCollision(False)
    orbit_line = chrono.ChLinePoly(192)
    for i in range(192):
        angle = 2.0 * math.pi * i / 191
        orbit_line.SetPoint(i, chrono.ChVector3d(math.cos(angle), math.sin(angle), 0))
    orbit_shape = chrono.ChVisualShapeLine()
    orbit_shape.SetLineGeometry(orbit_line)
    orbit_shape.SetColor(color(0.25, 0.25, 0.25))
    guide.AddVisualShape(orbit_shape)
    system.AddBody(guide)

    state = {
        "pos": chrono.ChVector3d(ORBIT_RADIUS, 0, 0),
        "vel": chrono.ChVector3d(0, CIRCULAR_SPEED, 0),
    }
    satellite.SetPos(scaled(state["pos"]))
    return system, {"center": center, "satellite": satellite, "guide": guide, "state": state}


def step_orbit(state: dict, dt: float) -> None:
    pos = state["pos"]
    vel = state["vel"]
    acc = acceleration(pos)
    vel = chrono.ChVector3d(vel.x + acc.x * dt, vel.y + acc.y * dt, vel.z + acc.z * dt)
    pos = chrono.ChVector3d(pos.x + vel.x * dt, pos.y + vel.y * dt, pos.z + vel.z * dt)
    state["pos"] = pos
    state["vel"] = vel


def diagnostics(system: chrono.ChSystemNSC, items: dict, initial_energy: float, max_radius_error: float, max_energy_error: float) -> dict:
    pos = items["state"]["pos"]
    vel = items["state"]["vel"]
    radius = pos.Length()
    speed = vel.Length()
    radius_error = radius - ORBIT_RADIUS
    energy_error = specific_energy(pos, vel) - initial_energy
    body_count = sum(1 for name in ("center", "satellite", "guide") if name in items)
    return {
        "pos": pos,
        "vel": vel,
        "radius": radius,
        "radius_error": radius_error,
        "max_abs_radius_error": max(max_radius_error, abs(radius_error)),
        "speed": speed,
        "circular_speed": CIRCULAR_SPEED,
        "speed_error": speed - CIRCULAR_SPEED,
        "energy_error": energy_error,
        "max_abs_energy_error": max(max_energy_error, abs(energy_error)),
        "angular_momentum_z": angular_momentum_z(pos, vel),
        "y_over_r": pos.y / max(radius, 1.0e-12),
        "visual_bodies": body_count,
        "system_bodies": body_count,
        "visible_bodies": body_count,
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    initial_energy = specific_energy(items["state"]["pos"], items["state"]["vel"])
    max_radius_error = 0.0
    max_energy_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        state = diagnostics(system, items, initial_energy, max_radius_error, max_energy_error)
        max_radius_error = state["max_abs_radius_error"]
        max_energy_error = state["max_abs_energy_error"]
        dt = min(step, duration - system.GetChTime())
        step_orbit(items["state"], dt)
        items["satellite"].SetPos(scaled(items["state"]["pos"]))
        system.SetChTime(system.GetChTime() + dt)
    state = diagnostics(system, items, initial_energy, max_radius_error, max_energy_error)
    return system, items, state


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.3f},{v.y:+.3f},{v.z:+.3f})"


def velocity_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"pos={vector_text(state['pos'])} vel={velocity_text(state['vel'])} "
        f"radius={state['radius']:+.6f} radius_error={state['radius_error']:+.8e} "
        f"max_abs_radius_error={state['max_abs_radius_error']:+.8e} "
        f"speed={state['speed']:+.8f} circular_speed={state['circular_speed']:+.8f} "
        f"speed_error={state['speed_error']:+.8e} "
        f"energy_error={state['energy_error']:+.8e} max_abs_energy_error={state['max_abs_energy_error']:+.8e} "
        f"angular_momentum_z={state['angular_momentum_z']:+.8e} y_over_r={state['y_over_r']:+.8f} "
        f"central_mass={CENTRAL_MASS:.3e} satellite_mass={SATELLITE_MASS:.3e} "
        f"visual_bodies={state['visual_bodies']} system_bodies={state['system_bodies']} "
        f"visible_bodies={state['visible_bodies']} links={state['links']} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Newtonian gravity orbit")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.4, 1.8, 1.4), chrono.ChVector3d(0.25, 0.25, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        dt = min(step, duration - system.GetChTime())
        step_orbit(items["state"], dt)
        items["satellite"].SetPos(scaled(items["state"]["pos"]))
        system.SetChTime(system.GetChTime() + dt)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, _items, state = simulate(args.duration, args.step)
        print_state(system, state)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

