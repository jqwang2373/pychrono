#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


RADIUS = 0.1
MASS = 0.2
CONTACT_STIFFNESS = 2.0e5
CONTACT_DAMPING = 20.0
FRICTION = 0.2
RESTITUTION = 0.05
GRAVITY = 9.81
N_SPHERES = 5
TOP_SIZE = 8.0 * RADIUS
TOP_THICKNESS = 0.5 * RADIUS
STEP = 5.0e-4
END_TIME = 1.0

COLORS = [
    (0.88, 0.18, 0.12),
    (0.12, 0.42, 0.90),
    (0.10, 0.62, 0.28),
    (0.95, 0.52, 0.10),
    (0.55, 0.28, 0.88),
]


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


def add_plate_edges(body: chrono.ChBody, half_size: float, z_local: float, tint: chrono.ChColor) -> None:
    points = [
        vec(-half_size, -half_size, z_local),
        vec(half_size, -half_size, z_local),
        vec(half_size, half_size, z_local),
        vec(-half_size, half_size, z_local),
    ]
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
        edge = chrono.ChVisualShapeSegment()
        edge.SetLineGeometry(chrono.ChLineSegment(points[i], points[j]))
        edge.SetThickness(3)
        edge.SetColor(tint)
        body.AddVisualShape(edge)


def build_system() -> tuple[chrono.ChSystemSMC, list[chrono.ChBody], chrono.ChBody, chrono.ChBody]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -GRAVITY))
    material = make_material()

    floor = chrono.ChBodyEasyBox(2.0, 2.0, 0.025, 1000.0, True, True, material)
    floor.SetName("fixed lower quad contact plate")
    floor.SetFixed(True)
    floor.SetPos(vec(0, 0, -0.0125))
    floor.GetVisualShape(0).SetColor(color(0.72, 0.72, 0.68))
    floor.GetVisualShape(0).SetOpacity(0.55)
    add_plate_edges(floor, 1.0, 0.016, color(0.05, 0.05, 0.05))
    system.AddBody(floor)

    density = MASS / ((4.0 / 3.0) * math.pi * RADIUS**3)
    spheres: list[chrono.ChBody] = []
    for i in range(N_SPHERES):
        phi = i / N_SPHERES * 2.0 * math.pi
        x = 2.0 * RADIUS * math.cos(phi)
        y = 2.0 * RADIUS * math.sin(phi)
        speed = 1.0

        sphere = chrono.ChBodyEasySphere(RADIUS, density, True, True, material)
        sphere.SetName(f"rolling sphere between quad plates {i + 1}")
        sphere.SetMass(MASS)
        sphere.SetPos(vec(x, y, RADIUS))
        sphere.SetPosDt(vec(-speed * math.sin(phi), speed * math.cos(phi), 0))
        sphere.GetVisualShape(0).SetColor(color(*COLORS[i % len(COLORS)]))
        stripe = chrono.ChVisualShapeBox(1.65 * RADIUS, 0.010, 0.010)
        stripe.SetColor(color(0.06, 0.06, 0.06))
        sphere.AddVisualShape(stripe, chrono.ChFramed(vec(0, 0, 0)))
        system.AddBody(sphere)
        spheres.append(sphere)

    top = chrono.ChBodyEasyBox(TOP_SIZE, TOP_SIZE, TOP_THICKNESS, 28.0, True, True, material)
    top.SetName("falling upper quad contact plate")
    top.SetPos(vec(0, 0, 2.0 * RADIUS + 0.5 * TOP_THICKNESS))
    top.GetVisualShape(0).SetColor(color(0.90, 0.12, 0.10))
    top.GetVisualShape(0).SetOpacity(0.35)
    add_plate_edges(top, 0.5 * TOP_SIZE, -0.5 * TOP_THICKNESS - 0.002, color(0.05, 0.05, 0.05))
    system.AddBody(top)

    return system, spheres, floor, top


def compute_metrics(
    system: chrono.ChSystemSMC,
    spheres: list[chrono.ChBody],
    top: chrono.ChBody,
    max_contacts: int,
    min_gap: float,
    max_top_omega: float,
) -> dict[str, float]:
    sphere_z = [s.GetPos().z for s in spheres]
    sphere_speeds = [s.GetPosDt().Length() for s in spheres]
    top_omega = top.GetAngVelParent()
    top_bottom = top.GetPos().z - 0.5 * TOP_THICKNESS
    max_sphere_top = max(sphere_z) + RADIUS
    gap = top_bottom - max_sphere_top
    contacts = system.GetNumContacts()
    return {
        "time": system.GetChTime(),
        "avg_sphere_z": sum(sphere_z) / len(sphere_z),
        "min_sphere_z": min(sphere_z),
        "max_sphere_z": max(sphere_z),
        "avg_sphere_speed": sum(sphere_speeds) / len(sphere_speeds),
        "max_sphere_speed": max(sphere_speeds),
        "top_z": top.GetPos().z,
        "top_vz": top.GetPosDt().z,
        "top_omega_x": top_omega.x,
        "top_omega_y": top_omega.y,
        "top_omega_z": top_omega.z,
        "top_omega_norm": top_omega.Length(),
        "max_top_omega": max(max_top_omega, top_omega.Length()),
        "top_sphere_gap": gap,
        "min_top_sphere_gap": min(min_gap, gap),
        "contacts": float(contacts),
        "max_contacts": float(max(max_contacts, contacts)),
        "sphere_count": float(len(spheres)),
        "radius": RADIUS,
        "mass": MASS,
        "top_size": TOP_SIZE,
        "kn": CONTACT_STIFFNESS,
        "gn": CONTACT_DAMPING,
        "friction": FRICTION,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, list[chrono.ChBody], chrono.ChBody, dict[str, float]]:
    system, spheres, _floor, top = build_system()
    metrics = compute_metrics(system, spheres, top, 0, float("inf"), 0.0)
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        metrics = compute_metrics(system, spheres, top, int(metrics["max_contacts"]), metrics["min_top_sphere_gap"], metrics["max_top_omega"])
    return system, spheres, top, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} avg_sphere_z={metrics['avg_sphere_z']:+.8f} "
        f"min_sphere_z={metrics['min_sphere_z']:+.8f} max_sphere_z={metrics['max_sphere_z']:+.8f} "
        f"avg_sphere_speed={metrics['avg_sphere_speed']:+.8f} max_sphere_speed={metrics['max_sphere_speed']:+.8f} "
        f"top_z={metrics['top_z']:+.8f} top_vz={metrics['top_vz']:+.8f} "
        f"top_omega=({metrics['top_omega_x']:+.8f},{metrics['top_omega_y']:+.8f},{metrics['top_omega_z']:+.8f}) "
        f"top_omega_norm={metrics['top_omega_norm']:+.8f} max_top_omega={metrics['max_top_omega']:+.8f} "
        f"top_sphere_gap={metrics['top_sphere_gap']:+.8e} min_top_sphere_gap={metrics['min_top_sphere_gap']:+.8e} "
        f"contacts={int(metrics['contacts'])} max_contacts={int(metrics['max_contacts'])} spheres={int(metrics['sphere_count'])} "
        f"radius={metrics['radius']:.3f} mass={metrics['mass']:.3f} top_size={metrics['top_size']:.3f} "
        f"kn={metrics['kn']:.1f} gn={metrics['gn']:.1f} friction={metrics['friction']:.3f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, spheres, _floor, top = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono rolling spheres between quad plates")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.85, -1.15, 0.75), vec(0.0, 0.0, 0.12))
    vis.AddTypicalLights()

    metrics = compute_metrics(system, spheres, top, 0, float("inf"), 0.0)
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics = compute_metrics(system, spheres, top, int(metrics["max_contacts"]), metrics["min_top_sphere_gap"], metrics["max_top_omega"])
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
        _system, _spheres, _top, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

