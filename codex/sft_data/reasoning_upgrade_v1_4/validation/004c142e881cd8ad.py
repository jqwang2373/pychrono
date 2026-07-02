#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 1.0
MASS = 50.0
GRAVITY = 9.81
STEP = 1.0e-3
END_TIME = 1.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


class MutableDistanceLine:
    def __init__(self, system: chrono.ChSystemNSC) -> None:
        self.body = chrono.ChBody()
        self.body.SetName("visible distance-constraint segment")
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetThickness(4)
        self.shape.SetColor(color(0.10, 0.10, 0.10))
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, point_a: chrono.ChVector3d, point_b: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(point_a, point_b))
        self.body.UpdateVisualModel()


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetName("distance constraint ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000, True, False)
    anchor.SetName("distance constraint anchor marker")
    anchor.SetFixed(True)
    anchor.SetPos(chrono.ChVector3d(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.07, 1000, True, False)
    mass.SetName("distance constrained mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.02, 0.02, 0.02))
    mass.SetPos(chrono.ChVector3d(LENGTH, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.95, 0.20, 0.12))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    distance.SetName("fixed-length distance constraint")
    distance.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0), False, LENGTH)
    system.AddLink(distance)
    line = MutableDistanceLine(system)
    items = {"ground": ground, "anchor": anchor, "mass": mass, "distance": distance, "line": line}
    update_visuals(items)
    return system, items


def update_visuals(items: dict) -> None:
    items["line"].update(chrono.ChVector3d(0, 0, 0), items["mass"].GetPos())


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_error: float, max_speed: float, max_drop: float) -> dict:
    mass = items["mass"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    current_distance = items["distance"].GetCurrentDistance()
    error = current_distance - LENGTH
    angle = math.atan2(pos.y, pos.x)
    speed = vel.Length()
    drop = max(0.0, -pos.y)
    return {
        "pos": pos,
        "vel": vel,
        "distance": current_distance,
        "length_error": error,
        "max_abs_error": max(max_error, abs(error)),
        "angle": angle,
        "speed": speed,
        "max_speed": max(max_speed, speed),
        "max_drop": max(max_drop, drop),
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_error = 0.0
    max_speed = 0.0
    max_drop = 0.0
    while system.GetChTime() < duration:
        update_visuals(items)
        state = diagnostics(system, items, max_error, max_speed, max_drop)
        max_error = state["max_abs_error"]
        max_speed = state["max_speed"]
        max_drop = state["max_drop"]
        system.DoStepDynamics(step)
    update_visuals(items)
    state = diagnostics(system, items, max_error, max_speed, max_drop)
    return system, items, state


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"pos={vector_text(state['pos'])} vel={vector_text(state['vel'])} "
        f"distance={state['distance']:+.8f} length_error={state['length_error']:+.8e} "
        f"max_abs_error={state['max_abs_error']:+.8e} "
        f"angle={state['angle']:+.8f} speed={state['speed']:+.8f} "
        f"max_speed={state['max_speed']:+.8f} max_drop={state['max_drop']:+.8f} "
        f"length={LENGTH:+.3f} mass={MASS:+.3f} "
        f"bodies={state['bodies']} visible_bodies={state['bodies']} "
        f"links={state['links']} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono distance-constraint pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.45, 0.35, 2.45), chrono.ChVector3d(0.45, -0.25, 0))
    vis.AddTypicalLights()

    max_error = 0.0
    max_speed = 0.0
    max_drop = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(items)
        state = diagnostics(system, items, max_error, max_speed, max_drop)
        max_error = state["max_abs_error"]
        max_speed = state["max_speed"]
        max_drop = state["max_drop"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_error, max_speed, max_drop))
            next_log += 0.25


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    if args.no_vis:
        system, _items, state = simulate(args.duration, args.step)
        print_state(system, state)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

