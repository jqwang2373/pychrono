#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

G = 6.6743e-11
MASS_STAR = 1.0e20
MASS_SATELLITE = 1.0e3
ORBIT_RADII = [2.0e5, 4.0e5, 8.0e5, 1.0e6]
VIS_SCALE = 1.0e-6
STEP = 1000.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def scaled(pos: chrono.ChVector3d) -> chrono.ChVector3d:
    return chrono.ChVector3d(pos.x * VIS_SCALE, pos.y * VIS_SCALE, pos.z * VIS_SCALE)


def circular_position(radius: float, time: float) -> chrono.ChVector3d:
    omega = math.sqrt(G * MASS_STAR / radius**3)
    return chrono.ChVector3d(radius * math.cos(omega * time), radius * math.sin(omega * time), 0)


def acceleration(pos: chrono.ChVector3d) -> chrono.ChVector3d:
    radius = max(pos.Length(), 1.0e-12)
    factor = -G * MASS_STAR / radius**3
    return chrono.ChVector3d(factor * pos.x, factor * pos.y, factor * pos.z)


def rk4_step(pos: chrono.ChVector3d, vel: chrono.ChVector3d, dt: float) -> tuple[chrono.ChVector3d, chrono.ChVector3d]:
    def add_scaled(a: chrono.ChVector3d, b: chrono.ChVector3d, scale: float) -> chrono.ChVector3d:
        return chrono.ChVector3d(a.x + scale * b.x, a.y + scale * b.y, a.z + scale * b.z)

    k1p, k1v = vel, acceleration(pos)
    k2p, k2v = add_scaled(vel, k1v, 0.5 * dt), acceleration(add_scaled(pos, k1p, 0.5 * dt))
    k3p, k3v = add_scaled(vel, k2v, 0.5 * dt), acceleration(add_scaled(pos, k2p, 0.5 * dt))
    k4p, k4v = add_scaled(vel, k3v, dt), acceleration(add_scaled(pos, k3p, dt))
    new_pos = chrono.ChVector3d(
        pos.x + dt * (k1p.x + 2 * k2p.x + 2 * k3p.x + k4p.x) / 6.0,
        pos.y + dt * (k1p.y + 2 * k2p.y + 2 * k3p.y + k4p.y) / 6.0,
        pos.z + dt * (k1p.z + 2 * k2p.z + 2 * k3p.z + k4p.z) / 6.0,
    )
    new_vel = chrono.ChVector3d(
        vel.x + dt * (k1v.x + 2 * k2v.x + 2 * k3v.x + k4v.x) / 6.0,
        vel.y + dt * (k1v.y + 2 * k2v.y + 2 * k3v.y + k4v.y) / 6.0,
        vel.z + dt * (k1v.z + 2 * k2v.z + 2 * k3v.z + k4v.z) / 6.0,
    )
    return new_pos, new_vel


def initial_states() -> list[dict]:
    states = []
    for radius in ORBIT_RADII:
        speed = math.sqrt(G * MASS_STAR / radius)
        states.append({"radius": radius, "pos": chrono.ChVector3d(radius, 0, 0), "vel": chrono.ChVector3d(0, speed, 0)})
    return states


def build_system() -> tuple[chrono.ChSystemNSC, list[chrono.ChBody]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    star = chrono.ChBodyEasySphere(0.10, 1000.0, True, False)
    star.SetName("central massive body")
    star.SetFixed(True)
    star.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.95))
    system.AddBody(star)
    satellites = []
    for index, radius in enumerate(ORBIT_RADII):
        sat = chrono.ChBodyEasySphere(0.028 + 0.004 * index, 1000.0, True, False)
        sat.SetName(f"visual satellite {index}")
        sat.SetFixed(True)
        sat.SetPos(scaled(circular_position(radius, 0)))
        sat.GetVisualShape(0).SetColor([color(0.95, 0.20, 0.20), color(0.10, 0.65, 0.25), color(0.95, 0.72, 0.05), color(0.70, 0.25, 0.95)][index])
        system.AddBody(sat)
        satellites.append(sat)
    return system, satellites


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, list[dict], dict[str, float]]:
    system, satellites = build_system()
    states = initial_states()
    while system.GetChTime() < duration:
        dt = min(step, duration - system.GetChTime())
        for state in states:
            state["pos"], state["vel"] = rk4_step(state["pos"], state["vel"], dt)
        system.SetChTime(system.GetChTime() + dt)
        for sat, state in zip(satellites, states):
            sat.SetPos(scaled(state["pos"]))
    return system, states, compute_metrics(system, states)


def compute_metrics(system: chrono.ChSystemNSC, states: list[dict]) -> dict[str, float]:
    outer = states[-1]
    exact = circular_position(outer["radius"], system.GetChTime())
    pos = outer["pos"]
    vel = outer["vel"]
    exact_error = math.sqrt((pos.x - exact.x) ** 2 + (pos.y - exact.y) ** 2 + (pos.z - exact.z) ** 2)
    radii = [state["pos"].Length() for state in states]
    max_radius_error = max(abs(radius - nominal) for radius, nominal in zip(radii, ORBIT_RADII))
    speed = vel.Length()
    energy = 0.5 * MASS_SATELLITE * speed * speed - G * MASS_STAR * MASS_SATELLITE / max(pos.Length(), 1.0e-12)
    return {
        "time": system.GetChTime(),
        "outer_x": pos.x,
        "outer_y": pos.y,
        "outer_z": pos.z,
        "outer_speed": speed,
        "outer_sum": pos.x + pos.y + pos.z,
        "exact_error": exact_error,
        "max_radius_error": max_radius_error,
        "outer_energy": energy,
        "satellites": float(len(states)),
        "star_mass": MASS_STAR,
        "bodies": float(len(states) + 1),
        "visible_bodies": float(len(states) + 1),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} outer=({metrics['outer_x']:+.6f},{metrics['outer_y']:+.6f},{metrics['outer_z']:+.6f}) "
        f"outer_speed={metrics['outer_speed']:+.8f} outer_sum={metrics['outer_sum']:+.6f} "
        f"exact_error={metrics['exact_error']:+.8e} max_radius_error={metrics['max_radius_error']:+.8e} "
        f"outer_energy={metrics['outer_energy']:+.8e} satellites={int(metrics['satellites'])} "
        f"star_mass={metrics['star_mass']:.3e} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, satellites = build_system()
    states = initial_states()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Newtonian satellite orbits")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.4, 1.8, 1.4), chrono.ChVector3d(0.25, 0.25, 0))
    vis.AddTypicalLights()
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        dt = min(step, duration - system.GetChTime())
        for state in states:
            state["pos"], state["vel"] = rk4_step(state["pos"], state["vel"], dt)
        system.SetChTime(system.GetChTime() + dt)
        for sat, state in zip(satellites, states):
            sat.SetPos(scaled(state["pos"]))
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        if system.GetChTime() >= next_log:
            print_metrics(compute_metrics(system, states))
            next_log += max(duration / 4.0, dt)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=1.0e6)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _states, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

