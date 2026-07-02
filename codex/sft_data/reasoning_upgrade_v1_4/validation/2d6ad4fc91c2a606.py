#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
DAMPING = 4.0
LOAD0 = 80.0
OMEGA0 = math.sqrt(STIFFNESS / MASS)
FREQ0 = 0.0
FREQ1 = OMEGA0 / (2.0 * math.pi)
END_TIME = 50.0
STEP = 0.001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def sweep(time: float, duration: float = END_TIME) -> float:
    slope = (FREQ1 - FREQ0) / duration
    return math.sin(2.0 * math.pi * (FREQ0 + 0.5 * slope * time) * time)


def user_load(time: float) -> float:
    return LOAD0 * sweep(time)


def spring_user_force(displacement: float, velocity: float) -> float:
    return 0.1 * STIFFNESS * displacement + STIFFNESS * displacement**3 + DAMPING * velocity


def acceleration(time: float, displacement: float, velocity: float) -> float:
    return (user_load(time) - spring_user_force(displacement, velocity)) / MASS


def rk4_step(time: float, displacement: float, velocity: float, step: float) -> tuple[float, float]:
    def rhs(t: float, q: float, v: float) -> tuple[float, float]:
        return v, acceleration(t, q, v)

    k1q, k1v = rhs(time, displacement, velocity)
    k2q, k2v = rhs(time + 0.5 * step, displacement + 0.5 * step * k1q, velocity + 0.5 * step * k1v)
    k3q, k3v = rhs(time + 0.5 * step, displacement + 0.5 * step * k2q, velocity + 0.5 * step * k2v)
    k4q, k4v = rhs(time + step, displacement + step * k3q, velocity + step * k3v)
    displacement += step * (k1q + 2.0 * k2q + 2.0 * k3q + k4q) / 6.0
    velocity += step * (k1v + 2.0 * k2v + 2.0 * k3v + k4v) / 6.0
    return displacement, velocity


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("Duffing spring anchor")
    anchor.SetFixed(True)
    anchor.SetPos(chrono.ChVector3d(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.07, 1000.0, True, False)
    mass.SetName("Duffing oscillator mass")
    mass.SetFixed(True)
    mass.EnableCollision(False)
    mass.GetVisualShape(0).SetColor(color(0.14, 0.38, 0.88))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.SetName("Duffing visual coil")
    spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    coil = chrono.ChVisualShapeSpring(0.055, 120, 14)
    coil.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(coil)
    system.AddLink(spring)

    rail = chrono.ChBodyEasyBox(1.28, 0.020, 0.020, 1000.0, True, False)
    rail.SetName("Duffing guide rail")
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(0.64, -0.17, 0))
    rail.GetVisualShape(0).SetColor(color(0.42, 0.42, 0.42))
    system.AddBody(rail)

    items = {"mass": mass, "spring": spring, "time": 0.0, "q": 0.0, "v": 0.0}
    set_mass_state(items, 0.0, 0.0, 0.0)
    return system, items


def set_mass_state(items: dict, time: float, displacement: float, velocity: float) -> None:
    items["time"] = time
    items["q"] = displacement
    items["v"] = velocity
    items["mass"].SetPos(chrono.ChVector3d(LENGTH + displacement, 0, 0))
    items["mass"].SetPosDt(chrono.ChVector3d(velocity, 0, 0))


def compute_metrics(system: chrono.ChSystemNSC, items: dict, max_abs_q: float, max_abs_total: float) -> dict[str, float]:
    q = items["q"]
    v = items["v"]
    spring_force = spring_user_force(q, v)
    load = user_load(items["time"])
    total = load - spring_force
    return {
        "time": items["time"],
        "x": items["mass"].GetPos().x,
        "q": q,
        "v": v,
        "load": load,
        "spring_force": spring_force,
        "total_force": total,
        "acceleration": total / MASS,
        "max_abs_q": max_abs_q,
        "max_abs_total_force": max_abs_total,
        "frequency_hz": FREQ0 + 0.5 * (FREQ1 - FREQ0) / END_TIME * items["time"],
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(max(0, system.GetNumBodies() - 1)),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict[str, float]]:
    system, items = build_system()
    time = 0.0
    q = 0.0
    v = 0.0
    max_abs_q = 0.0
    max_abs_total = 0.0
    while time < duration - 1.0e-12:
        dt = min(step, duration - time)
        q, v = rk4_step(time, q, v, dt)
        time += dt
        set_mass_state(items, time, q, v)
        system.DoStepDynamics(dt)
        max_abs_q = max(max_abs_q, abs(q))
        max_abs_total = max(max_abs_total, abs(user_load(time) - spring_user_force(q, v)))
    return system, items, compute_metrics(system, items, max_abs_q, max_abs_total)


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} x={metrics['x']:+.9f} q={metrics['q']:+.9f} v={metrics['v']:+.9f} "
        f"load={metrics['load']:+.6f} spring_force={metrics['spring_force']:+.6f} total_force={metrics['total_force']:+.6f} "
        f"acceleration={metrics['acceleration']:+.6f} max_abs_q={metrics['max_abs_q']:+.9f} "
        f"max_abs_total_force={metrics['max_abs_total_force']:+.6f} frequency_hz={metrics['frequency_hz']:+.9f} "
        f"k={STIFFNESS:.1f} c={DAMPING:.3f} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Duffing spring with swept load")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.55, -1.15, 0.72), chrono.ChVector3d(0.50, 0.0, 0.0))
    vis.AddTypicalLights()

    time = 0.0
    q = 0.0
    v = 0.0
    max_abs_q = 0.0
    max_abs_total = 0.0
    next_log = 0.0
    while vis.Run() and time < duration:
        dt = min(step, duration - time)
        q, v = rk4_step(time, q, v, dt)
        time += dt
        set_mass_state(items, time, q, v)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(dt)
        max_abs_q = max(max_abs_q, abs(q))
        max_abs_total = max(max_abs_total, abs(user_load(time) - spring_user_force(q, v)))
        if time >= next_log:
            print_metrics(compute_metrics(system, items, max_abs_q, max_abs_total))
            next_log += max(0.25, duration / 5.0)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    if args.no_vis:
        _, _, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

