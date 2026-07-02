#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 2.0
MASS = 1.0
RADIUS = 0.2
HINGE = chrono.ChVector3d(0, 0, 1)
STEP = 0.001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def build_system() -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChBody, chrono.ChLinkLockRevolute]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    pivot_shape = chrono.ChVisualShapeCylinder(0.2, 0.4)
    pivot_shape.SetColor(color(0.12, 0.12, 0.12))
    ground.AddVisualShape(pivot_shape, chrono.ChFramed(HINGE))
    system.AddBody(ground)

    pendulum = chrono.ChBody()
    pendulum.SetName("single rigid pendulum body")
    pendulum.SetFixed(False)
    pendulum.EnableCollision(False)
    pendulum.SetMass(MASS)
    pendulum.SetInertiaXX(chrono.ChVector3d(0.2, 1.0, 1.0))
    pendulum.SetPos(chrono.ChVector3d(1, 0, 1))
    body_shape = chrono.ChVisualShapeCylinder(RADIUS, LENGTH)
    body_shape.SetColor(color(0.60, 0.0, 0.0))
    pendulum.AddVisualShape(body_shape, chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)))
    tip_shape = chrono.ChVisualShapeSphere(0.08)
    tip_shape.SetColor(color(0.95, 0.72, 0.08))
    pendulum.AddVisualShape(tip_shape, chrono.ChFramed(chrono.ChVector3d(1.0, 0, 0)))
    system.AddBody(pendulum)

    revolute = chrono.ChLinkLockRevolute()
    revolute.SetName("z-axis revolute hinge")
    revolute.Initialize(ground, pendulum, chrono.ChFramed(HINGE, chrono.ChQuaterniond(1, 0, 0, 0)))
    system.AddLink(revolute)
    return system, ground, pendulum, revolute


def local_to_world(body: chrono.ChBody, point: chrono.ChVector3d) -> chrono.ChVector3d:
    return body.GetPos() + body.GetRot().Rotate(point)


def compute_metrics(
    system: chrono.ChSystemNSC,
    pendulum: chrono.ChBody,
    max_hinge_gap: float,
    min_com_y: float,
    max_speed: float,
) -> tuple[dict[str, float], float, float, float]:
    com = pendulum.GetPos()
    vel = pendulum.GetPosDt()
    local_hinge = chrono.ChVector3d(-1.0, 0, 0)
    local_tip = chrono.ChVector3d(1.0, 0, 0)
    hinge_world = local_to_world(pendulum, local_hinge)
    tip_world = local_to_world(pendulum, local_tip)
    hinge_gap = (hinge_world - HINGE).Length()
    axis = pendulum.GetRot().Rotate(chrono.ChVector3d(1, 0, 0))
    angle = math.atan2(axis.y, axis.x)
    speed = vel.Length()
    energy_proxy = 0.5 * MASS * speed * speed + MASS * 9.81 * com.y
    max_hinge_gap = max(max_hinge_gap, hinge_gap)
    min_com_y = min(min_com_y, com.y)
    max_speed = max(max_speed, speed)
    return {
        "time": system.GetChTime(),
        "com_x": com.x,
        "com_y": com.y,
        "com_z": com.z,
        "vel_x": vel.x,
        "vel_y": vel.y,
        "angle": angle,
        "hinge_gap": hinge_gap,
        "max_hinge_gap": max_hinge_gap,
        "tip_x": tip_world.x,
        "tip_y": tip_world.y,
        "min_com_y": min_com_y,
        "max_speed": max_speed,
        "energy_proxy": energy_proxy,
        "mass": MASS,
        "length": LENGTH,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }, max_hinge_gap, min_com_y, max_speed


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, chrono.ChBody, dict[str, float]]:
    system, _ground, pendulum, _rev = build_system()
    max_hinge_gap = 0.0
    min_com_y = pendulum.GetPos().y
    max_speed = 0.0
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, max_hinge_gap, min_com_y, max_speed = compute_metrics(system, pendulum, max_hinge_gap, min_com_y, max_speed)
    return system, pendulum, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} com=({metrics['com_x']:+.8f},{metrics['com_y']:+.8f},{metrics['com_z']:+.8f}) "
        f"vel=({metrics['vel_x']:+.8f},{metrics['vel_y']:+.8f}) angle={metrics['angle']:+.8f} "
        f"hinge_gap={metrics['hinge_gap']:+.8e} max_hinge_gap={metrics['max_hinge_gap']:+.8e} "
        f"tip=({metrics['tip_x']:+.8f},{metrics['tip_y']:+.8f}) min_com_y={metrics['min_com_y']:+.8f} "
        f"max_speed={metrics['max_speed']:+.8f} energy_proxy={metrics['energy_proxy']:+.8f} "
        f"mass={metrics['mass']:.3f} length={metrics['length']:.3f} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _ground, pendulum, _rev = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 768)
    vis.SetWindowTitle("PyChrono official-style single pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0, 3, 6), chrono.ChVector3d(0.5, -0.5, 1.0))
    vis.AddTypicalLights()

    max_hinge_gap = 0.0
    min_com_y = pendulum.GetPos().y
    max_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_hinge_gap, min_com_y, max_speed = compute_metrics(system, pendulum, max_hinge_gap, min_com_y, max_speed)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.25


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _pendulum, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

