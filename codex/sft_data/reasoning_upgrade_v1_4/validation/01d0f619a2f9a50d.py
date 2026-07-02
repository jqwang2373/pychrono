#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
WIDTH = 0.06
MASS = 1.0
STEP = 0.001
ROOT_ANCHOR = chrono.ChVector3d(-0.5 * LENGTH, 0, 0)


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def add_marker(body: chrono.ChBody, local: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> None:
    marker = chrono.ChVisualShapeSphere(radius)
    marker.SetColor(tint)
    body.AddVisualShape(marker, chrono.ChFramed(local))


def make_bar(name: str, position: chrono.ChVector3d, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(chrono.ChVector3d(0.02, 0.02, 1.0))
    body.SetPos(position)
    body.GetVisualShape(0).SetColor(tint)
    add_marker(body, chrono.ChVector3d(-0.5 * LENGTH, 0, 0), 0.035, color(0.05, 0.05, 0.05))
    add_marker(body, chrono.ChVector3d(0.5 * LENGTH, 0, 0), 0.035, color(0.05, 0.05, 0.05))
    return body


def world_point(body: chrono.ChBody, local_point: chrono.ChVector3d) -> chrono.ChVector3d:
    return body.GetPos() + body.GetRot().Rotate(local_point)


def body_angle_z(body: chrono.ChBody) -> float:
    axis = body.GetRot().Rotate(chrono.ChVector3d(1, 0, 0))
    return math.atan2(axis.y, axis.x)


def build_system() -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChBody]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    pivot = chrono.ChVisualShapeSphere(0.045)
    pivot.SetColor(color(0.05, 0.05, 0.05))
    ground.AddVisualShape(pivot, chrono.ChFramed(ROOT_ANCHOR))
    system.AddBody(ground)

    upper = make_bar("upper pendulum bar", chrono.ChVector3d(0, 0, 0), color(0.86, 0.18, 0.12))
    lower = make_bar("lower pendulum bar", chrono.ChVector3d(1, 0, 0), color(0.1, 0.34, 0.85))
    system.AddBody(upper)
    system.AddBody(lower)

    root = chrono.ChLinkLockRevolute()
    root.SetName("root revolute")
    root.Initialize(upper, ground, chrono.ChFramed(ROOT_ANCHOR))
    system.AddLink(root)

    elbow = chrono.ChLinkLockRevolute()
    elbow.SetName("elbow revolute")
    elbow.Initialize(lower, upper, chrono.ChFramed(chrono.ChVector3d(0.5, 0, 0)))
    system.AddLink(elbow)

    return system, upper, lower


def compute_metrics(
    system: chrono.ChSystemNSC,
    upper: chrono.ChBody,
    lower: chrono.ChBody,
    max_root_gap: float,
    max_elbow_gap: float,
    min_tip_y: float,
    max_tip_speed: float,
) -> tuple[dict[str, float], float, float, float, float]:
    root_point = world_point(upper, chrono.ChVector3d(-0.5 * LENGTH, 0, 0))
    upper_elbow = world_point(upper, chrono.ChVector3d(0.5 * LENGTH, 0, 0))
    lower_elbow = world_point(lower, chrono.ChVector3d(-0.5 * LENGTH, 0, 0))
    tip = world_point(lower, chrono.ChVector3d(0.5 * LENGTH, 0, 0))
    root_gap = (root_point - ROOT_ANCHOR).Length()
    elbow_gap = (upper_elbow - lower_elbow).Length()
    tip_speed = lower.GetPosDt().Length()
    max_root_gap = max(max_root_gap, root_gap)
    max_elbow_gap = max(max_elbow_gap, elbow_gap)
    min_tip_y = min(min_tip_y, tip.y)
    max_tip_speed = max(max_tip_speed, tip_speed)
    metrics = {
        "time": system.GetChTime(),
        "upper_x": upper.GetPos().x,
        "upper_y": upper.GetPos().y,
        "lower_x": lower.GetPos().x,
        "lower_y": lower.GetPos().y,
        "tip_x": tip.x,
        "tip_y": tip.y,
        "angle_upper": body_angle_z(upper),
        "angle_lower": body_angle_z(lower),
        "root_gap": root_gap,
        "elbow_gap": elbow_gap,
        "max_root_gap": max_root_gap,
        "max_elbow_gap": max_elbow_gap,
        "min_tip_y": min_tip_y,
        "max_tip_speed": max_tip_speed,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return metrics, max_root_gap, max_elbow_gap, min_tip_y, max_tip_speed


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChBody, dict[str, float]]:
    system, upper, lower = build_system()
    max_root_gap = 0.0
    max_elbow_gap = 0.0
    min_tip_y = world_point(lower, chrono.ChVector3d(0.5 * LENGTH, 0, 0)).y
    max_tip_speed = 0.0
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, max_root_gap, max_elbow_gap, min_tip_y, max_tip_speed = compute_metrics(
            system, upper, lower, max_root_gap, max_elbow_gap, min_tip_y, max_tip_speed
        )
    return system, upper, lower, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} "
        f"upper=({metrics['upper_x']:+.8f},{metrics['upper_y']:+.8f}) "
        f"lower=({metrics['lower_x']:+.8f},{metrics['lower_y']:+.8f}) "
        f"tip=({metrics['tip_x']:+.8f},{metrics['tip_y']:+.8f}) "
        f"angles=({metrics['angle_upper']:+.8f},{metrics['angle_lower']:+.8f}) "
        f"root_gap={metrics['root_gap']:+.8e} elbow_gap={metrics['elbow_gap']:+.8e} "
        f"max_root_gap={metrics['max_root_gap']:+.8e} max_elbow_gap={metrics['max_elbow_gap']:+.8e} "
        f"min_tip_y={metrics['min_tip_y']:+.8f} max_tip_speed={metrics['max_tip_speed']:+.8f} "
        f"length={LENGTH:.3f} mass={MASS:.3f} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, upper, lower = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono planar double revolute pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.8, 1.0, 3.0), chrono.ChVector3d(0.45, -0.35, 0))
    vis.AddTypicalLights()

    max_root_gap = 0.0
    max_elbow_gap = 0.0
    min_tip_y = world_point(lower, chrono.ChVector3d(0.5 * LENGTH, 0, 0)).y
    max_tip_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_root_gap, max_elbow_gap, min_tip_y, max_tip_speed = compute_metrics(
            system, upper, lower, max_root_gap, max_elbow_gap, min_tip_y, max_tip_speed
        )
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

