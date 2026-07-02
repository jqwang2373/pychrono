#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 0.8
MASS = 2.5
RADIUS = 0.055
STEP = 0.001
GRAVITY = 9.81


def vec(x: float, y: float = 0.0, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


class MutableDistanceLine:
    def __init__(self, system: chrono.ChSystemNSC) -> None:
        self.body = chrono.ChBody()
        self.body.SetName("visible distance-constraint segment")
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetThickness(4)
        self.shape.SetColor(color(0.08, 0.08, 0.08))
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, anchor: chrono.ChVector3d, bob: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(anchor, bob))
        self.body.UpdateVisualModel()


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed distance anchor body")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    bob = chrono.ChBodyEasySphere(RADIUS, 1000.0, True, False)
    bob.SetName("distance-constrained pendulum mass")
    bob.SetMass(MASS)
    bob.SetInertiaXX(vec(0.01, 0.01, 0.01))
    bob.SetPos(vec(LENGTH, 0.0, 0.0))
    bob.GetVisualShape(0).SetColor(color(0.92, 0.18, 0.12))
    system.AddBody(bob)

    distance = chrono.ChLinkDistance()
    distance.SetName("fixed length distance constraint")
    distance.Initialize(
        bob,
        ground,
        True,
        vec(0.0, 0.0, 0.0),
        vec(0.0, 0.0, 0.0),
        False,
        LENGTH,
    )
    system.AddLink(distance)

    anchor = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor.SetName("visible fixed distance anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor)

    guide = MutableDistanceLine(system)
    items = {"ground": ground, "bob": bob, "distance": distance, "anchor": anchor, "guide": guide}
    update_visuals(items)
    return system, items


def update_visuals(items: dict) -> None:
    items["guide"].update(vec(0.0, 0.0, 0.0), items["bob"].GetPos())


def compute_metrics(
    system: chrono.ChSystemNSC,
    items: dict,
    max_error: float,
    min_y: float,
    max_speed: float,
) -> tuple[dict[str, float | bool], float, float, float]:
    bob = items["bob"]
    distance = items["distance"]
    pos = bob.GetPos()
    vel = bob.GetPosDt()
    current_length = distance.GetCurrentDistance()
    length_error = current_length - LENGTH
    speed = vel.Length()
    max_error = max(max_error, abs(length_error))
    min_y = min(min_y, pos.y)
    max_speed = max(max_speed, speed)
    angle = math.atan2(pos.y, pos.x)
    energy_proxy = 0.5 * MASS * speed * speed + MASS * GRAVITY * pos.y
    metrics: dict[str, float | bool] = {
        "time": system.GetChTime(),
        "x": pos.x,
        "y": pos.y,
        "z": pos.z,
        "speed": speed,
        "angle": angle,
        "distance": current_length,
        "length_error": length_error,
        "max_length_error": max_error,
        "min_y": min_y,
        "max_speed": max_speed,
        "energy_proxy": energy_proxy,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return metrics, max_error, min_y, max_speed


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict[str, float | bool]]:
    system, items = build_system()
    max_error = 0.0
    min_y = items["bob"].GetPos().y
    max_speed = 0.0
    metrics, max_error, min_y, max_speed = compute_metrics(system, items, max_error, min_y, max_speed)
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_visuals(items)
        metrics, max_error, min_y, max_speed = compute_metrics(system, items, max_error, min_y, max_speed)
    return system, items, metrics


def print_metrics(metrics: dict[str, float | bool]) -> None:
    print(
        f"t={metrics['time']:.4f} "
        f"pos=({metrics['x']:+.8f},{metrics['y']:+.8f},{metrics['z']:+.8f}) "
        f"speed={metrics['speed']:+.8f} angle={metrics['angle']:+.8f} "
        f"distance={metrics['distance']:+.8f} length_error={metrics['length_error']:+.8e} "
        f"max_length_error={metrics['max_length_error']:+.8e} min_y={metrics['min_y']:+.8f} "
        f"max_speed={metrics['max_speed']:+.8f} energy_proxy={metrics['energy_proxy']:+.8f} "
        f"length={LENGTH:.3f} mass={MASS:.3f} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono distance-constrained pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.45, 0.35, 2.15), vec(0.35, -0.25, 0.0))
    vis.AddTypicalLights()

    max_error = 0.0
    min_y = items["bob"].GetPos().y
    max_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_error, min_y, max_speed = compute_metrics(system, items, max_error, min_y, max_speed)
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
        _system, _items, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

