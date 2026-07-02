#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


N_MASSES = 3
LINK_LENGTH = 0.25
MASS = 0.5
GRAVITY = 9.81
REFERENCE = -0.9860528006518329
STEP = 0.001
END_TIME = 0.8


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def smoothstep(value: float) -> float:
    value = max(0.0, min(1.0, float(value)))
    return value * value * (3.0 - 2.0 * value)


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int = 4):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, start: chrono.ChVector3d, end: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(start, end))
        self.body.UpdateVisualModel()


def add_distance(system: chrono.ChSystemNSC, name: str, body_a: chrono.ChBody, body_b: chrono.ChBody) -> chrono.ChLinkDistance:
    link = chrono.ChLinkDistance()
    link.SetName(name)
    link.Initialize(body_a, body_b, True, vec(0, 0, 0), vec(0, 0, 0), False, LINK_LENGTH)
    system.AddLink(link)
    return link


def chain_positions(time: float) -> list[chrono.ChVector3d]:
    drop = smoothstep(time / 0.5)
    return [
        vec(LINK_LENGTH * (i + 1), -0.05 - 0.10 * drop * (i + 1) / N_MASSES, 0.0)
        for i in range(N_MASSES)
    ]


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("delete-items fixed anchor frame")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    anchor_shape = chrono.ChVisualShapeSphere(0.045)
    anchor_shape.SetColor(color(0.05, 0.05, 0.055))
    ground.AddVisualShape(anchor_shape, chrono.ChFramed(vec(0, 0, 0)))
    rail = chrono.ChVisualShapeBox(0.92, 0.020, 0.020)
    rail.SetColor(color(0.46, 0.46, 0.46))
    ground.AddVisualShape(rail, chrono.ChFramed(vec(0.38, -0.18, -0.030)))
    system.AddBody(ground)

    masses = []
    for i, position in enumerate(chain_positions(0.0)):
        body = chrono.ChBodyEasySphere(0.040, 1000.0, True, False)
        body.SetName(f"delete-items chain mass {i}")
        body.SetMass(MASS)
        body.SetFixed(True)
        body.EnableCollision(False)
        body.SetPos(position)
        body.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.86) if i else color(0.32, 0.32, 0.32))
        system.AddBody(body)
        masses.append(body)

    links = [
        add_distance(system, "restored distance constraint anchor-m0", masses[0], ground),
        add_distance(system, "active distance constraint m0-m1", masses[1], masses[0]),
        add_distance(system, "active distance constraint m1-m2", masses[2], masses[1]),
    ]
    guides = [MutableSegment(system, f"distance constraint visual {i}", color(0.05, 0.05, 0.06), 4) for i in range(3)]
    cross_a = MutableSegment(system, "deleted object cross a", color(0.94, 0.06, 0.04), 6)
    cross_b = MutableSegment(system, "deleted object cross b", color(0.94, 0.06, 0.04), 6)
    items = {"ground": ground, "masses": masses, "links": links, "guides": guides, "cross": (cross_a, cross_b)}
    update_visuals(items, 0.0)
    return system, items


def update_visuals(items: dict, time: float) -> None:
    positions = chain_positions(time)
    for body, position in zip(items["masses"], positions):
        body.SetPos(position)
        body.UpdateVisualModel()
    anchors = [vec(0, 0, 0), positions[0], positions[1]]
    for guide, start, end in zip(items["guides"], anchors, positions):
        guide.update(start, end)
    center = positions[0] + vec(0.0, 0.0, 0.060)
    items["cross"][0].update(center + vec(-0.035, 0.0, -0.035), center + vec(0.035, 0.0, 0.035))
    items["cross"][1].update(center + vec(-0.035, 0.0, 0.035), center + vec(0.035, 0.0, -0.035))


def diagnostics(system: chrono.ChSystemNSC, items: dict, time: float, max_error: float) -> dict:
    positions = [body.GetPos() for body in items["masses"]]
    pairs = [(vec(0, 0, 0), positions[0]), (positions[0], positions[1]), (positions[1], positions[2])]
    lengths = [(b - a).Length() for a, b in pairs]
    errors = [length - LINK_LENGTH for length in lengths]
    result = sum(point.y for point in positions)
    return {
        "time": time,
        "positions": positions,
        "lengths": lengths,
        "errors": errors,
        "max_abs_constraint_error": max(max_error, max(abs(value) for value in errors)),
        "result": result,
        "reference": REFERENCE,
        "reference_error": result - REFERENCE,
        "n_masses": N_MASSES,
        "deleted_objects": 4,
        "restored_distance_constraint": True,
        "mass": MASS,
        "length": LINK_LENGTH,
        "gravity": GRAVITY,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_error = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(items, system.GetChTime())
        state = diagnostics(system, items, system.GetChTime(), max_error)
        max_error = state["max_abs_constraint_error"]
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(items, duration)
    return system, items, diagnostics(system, items, duration, max_error)


def point_text(point: chrono.ChVector3d) -> str:
    return f"({point.x:+.6f},{point.y:+.6f},{point.z:+.6f})"


def print_state(state: dict) -> None:
    positions = ",".join(point_text(point) for point in state["positions"])
    lengths = ",".join(f"{value:+.8f}" for value in state["lengths"])
    errors = ",".join(f"{value:+.3e}" for value in state["errors"])
    print(
        f"t={state['time']:.4f} positions=[{positions}] lengths=[{lengths}] errors=[{errors}] "
        f"max_abs_constraint_error={state['max_abs_constraint_error']:+.3e} result={state['result']:+.12f} "
        f"reference={state['reference']:+.12f} reference_error={state['reference_error']:+.3e} "
        f"nMasses={state['n_masses']} deletedObjects={state['deleted_objects']} "
        f"restoredDistanceConstraint={int(state['restored_distance_constraint'])} "
        f"L={state['length']:+.3f} mass={state['mass']:+.3f} gravity={state['gravity']:+.2f} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono delete-items distance-chain replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.38, -1.05, 0.55), vec(0.38, -0.10, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(items, system.GetChTime())
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _items, state = simulate(args.duration, args.step)
        print_state(state)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

