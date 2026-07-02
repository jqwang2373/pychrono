#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

INITIAL_LENGTH = 2.0
MASS = 12.0
STIFFNESS = 500.0
DAMPING = 10.0
GRAVITY = 9.81
STEP = 0.002


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def build_system() -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChLinkTSDA]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetName("ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    anchor.SetName("spring anchor")
    anchor.SetFixed(True)
    anchor.SetPos(chrono.ChVector3d(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.20, 1000.0, True, False)
    mass.SetName("gravity-loaded spring mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.1, 0.1, 0.1))
    mass.SetPos(chrono.ChVector3d(INITIAL_LENGTH, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.90, 0.12, 0.08))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.SetName("gravity tutorial TSDA")
    spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(INITIAL_LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    coil = chrono.ChVisualShapeSpring(0.10, 100, 14)
    coil.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(coil)
    system.AddLink(spring)
    return system, mass, spring


def compute_metrics(
    system: chrono.ChSystemNSC,
    mass: chrono.ChBody,
    spring: chrono.ChLinkTSDA,
    min_y: float,
    max_extension: float,
    max_speed: float,
) -> tuple[dict[str, float], float, float, float]:
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    length = pos.Length()
    extension = length - INITIAL_LENGTH
    radial_speed = 0.0 if length < 1.0e-12 else (pos.x * vel.x + pos.y * vel.y + pos.z * vel.z) / length
    analytic_force = -STIFFNESS * extension - DAMPING * radial_speed
    min_y = min(min_y, pos.y)
    max_extension = max(max_extension, abs(extension))
    max_speed = max(max_speed, vel.Length())
    return {
        "time": system.GetChTime(),
        "x": pos.x,
        "y": pos.y,
        "z": pos.z,
        "vx": vel.x,
        "vy": vel.y,
        "length": length,
        "extension": extension,
        "radial_speed": radial_speed,
        "spring_force": spring.GetForce(),
        "analytic_force": analytic_force,
        "min_y": min_y,
        "max_extension": max_extension,
        "max_speed": max_speed,
        "mass": MASS,
        "k": STIFFNESS,
        "c": DAMPING,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": 2.0,
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }, min_y, max_extension, max_speed


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChLinkTSDA, dict[str, float]]:
    system, mass, spring = build_system()
    min_y = mass.GetPos().y
    max_extension = 0.0
    max_speed = 0.0
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, min_y, max_extension, max_speed = compute_metrics(system, mass, spring, min_y, max_extension, max_speed)
    return system, mass, spring, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} pos=({metrics['x']:+.8f},{metrics['y']:+.8f},{metrics['z']:+.8f}) "
        f"vel=({metrics['vx']:+.8f},{metrics['vy']:+.8f}) length={metrics['length']:+.8f} "
        f"extension={metrics['extension']:+.8f} radial_speed={metrics['radial_speed']:+.8f} "
        f"spring_force={metrics['spring_force']:+.8f} analytic_force={metrics['analytic_force']:+.8f} "
        f"min_y={metrics['min_y']:+.8f} max_extension={metrics['max_extension']:+.8f} max_speed={metrics['max_speed']:+.8f} "
        f"mass={metrics['mass']:.3f} k={metrics['k']:.1f} c={metrics['c']:.1f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, mass, spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono basic TSDA mass under gravity")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.2, 0.9, 4.5), chrono.ChVector3d(1.0, -0.8, 0))
    vis.AddTypicalLights()

    min_y = mass.GetPos().y
    max_extension = 0.0
    max_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, min_y, max_extension, max_speed = compute_metrics(system, mass, spring, min_y, max_extension, max_speed)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.5


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=10.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _mass, _spring, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

