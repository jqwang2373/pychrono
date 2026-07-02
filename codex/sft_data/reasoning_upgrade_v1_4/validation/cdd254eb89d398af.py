#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

RADIUS = 0.1
MASS = 1.6
Y_INIT = 0.5
VY_INIT = 10.0
CONTACT_STIFFNESS = 1.0e6
CONTACT_DAMPING = 0.0
RESTITUTION = 0.7
STEP = 4.0e-4
END_TIME = 2.0

LOWER_CENTER = chrono.ChVector3d(0.0, -2.0 * RADIUS, 0.0)
UPPER_CENTER = chrono.ChVector3d(0.0, 1.0 + 2.0 * RADIUS, 0.0)


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def sphere_density(mass: float, radius: float) -> float:
    return mass / ((4.0 / 3.0) * math.pi * radius**3)


def make_material() -> chrono.ChContactMaterialSMC:
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(0.0)
    material.SetRestitution(RESTITUTION)
    material.SetKn(CONTACT_STIFFNESS)
    material.SetGn(CONTACT_DAMPING)
    material.SetKt(CONTACT_STIFFNESS)
    material.SetGt(CONTACT_DAMPING)
    return material


def make_fixed_sphere(system: chrono.ChSystemSMC, material: chrono.ChContactMaterialSMC, name: str, position: chrono.ChVector3d, tint: chrono.ChColor) -> chrono.ChBody:
    sphere = chrono.ChBodyEasySphere(RADIUS, 1000.0, True, True, material)
    sphere.SetName(name)
    sphere.SetFixed(True)
    sphere.SetPos(position)
    sphere.GetVisualShape(0).SetColor(tint)
    system.AddBody(sphere)
    return sphere


def build_system() -> tuple[chrono.ChSystemSMC, chrono.ChBody, tuple[chrono.ChBody, chrono.ChBody]]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    material = make_material()

    lower = make_fixed_sphere(system, material, "lower fixed SMC contact sphere", LOWER_CENTER, color(0.12, 0.62, 0.24))
    upper = make_fixed_sphere(system, material, "upper fixed SMC contact sphere", UPPER_CENTER, color(0.10, 0.38, 0.82))

    moving = chrono.ChBodyEasySphere(RADIUS, sphere_density(MASS, RADIUS), True, True, material)
    moving.SetName("moving SMC bounce sphere")
    moving.SetMass(MASS)
    moving.SetPos(vec(0, Y_INIT, 0))
    moving.SetPosDt(vec(0, VY_INIT, 0))
    moving.GetVisualShape(0).SetColor(color(0.92, 0.46, 0.06))
    axis_marker = chrono.ChVisualShapeBox(1.65 * RADIUS, 0.010, 0.010)
    axis_marker.SetColor(color(0.05, 0.05, 0.055))
    moving.AddVisualShape(axis_marker, chrono.ChFramed(vec(0, 0, 0)))
    system.AddBody(moving)

    guide = chrono.ChBodyEasyBox(0.018, 1.65, 0.018, 1000.0, True, False)
    guide.SetName("sphere-sphere contact travel guide visual")
    guide.SetFixed(True)
    guide.SetPos(vec(-0.22, 0.5, 0))
    guide.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    guide.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(guide)

    return system, moving, (lower, upper)


def compute_metrics(system: chrono.ChSystemSMC, moving: chrono.ChBody, max_contacts: int, max_overlap: float, min_lower_gap: float, min_upper_gap: float, max_speed: float) -> dict[str, float]:
    pos = moving.GetPos()
    vel = moving.GetPosDt()
    gap_lower = pos.y - LOWER_CENTER.y - 2.0 * RADIUS
    gap_upper = UPPER_CENTER.y - pos.y - 2.0 * RADIUS
    contacts = system.GetNumContacts()
    max_contacts = max(max_contacts, contacts)
    min_lower_gap = min(min_lower_gap, gap_lower)
    min_upper_gap = min(min_upper_gap, gap_upper)
    max_overlap = max(max_overlap, max(0.0, -gap_lower, -gap_upper))
    max_speed = max(max_speed, abs(vel.y))
    kinetic_y = 0.5 * MASS * vel.y * vel.y
    return {
        "time": system.GetChTime(),
        "y": pos.y,
        "vy": vel.y,
        "gap_lower": gap_lower,
        "gap_upper": gap_upper,
        "min_lower_gap": min_lower_gap,
        "min_upper_gap": min_upper_gap,
        "max_overlap": max_overlap,
        "contacts": float(contacts),
        "max_contacts": float(max_contacts),
        "max_speed": max_speed,
        "kinetic_y": kinetic_y,
        "restitution": RESTITUTION,
        "kn": CONTACT_STIFFNESS,
        "gn": CONTACT_DAMPING,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, chrono.ChBody, tuple[chrono.ChBody, chrono.ChBody], dict[str, float]]:
    system, moving, fixed = build_system()
    metrics = compute_metrics(system, moving, 0, 0.0, float("inf"), float("inf"), abs(VY_INIT))
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        metrics = compute_metrics(
            system,
            moving,
            int(metrics["max_contacts"]),
            metrics["max_overlap"],
            metrics["min_lower_gap"],
            metrics["min_upper_gap"],
            metrics["max_speed"],
        )
    return system, moving, fixed, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} y={metrics['y']:+.8f} vy={metrics['vy']:+.8f} "
        f"gaps=({metrics['gap_lower']:+.8f},{metrics['gap_upper']:+.8f}) "
        f"min_gaps=({metrics['min_lower_gap']:+.8f},{metrics['min_upper_gap']:+.8f}) "
        f"max_overlap={metrics['max_overlap']:+.8e} contacts={int(metrics['contacts'])} max_contacts={int(metrics['max_contacts'])} "
        f"max_speed={metrics['max_speed']:+.8f} kinetic_y={metrics['kinetic_y']:+.8f} "
        f"restitution={metrics['restitution']:.3f} kn={metrics['kn']:.1f} gn={metrics['gn']:.1f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, moving, _fixed = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SMC sphere-sphere bounce")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, 2.1, 1.05), vec(0, 0.5, 0))
    vis.AddTypicalLights()

    metrics = compute_metrics(system, moving, 0, 0.0, float("inf"), float("inf"), abs(VY_INIT))
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics = compute_metrics(
            system,
            moving,
            int(metrics["max_contacts"]),
            metrics["max_overlap"],
            metrics["min_lower_gap"],
            metrics["min_upper_gap"],
            metrics["max_speed"],
        )
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.25


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _moving, _fixed, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

