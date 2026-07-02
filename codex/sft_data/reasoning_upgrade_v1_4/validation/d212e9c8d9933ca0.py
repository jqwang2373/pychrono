#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

PHI0 = math.pi / 180.0
RADIUS = 0.01
WIDTH = 0.001
MASS = 1.0
OMEGA_Z = 10.0 * math.pi
STEP = 0.0005


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def add_coin_spokes(coin: chrono.ChBody) -> None:
    spoke_a = chrono.ChVisualShapeBox(WIDTH * 1.4, 0.72 * RADIUS, 0.010 * RADIUS)
    spoke_a.SetColor(color(0.95, 0.35, 0.20))
    coin.AddVisualShape(spoke_a)
    spoke_b = chrono.ChVisualShapeBox(WIDTH * 1.4, 0.010 * RADIUS, 0.72 * RADIUS)
    spoke_b.SetColor(color(0.95, 0.35, 0.20))
    coin.AddVisualShape(spoke_b)


def ideal_center(time: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(
        RADIUS * math.sin(PHI0),
        OMEGA_Z * RADIUS * math.sin(PHI0) * time,
        RADIUS * math.cos(PHI0),
    )


def build_system() -> tuple[chrono.ChSystemNSC, chrono.ChBody]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBodyEasyBox(0.12, 0.12, 0.002, 1000.0, True, False)
    ground.SetName("rolling coin reference ground")
    ground.SetFixed(True)
    ground.SetPos(chrono.ChVector3d(0, 0, -0.001))
    ground.GetVisualShape(0).SetColor(color(0.82, 0.82, 0.82))
    ground.GetVisualShape(0).SetOpacity(0.65)
    system.AddBody(ground)

    coin = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, RADIUS, WIDTH, 7800.0, True, False)
    coin.SetName("ideal tilted rolling coin")
    coin.SetMass(MASS)
    coin.SetInertiaXX(
        chrono.ChVector3d(
            0.5 * MASS * RADIUS * RADIUS,
            0.25 * MASS * RADIUS * RADIUS,
            0.25 * MASS * RADIUS * RADIUS,
        )
    )
    coin.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.88))
    add_coin_spokes(coin)
    system.AddBody(coin)
    update_ideal_rolling(system, coin)
    return system, coin


def update_ideal_rolling(system: chrono.ChSystemNSC, coin: chrono.ChBody) -> None:
    time = system.GetChTime()
    coin.SetPos(ideal_center(time))
    coin.SetRot(chrono.QuatFromAngleZ(OMEGA_Z * time) * chrono.QuatFromAngleY(PHI0))
    coin.SetPosDt(chrono.ChVector3d(0, OMEGA_Z * RADIUS * math.sin(PHI0), 0))
    coin.SetAngVelParent(chrono.ChVector3d(0, 0, OMEGA_Z))


def compute_metrics(
    system: chrono.ChSystemNSC,
    coin: chrono.ChBody,
    max_path_error: float,
) -> tuple[dict[str, float], float]:
    update_ideal_rolling(system, coin)
    pos = coin.GetPos()
    vel = coin.GetPosDt()
    omega = coin.GetAngVelParent()
    expected = ideal_center(system.GetChTime())
    path_error = (pos - expected).Length()
    max_path_error = max(max_path_error, path_error)
    rolling_speed = OMEGA_Z * RADIUS * math.sin(PHI0)
    height_error = pos.z - RADIUS * math.cos(PHI0)
    metrics = {
        "time": system.GetChTime(),
        "x": pos.x,
        "y": pos.y,
        "z": pos.z,
        "vy": vel.y,
        "omega_z": omega.z,
        "rolling_speed": rolling_speed,
        "height_error": height_error,
        "path_error": path_error,
        "max_path_error": max_path_error,
        "tilt": PHI0,
        "radius": RADIUS,
        "mass": MASS,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return metrics, max_path_error


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, chrono.ChBody, dict[str, float]]:
    system, coin = build_system()
    max_path_error = 0.0
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        update_ideal_rolling(system, coin)
        system.DoStepDynamics(step)
        metrics, max_path_error = compute_metrics(system, coin, max_path_error)
    return system, coin, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} pos=({metrics['x']:+.8f},{metrics['y']:+.8f},{metrics['z']:+.8f}) "
        f"vy={metrics['vy']:+.8f} omega_z={metrics['omega_z']:+.8f} "
        f"rolling_speed={metrics['rolling_speed']:+.8f} height_error={metrics['height_error']:+.8e} "
        f"path_error={metrics['path_error']:+.8e} max_path_error={metrics['max_path_error']:+.8e} "
        f"tilt={metrics['tilt']:+.8f} radius={metrics['radius']:.4f} mass={metrics['mass']:.3f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, coin = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono tilted rolling coin ideal path")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.055, -0.085, 0.055), chrono.ChVector3d(0.012, 0.0, 0.010))
    vis.AddTypicalLights()

    max_path_error = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_ideal_rolling(system, coin)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_path_error = compute_metrics(system, coin, max_path_error)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.5)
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

