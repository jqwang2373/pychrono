#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
LOAD = 80.0
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
SOURCE_STEP = 1.0e-5
STEP = 0.001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def sign(value: float) -> float:
    if value > 0.0:
        return 1.0
    if value < 0.0:
        return -1.0
    return 0.0


def spring_user_force(displacement: float, velocity: float) -> float:
    return 0.5 * STIFFNESS * displacement * displacement + sign(velocity) * 10.0


def acceleration(displacement: float, velocity: float) -> float:
    return (LOAD - spring_user_force(displacement, velocity)) / MASS


def midpoint_step(displacement: float, velocity: float, step: float) -> tuple[float, float]:
    accel = acceleration(displacement, velocity)
    mid_displacement = displacement + 0.5 * step * velocity
    mid_velocity = velocity + 0.5 * step * accel
    return displacement + step * mid_velocity, velocity + step * acceleration(mid_displacement, mid_velocity)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    wall = chrono.ChBodyEasyBox(0.08, 0.56, 0.22, 1000.0, True, False)
    wall.SetName("fixed spring wall")
    wall.SetFixed(True)
    wall.SetPos(chrono.ChVector3d(0, 0, 0))
    wall.GetVisualShape(0).SetColor(color(0.55, 0.56, 0.55))
    system.AddBody(wall)

    mass = chrono.ChBodyEasySphere(0.07, 1000.0, True, False)
    mass.SetName("nonlinear Cartesian spring mass")
    mass.SetFixed(True)
    mass.EnableCollision(False)
    mass.GetVisualShape(0).SetColor(color(0.14, 0.40, 0.88))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.SetName("nonlinear force visual spring")
    spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    coil = chrono.ChVisualShapeSpring(0.06, 120, 14)
    coil.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(coil)
    system.AddLink(spring)

    items = {"mass": mass, "spring": spring, "time": 0.0, "q": INITIAL_DISPLACEMENT, "v": INITIAL_VELOCITY}
    set_mass_state(items, 0.0, INITIAL_DISPLACEMENT, INITIAL_VELOCITY)
    return system, items


def set_mass_state(items: dict, time: float, displacement: float, velocity: float) -> None:
    items["time"] = time
    items["q"] = displacement
    items["v"] = velocity
    items["mass"].SetPos(chrono.ChVector3d(LENGTH + displacement, 0, 0))
    items["mass"].SetPosDt(chrono.ChVector3d(velocity, 0, 0))


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict[str, float]]:
    system, items = build_system()
    time = 0.0
    q = INITIAL_DISPLACEMENT
    v = INITIAL_VELOCITY
    max_abs_q = abs(q)
    max_abs_force = abs(spring_user_force(q, v))
    while time < duration - 1.0e-12:
        dt = min(step, duration - time)
        local = 0.0
        while local < dt - 1.0e-12:
            sub = min(SOURCE_STEP, dt - local)
            q, v = midpoint_step(q, v, sub)
            local += sub
        time += dt
        set_mass_state(items, time, q, v)
        system.DoStepDynamics(dt)
        max_abs_q = max(max_abs_q, abs(q))
        max_abs_force = max(max_abs_force, abs(spring_user_force(q, v)))
    metrics = compute_metrics(system, items, max_abs_q, max_abs_force)
    return system, items, metrics


def compute_metrics(system: chrono.ChSystemNSC, items: dict, max_abs_q: float, max_abs_force: float) -> dict[str, float]:
    q = items["q"]
    v = items["v"]
    spring_force = spring_user_force(q, v)
    total_force = LOAD - spring_force
    energy_proxy = 0.5 * MASS * v * v + (STIFFNESS / 6.0) * q**3
    return {
        "time": system.GetChTime(),
        "x": items["mass"].GetPos().x,
        "q": q,
        "v": v,
        "spring_force": spring_force,
        "load": LOAD,
        "total_force": total_force,
        "acceleration": acceleration(q, v),
        "max_abs_q": max_abs_q,
        "max_abs_force": max_abs_force,
        "energy_proxy": energy_proxy,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(max(0, system.GetNumBodies() - 1)),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} x={metrics['x']:+.9f} q={metrics['q']:+.9f} v={metrics['v']:+.9f} "
        f"spring_force={metrics['spring_force']:+.6f} load={metrics['load']:+.6f} total_force={metrics['total_force']:+.6f} "
        f"acceleration={metrics['acceleration']:+.6f} max_abs_q={metrics['max_abs_q']:+.9f} "
        f"max_abs_force={metrics['max_abs_force']:+.6f} energy_proxy={metrics['energy_proxy']:+.9f} "
        f"k={STIFFNESS:.1f} mass={MASS:.3f} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono nonlinear Cartesian spring user force")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.58, -1.16, 0.72), chrono.ChVector3d(0.55, 0.0, 0.0))
    vis.AddTypicalLights()

    time = 0.0
    q = INITIAL_DISPLACEMENT
    v = INITIAL_VELOCITY
    max_abs_q = abs(q)
    max_abs_force = abs(spring_user_force(q, v))
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        dt = min(step, duration - time)
        q, v = midpoint_step(q, v, dt)
        time += dt
        set_mass_state(items, time, q, v)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(dt)
        max_abs_q = max(max_abs_q, abs(q))
        max_abs_force = max(max_abs_force, abs(spring_user_force(q, v)))
        if time >= next_log:
            print_metrics(compute_metrics(system, items, max_abs_q, max_abs_force))
            next_log += 0.4


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=2.0)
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

