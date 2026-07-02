#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"


LENGTH = 0.8
MASS = 2.5
RADIUS = 0.055
STEP = 0.001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def make_visual_anchor(system: chrono.ChSystemNSC) -> chrono.ChBody:
    anchor = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor.SetName("fixed distance anchor")
    anchor.SetFixed(True)
    anchor.SetPos(chrono.ChVector3d(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)
    return anchor


def build_system() -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChLinkDistance]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("ground")
    ground.SetFixed(True)
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(RADIUS, 1000.0, True, False)
    mass.SetName("distance-constrained pendulum mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(LENGTH, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.92, 0.18, 0.12))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    distance.SetName("fixed length distance constraint")
    distance.Initialize(
        mass,
        ground,
        True,
        chrono.ChVector3d(0, 0, 0),
        chrono.ChVector3d(0, 0, 0),
        False,
        LENGTH,
    )
    system.AddLink(distance)

    make_visual_anchor(system)
    return system, mass, distance


def compute_metrics(
    system: chrono.ChSystemNSC,
    mass: chrono.ChBody,
    distance: chrono.ChLinkDistance,
    max_error: float,
    min_y: float,
    max_speed: float,
) -> tuple[dict[str, float], float, float, float]:
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    current_length = distance.GetCurrentDistance()
    length_error = current_length - LENGTH
    speed = vel.Length()
    max_error = max(max_error, abs(length_error))
    min_y = min(min_y, pos.y)
    max_speed = max(max_speed, speed)
    angle = math.atan2(pos.y, pos.x)
    energy_proxy = 0.5 * MASS * speed * speed + MASS * 9.81 * pos.y
    metrics = {
        "time": system.GetChTime(),
        "x": pos.x,
        "y": pos.y,
        "speed": speed,
        "angle": angle,
        "distance": current_length,
        "length_error": length_error,
        "max_length_error": max_error,
        "min_y": min_y,
        "max_speed": max_speed,
        "energy_proxy": energy_proxy,
        "bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
    }
    return metrics, max_error, min_y, max_speed


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChLinkDistance, dict[str, float]]:
    system, mass, distance = build_system()
    max_error = 0.0
    min_y = mass.GetPos().y
    max_speed = 0.0
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, max_error, min_y, max_speed = compute_metrics(system, mass, distance, max_error, min_y, max_speed)
    return system, mass, distance, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} "
        f"pos=({metrics['x']:+.8f},{metrics['y']:+.8f}) "
        f"speed={metrics['speed']:+.8f} angle={metrics['angle']:+.8f} "
        f"distance={metrics['distance']:+.8f} length_error={metrics['length_error']:+.8e} "
        f"max_length_error={metrics['max_length_error']:+.8e} min_y={metrics['min_y']:+.8f} "
        f"max_speed={metrics['max_speed']:+.8f} energy_proxy={metrics['energy_proxy']:+.8f} "
        f"length={LENGTH:.3f} mass={MASS:.3f} bodies={int(metrics['bodies'])} links={int(metrics['links'])}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, mass, distance = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono distance-constrained pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.45, 0.35, 2.1), chrono.ChVector3d(0.35, -0.25, 0))
    vis.AddTypicalLights()

    max_error = 0.0
    min_y = mass.GetPos().y
    max_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_error, min_y, max_speed = compute_metrics(system, mass, distance, max_error, min_y, max_speed)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.5


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    if args.no_vis:
        _, _, _, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
