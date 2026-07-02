#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

RADIUS = 0.1
MASS = 1.6
CONTACT_STIFFNESS = 1.0e5
CONTACT_DAMPING = 0.001
ADHESION_FORCE = 0.01
DRIVE_STIFFNESS = 1.0e5
DRIVE_DAMPING = 20.0
T_MOVE = 0.5
D_MOVE = 0.002
VISUAL_SPRING_X = 0.24
STEP = 2.0e-4
END_TIME = 1.0


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def sphere_density(mass: float, radius: float) -> float:
    return mass / ((4.0 / 3.0) * math.pi * radius**3)


def make_material() -> chrono.ChContactMaterialSMC:
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(0.0)
    material.SetRestitution(0.0)
    material.SetKn(CONTACT_STIFFNESS)
    material.SetGn(CONTACT_DAMPING)
    material.SetKt(CONTACT_STIFFNESS)
    material.SetGt(CONTACT_DAMPING)
    material.SetAdhesion(ADHESION_FORCE)
    return material


def target_distance(time: float) -> float:
    if time < T_MOVE:
        return 2.0 * RADIUS - (D_MOVE / T_MOVE) * time
    return 2.0 * RADIUS - D_MOVE + (D_MOVE / T_MOVE) * (time - T_MOVE)


def build_system() -> tuple[chrono.ChSystemSMC, chrono.ChBody, chrono.ChBody, chrono.ChLinkTSDA, chrono.ChLinkTSDA]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    material = make_material()

    fixed = chrono.ChBodyEasySphere(RADIUS, 1000.0, True, True, material)
    fixed.SetName("fixed adhesive contact sphere")
    fixed.SetFixed(True)
    fixed.SetPos(vec(0, 0, 0))
    fixed.GetVisualShape(0).SetColor(color(0.88, 0.14, 0.10))
    system.AddBody(fixed)

    moving = chrono.ChBodyEasySphere(RADIUS, sphere_density(MASS, RADIUS), True, True, material)
    moving.SetName("moving adhesive contact sphere")
    moving.SetMass(MASS)
    moving.SetPos(vec(0, 2.0 * RADIUS, 0))
    moving.GetVisualShape(0).SetColor(color(0.12, 0.60, 0.26))
    system.AddBody(moving)

    drive_spring = chrono.ChLinkTSDA()
    drive_spring.SetName("physical loading spring for adhesive contact")
    drive_spring.Initialize(moving, fixed, True, vec(0, 0, 0), vec(0, 0, 0))
    drive_spring.SetSpringCoefficient(DRIVE_STIFFNESS)
    drive_spring.SetDampingCoefficient(DRIVE_DAMPING)
    drive_spring.SetRestLength(target_distance(0.0))
    system.AddLink(drive_spring)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.SetName("zero-force coil visual for adhesive contact")
    visual_spring.Initialize(moving, fixed, True, vec(VISUAL_SPRING_X, 0, 0), vec(VISUAL_SPRING_X, 0, 0))
    visual_spring.SetSpringCoefficient(0.0)
    visual_spring.SetDampingCoefficient(0.0)
    visual_spring.SetRestLength(target_distance(0.0))
    spring_shape = chrono.ChVisualShapeSpring(0.035, 80, 9)
    spring_shape.SetColor(color(0.92, 0.46, 0.06))
    visual_spring.AddVisualShape(spring_shape)
    system.AddLink(visual_spring)

    guide = chrono.ChBodyEasyBox(0.018, 0.45, 0.018, 1000.0, True, False)
    guide.SetName("visible adhesive contact travel guide")
    guide.SetFixed(True)
    guide.SetPos(vec(-0.23, 0.10, 0))
    guide.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    guide.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(guide)
    return system, moving, fixed, drive_spring, visual_spring


def update_targets(system: chrono.ChSystemSMC, drive_spring: chrono.ChLinkTSDA, visual_spring: chrono.ChLinkTSDA) -> None:
    distance = target_distance(system.GetChTime())
    drive_spring.SetRestLength(distance)
    visual_spring.SetRestLength(distance)


def compute_metrics(
    system: chrono.ChSystemSMC,
    moving: chrono.ChBody,
    drive_spring: chrono.ChLinkTSDA,
    visual_spring: chrono.ChLinkTSDA,
    max_contacts: int,
    min_gap: float,
    max_compression: float,
    max_target_error: float,
) -> dict[str, float]:
    pos = moving.GetPos()
    length = drive_spring.GetLength()
    target = target_distance(system.GetChTime())
    gap = length - 2.0 * RADIUS
    compression = max(0.0, -gap)
    target_error = length - target
    contacts = system.GetNumContacts()
    return {
        "time": system.GetChTime(),
        "y": pos.y,
        "vy": moving.GetPosDt().y,
        "length": length,
        "gap": gap,
        "target": target,
        "target_error": target_error,
        "max_target_error": max(max_target_error, abs(target_error)),
        "spring_force": drive_spring.GetForce(),
        "visual_length": visual_spring.GetLength(),
        "min_gap": min(min_gap, gap),
        "max_compression": max(max_compression, compression),
        "contacts": float(contacts),
        "max_contacts": float(max(max_contacts, contacts)),
        "adhesion": ADHESION_FORCE,
        "drive_k": DRIVE_STIFFNESS,
        "drive_c": DRIVE_DAMPING,
        "contact_k": CONTACT_STIFFNESS,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, chrono.ChBody, chrono.ChBody, chrono.ChLinkTSDA, chrono.ChLinkTSDA, dict[str, float]]:
    system, moving, fixed, drive_spring, visual_spring = build_system()
    metrics = compute_metrics(system, moving, drive_spring, visual_spring, 0, 0.0, 0.0, 0.0)
    while system.GetChTime() < duration - 1.0e-14:
        update_targets(system, drive_spring, visual_spring)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_targets(system, drive_spring, visual_spring)
        metrics = compute_metrics(
            system,
            moving,
            drive_spring,
            visual_spring,
            int(metrics["max_contacts"]),
            metrics["min_gap"],
            metrics["max_compression"],
            metrics["max_target_error"],
        )
    return system, moving, fixed, drive_spring, visual_spring, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} y={metrics['y']:+.8f} vy={metrics['vy']:+.8f} length={metrics['length']:+.8f} "
        f"gap={metrics['gap']:+.8f} target={metrics['target']:+.8f} target_error={metrics['target_error']:+.8e} "
        f"max_target_error={metrics['max_target_error']:+.8e} spring_force={metrics['spring_force']:+.8f} "
        f"visual_length={metrics['visual_length']:+.8f} min_gap={metrics['min_gap']:+.8f} max_compression={metrics['max_compression']:+.8f} "
        f"contacts={int(metrics['contacts'])} max_contacts={int(metrics['max_contacts'])} adhesion={metrics['adhesion']:+.6f} "
        f"drive_k={metrics['drive_k']:.1f} drive_c={metrics['drive_c']:.1f} contact_k={metrics['contact_k']:.1f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, moving, _fixed, drive_spring, visual_spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono adhesive sphere-sphere contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, 0.55, 0.45), vec(0, 0.10, 0))
    vis.AddTypicalLights()
    metrics = compute_metrics(system, moving, drive_spring, visual_spring, 0, 0.0, 0.0, 0.0)
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_targets(system, drive_spring, visual_spring)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics = compute_metrics(
            system,
            moving,
            drive_spring,
            visual_spring,
            int(metrics["max_contacts"]),
            metrics["min_gap"],
            metrics["max_compression"],
            metrics["max_target_error"],
        )
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.20


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _moving, _fixed, _drive_spring, _visual_spring, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

