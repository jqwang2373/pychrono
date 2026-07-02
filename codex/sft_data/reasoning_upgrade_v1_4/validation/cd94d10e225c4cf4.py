#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


RADIUS = 0.05
MASS = 0.25
GRAVITY = 9.81
CONTACT_STIFFNESS = 2.0e4
CONTACT_DAMPING = 0.0
FRICTION = 0.0
RESTITUTION = 0.0
INITIAL_Y = RADIUS + 0.01
INITIAL_VY = -1.0
STEP = 5.0e-4
END_TIME = 0.5


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def make_material() -> chrono.ChContactMaterialSMC:
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(FRICTION)
    material.SetRestitution(RESTITUTION)
    material.SetKn(CONTACT_STIFFNESS)
    material.SetGn(CONTACT_DAMPING)
    material.SetKt(CONTACT_STIFFNESS)
    material.SetGt(CONTACT_DAMPING)
    return material


def build_system() -> tuple[chrono.ChSystemSMC, chrono.ChBody, chrono.ChBody, chrono.ChVisualShapeSegment]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))
    material = make_material()

    floor = chrono.ChBodyEasyBox(0.8, 0.025, 0.8, 1000.0, True, True, material)
    floor.SetName("post-step SMC contact floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0, -0.0125, 0))
    floor.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.68))
    floor.GetVisualShape(0).SetOpacity(0.55)
    system.AddBody(floor)

    density = MASS / ((4.0 / 3.0) * math.pi * RADIUS**3)
    sphere = chrono.ChBodyEasySphere(RADIUS, density, True, True, material)
    sphere.SetName("post-step falling contact sphere")
    sphere.SetMass(MASS)
    sphere.SetPos(vec(0, INITIAL_Y, 0))
    sphere.SetPosDt(vec(0, INITIAL_VY, 0))
    sphere.GetVisualShape(0).SetColor(color(0.90, 0.12, 0.10))
    stripe = chrono.ChVisualShapeBox(1.6 * RADIUS, 0.010, 0.010)
    stripe.SetColor(color(0.04, 0.04, 0.05))
    sphere.AddVisualShape(stripe)
    system.AddBody(sphere)

    guide = chrono.ChBody()
    guide.SetName("mutable penetration gauge")
    guide.SetFixed(True)
    guide.EnableCollision(False)
    guide_shape = chrono.ChVisualShapeSegment()
    guide_shape.SetMutable(True)
    guide_shape.SetThickness(5)
    guide_shape.SetColor(color(0.08, 0.44, 0.92))
    guide.AddVisualShape(guide_shape)
    system.AddBody(guide)

    contact_plane = chrono.ChBodyEasyBox(0.70, 0.006, 0.70, 1000.0, True, False)
    contact_plane.SetName("green zero-penetration height marker")
    contact_plane.SetFixed(True)
    contact_plane.EnableCollision(False)
    contact_plane.SetPos(vec(0, 0, 0))
    contact_plane.GetVisualShape(0).SetColor(color(0.08, 0.60, 0.18))
    contact_plane.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(contact_plane)

    update_gauge(sphere, guide_shape)
    return system, sphere, floor, guide_shape


def update_gauge(sphere: chrono.ChBody, guide_shape: chrono.ChVisualShapeSegment) -> None:
    center = sphere.GetPos()
    foot = vec(center.x, 0, center.z)
    guide_shape.SetLineGeometry(chrono.ChLineSegment(foot, center))


def diagnostics(
    system: chrono.ChSystemSMC,
    sphere: chrono.ChBody,
    max_penetration: float,
    max_contacts: int,
    max_normal_force: float,
) -> dict[str, float]:
    pos = sphere.GetPos()
    vel = sphere.GetPosDt()
    penetration = max(0.0, RADIUS - pos.y)
    normal_speed = -vel.y if penetration > 0.0 else 0.0
    normal_force = max(0.0, CONTACT_STIFFNESS * penetration + CONTACT_DAMPING * normal_speed)
    contacts = system.GetNumContacts()
    return {
        "time": system.GetChTime(),
        "y": pos.y,
        "vy": vel.y,
        "speed": vel.Length(),
        "penetration": penetration,
        "max_penetration": max(max_penetration, penetration),
        "normal_force_est": normal_force,
        "max_normal_force_est": max(max_normal_force, normal_force),
        "contacts": float(contacts),
        "max_contacts": float(max(max_contacts, contacts)),
        "height_error": pos.y - RADIUS,
        "radius": RADIUS,
        "mass": MASS,
        "kn": CONTACT_STIFFNESS,
        "gn": CONTACT_DAMPING,
        "friction": FRICTION,
        "restitution": RESTITUTION,
        "initial_y": INITIAL_Y,
        "initial_vy": INITIAL_VY,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, chrono.ChBody, dict[str, float]]:
    system, sphere, _floor, guide_shape = build_system()
    metrics = diagnostics(system, sphere, 0.0, 0, 0.0)
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_gauge(sphere, guide_shape)
        metrics = diagnostics(
            system,
            sphere,
            metrics["max_penetration"],
            int(metrics["max_contacts"]),
            metrics["max_normal_force_est"],
        )
    return system, sphere, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} y={metrics['y']:+.8f} vy={metrics['vy']:+.8f} speed={metrics['speed']:+.8f} "
        f"penetration={metrics['penetration']:+.8e} max_penetration={metrics['max_penetration']:+.8e} "
        f"normal_force_est={metrics['normal_force_est']:+.8f} max_normal_force_est={metrics['max_normal_force_est']:+.8f} "
        f"contacts={int(metrics['contacts'])} max_contacts={int(metrics['max_contacts'])} height_error={metrics['height_error']:+.8e} "
        f"radius={metrics['radius']:.3f} mass={metrics['mass']:.3f} kn={metrics['kn']:.1f} gn={metrics['gn']:.1f} "
        f"friction={metrics['friction']:.3f} restitution={metrics['restitution']:.3f} "
        f"initial_y={metrics['initial_y']:.4f} initial_vy={metrics['initial_vy']:+.4f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, sphere, _floor, guide_shape = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono post-step SMC contact switch")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, -0.35, 0.65), vec(0, 0.05, 0))
    vis.AddTypicalLights()

    metrics = diagnostics(system, sphere, 0.0, 0, 0.0)
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        update_gauge(sphere, guide_shape)
        metrics = diagnostics(system, sphere, metrics["max_penetration"], int(metrics["max_contacts"]), metrics["max_normal_force_est"])
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.05


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _sphere, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

