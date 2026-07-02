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
STEP = 0.0004

LOWER_CENTER = chrono.ChVector3d(0.0, -2.0 * RADIUS, 0.0)
UPPER_CENTER = chrono.ChVector3d(0.0, 1.0 + 2.0 * RADIUS, 0.0)


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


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


def make_fixed_sphere(
    system: chrono.ChSystemSMC,
    material: chrono.ChContactMaterialSMC,
    name: str,
    position: chrono.ChVector3d,
) -> chrono.ChBody:
    sphere = chrono.ChBodyEasySphere(RADIUS, 1000.0, True, True, material)
    sphere.SetName(name)
    sphere.SetFixed(True)
    sphere.SetPos(position)
    sphere.GetVisualShape(0).SetColor(color(0.12, 0.62, 0.24))
    system.AddBody(sphere)
    return sphere


def build_system() -> tuple[chrono.ChSystemSMC, chrono.ChBody, tuple[chrono.ChBody, chrono.ChBody]]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    material = make_material()

    lower = make_fixed_sphere(system, material, "lower fixed contact sphere", LOWER_CENTER)
    upper = make_fixed_sphere(system, material, "upper fixed contact sphere", UPPER_CENTER)

    moving = chrono.ChBodyEasySphere(RADIUS, sphere_density(MASS, RADIUS), True, True, material)
    moving.SetName("moving restitution test sphere")
    moving.SetMass(MASS)
    moving.SetPos(chrono.ChVector3d(0, Y_INIT, 0))
    moving.SetPosDt(chrono.ChVector3d(0, VY_INIT, 0))
    moving.GetVisualShape(0).SetColor(color(0.92, 0.46, 0.06))
    system.AddBody(moving)

    guide = chrono.ChBodyEasyBox(0.018, 1.65, 0.018, 1000.0, True, False)
    guide.SetName("visual travel guide")
    guide.SetFixed(True)
    guide.SetPos(chrono.ChVector3d(-0.22, 0.5, 0))
    guide.GetVisualShape(0).SetColor(color(0.1, 0.1, 0.1))
    guide.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(guide)

    return system, moving, (lower, upper)


def compute_metrics(
    system: chrono.ChSystemSMC,
    moving: chrono.ChBody,
    min_gap: float,
    max_contacts: int,
    max_speed: float,
) -> tuple[dict[str, float], float, int, float]:
    pos = moving.GetPos()
    vel = moving.GetPosDt()
    lower_gap = pos.y - LOWER_CENTER.y - 2.0 * RADIUS
    upper_gap = UPPER_CENTER.y - pos.y - 2.0 * RADIUS
    current_min_gap = min(lower_gap, upper_gap)
    contacts = system.GetNumContacts()
    speed = vel.Length()
    min_gap = min(min_gap, current_min_gap)
    max_contacts = max(max_contacts, contacts)
    max_speed = max(max_speed, speed)
    kinetic = 0.5 * MASS * speed * speed
    metrics = {
        "time": system.GetChTime(),
        "y": pos.y,
        "vy": vel.y,
        "speed": speed,
        "lower_gap": lower_gap,
        "upper_gap": upper_gap,
        "min_gap": min_gap,
        "contacts": float(contacts),
        "max_contacts": float(max_contacts),
        "max_speed": max_speed,
        "kinetic": kinetic,
        "kn": CONTACT_STIFFNESS,
        "gn": CONTACT_DAMPING,
        "restitution": RESTITUTION,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return metrics, min_gap, max_contacts, max_speed


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, chrono.ChBody, dict[str, float]]:
    system, moving, _ = build_system()
    min_gap = min(
        moving.GetPos().y - LOWER_CENTER.y - 2.0 * RADIUS,
        UPPER_CENTER.y - moving.GetPos().y - 2.0 * RADIUS,
    )
    max_contacts = 0
    max_speed = moving.GetPosDt().Length()
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, min_gap, max_contacts, max_speed = compute_metrics(system, moving, min_gap, max_contacts, max_speed)
    return system, moving, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} y={metrics['y']:+.8f} vy={metrics['vy']:+.8f} "
        f"speed={metrics['speed']:+.8f} lower_gap={metrics['lower_gap']:+.8e} "
        f"upper_gap={metrics['upper_gap']:+.8e} min_gap={metrics['min_gap']:+.8e} "
        f"contacts={int(metrics['contacts'])} max_contacts={int(metrics['max_contacts'])} "
        f"max_speed={metrics['max_speed']:+.8f} kinetic={metrics['kinetic']:+.8f} "
        f"kn={metrics['kn']:.1f} gn={metrics['gn']:.1f} restitution={metrics['restitution']:.3f} "
        f"radius={RADIUS:.3f} mass={MASS:.3f} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, moving, _ = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SMC sphere-sphere restitution test")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.55, 2.1, 1.05), chrono.ChVector3d(0, 0.5, 0))
    vis.AddTypicalLights()

    min_gap = min(
        moving.GetPos().y - LOWER_CENTER.y - 2.0 * RADIUS,
        UPPER_CENTER.y - moving.GetPos().y - 2.0 * RADIUS,
    )
    max_contacts = 0
    max_speed = moving.GetPosDt().Length()
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, min_gap, max_contacts, max_speed = compute_metrics(system, moving, min_gap, max_contacts, max_speed)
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
        _, _, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

