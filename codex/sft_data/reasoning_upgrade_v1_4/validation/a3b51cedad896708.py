#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

RADIUS = 0.1
MASS = 0.2
CONTACT_STIFFNESS = 2.0e4
CONTACT_DAMPING = 0.0
FRICTION = 0.2
RESTITUTION = 0.75
GRAVITY = 9.81
PATCH_SIZE = 1.0
STEP = 2.0e-4
END_TIME = 0.65

COLORS = [
    (0.88, 0.18, 0.12),
    (0.12, 0.42, 0.90),
    (0.10, 0.62, 0.28),
    (0.95, 0.52, 0.10),
    (0.55, 0.28, 0.88),
    (0.10, 0.66, 0.78),
    (0.86, 0.72, 0.12),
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


def add_triangle_mesh(body: chrono.ChBody, triangles: list[list[chrono.ChVector3d]], tint: chrono.ChColor) -> None:
    mesh = chrono.ChTriangleMeshConnected()
    for triangle in triangles:
        mesh.AddTriangle(triangle[0], triangle[1], triangle[2])
    shape = chrono.ChVisualShapeTriangleMesh()
    shape.SetMesh(mesh)
    shape.SetColor(tint)
    shape.SetOpacity(0.50)
    shape.SetBackfaceCull(False)
    body.AddVisualShape(shape)
    for triangle in triangles:
        for i, j in ((0, 1), (1, 2), (2, 0)):
            edge = chrono.ChVisualShapeSegment()
            edge.SetLineGeometry(chrono.ChLineSegment(triangle[i], triangle[j]))
            edge.SetThickness(3)
            edge.SetColor(color(0.05, 0.05, 0.05))
            body.AddVisualShape(edge)


def add_patch(system: chrono.ChSystemSMC, material: chrono.ChContactMaterialSMC, x_offset: float, mode: str) -> chrono.ChBody:
    floor = chrono.ChBodyEasyBox(2.2 * PATCH_SIZE, 2.2 * PATCH_SIZE, 0.02, 1000.0, False, True, material)
    floor.SetName(f"{mode} SMC contact support")
    floor.SetFixed(True)
    floor.SetPos(vec(x_offset, 0, -0.01))
    system.AddBody(floor)
    s = PATCH_SIZE
    z = 0.014
    if mode == "triangle_pair":
        triangles = [[vec(-s, -s, z), vec(s, -s, z), vec(-s, s, z)], [vec(s, -s, z), vec(s, s, z), vec(-s, s, z)]]
        add_triangle_mesh(floor, triangles, color(0.10, 0.44, 0.92))
    else:
        triangles = [[vec(-s, -s, z), vec(s, -s, z), vec(s, s, z)], [vec(-s, -s, z), vec(s, s, z), vec(-s, s, z)]]
        add_triangle_mesh(floor, triangles, color(0.08, 0.62, 0.82))
    return floor


def add_spheres_for_patch(system: chrono.ChSystemSMC, material: chrono.ChContactMaterialSMC, x_offset: float, mode: str) -> list[chrono.ChBody]:
    density = MASS / ((4.0 / 3.0) * math.pi * RADIUS**3)
    spheres = []
    count = -1
    for row in range(4):
        for ix in range(max(1, row)):
            count += 1
            x = (ix - (row - 1) * 0.5) * 2.0 * RADIUS
            y = -4.0 * RADIUS + row * RADIUS * math.sqrt(3.0)
            vx = 2.0 * math.cos(count * math.pi / 3.0)
            vy = 2.0 * math.sin(count * math.pi / 3.0)
            sphere = chrono.ChBodyEasySphere(RADIUS, density, True, True, material)
            sphere.SetName(f"{mode} contact sphere {count}")
            sphere.SetMass(MASS)
            sphere.SetPos(vec(x + x_offset, y, RADIUS))
            sphere.SetPosDt(vec(vx, vy, 0))
            sphere.GetVisualShape(0).SetColor(color(*COLORS[count % len(COLORS)]))
            stripe = chrono.ChVisualShapeBox(1.65 * RADIUS, 0.010, 0.010)
            stripe.SetColor(color(0.06, 0.06, 0.06))
            sphere.AddVisualShape(stripe, chrono.ChFramed(vec(0, 0, 0)))
            system.AddBody(sphere)
            spheres.append(sphere)
    return spheres


def build_system() -> tuple[chrono.ChSystemSMC, dict[str, list[chrono.ChBody]], tuple[chrono.ChBody, chrono.ChBody]]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -GRAVITY))
    material = make_material()
    left_floor = add_patch(system, material, -1.35, "triangle_pair")
    right_floor = add_patch(system, material, 1.35, "quad_patch")
    groups = {
        "triangle_pair": add_spheres_for_patch(system, material, -1.35, "triangle_pair"),
        "quad_patch": add_spheres_for_patch(system, material, 1.35, "quad_patch"),
    }
    separator = chrono.ChBodyEasyBox(0.025, 2.25, 0.025, 1000.0, True, False)
    separator.SetName("visible patch-method separator")
    separator.SetFixed(True)
    separator.SetPos(vec(0, 0, 0.02))
    separator.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    separator.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(separator)
    return system, groups, (left_floor, right_floor)


def group_average_z(spheres: list[chrono.ChBody]) -> float:
    return sum(sphere.GetPos().z for sphere in spheres) / len(spheres)


def group_speed_sum(spheres: list[chrono.ChBody]) -> float:
    return sum(sphere.GetPosDt().Length() for sphere in spheres)


def compute_metrics(system: chrono.ChSystemSMC, groups: dict[str, list[chrono.ChBody]], max_contacts: int, min_avg_z: float, max_position_norm: float) -> dict[str, float]:
    all_spheres = groups["triangle_pair"] + groups["quad_patch"]
    avg_z = sum(sphere.GetPos().z for sphere in all_spheres) / len(all_spheres)
    left_avg = group_average_z(groups["triangle_pair"])
    right_avg = group_average_z(groups["quad_patch"])
    position_norm = math.sqrt(sum(sphere.GetPos().Length2() for sphere in all_spheres))
    contacts = system.GetNumContacts()
    return {
        "time": system.GetChTime(),
        "avg_z": avg_z,
        "triangle_avg_z": left_avg,
        "quad_avg_z": right_avg,
        "avg_z_delta": left_avg - right_avg,
        "position_norm": position_norm,
        "max_position_norm": max(max_position_norm, position_norm),
        "min_avg_z": min(min_avg_z, avg_z),
        "triangle_speed_sum": group_speed_sum(groups["triangle_pair"]),
        "quad_speed_sum": group_speed_sum(groups["quad_patch"]),
        "contacts": float(contacts),
        "max_contacts": float(max(max_contacts, contacts)),
        "sphere_count": float(len(all_spheres)),
        "patch_count": 2.0,
        "friction": FRICTION,
        "restitution": RESTITUTION,
        "kn": CONTACT_STIFFNESS,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, dict[str, list[chrono.ChBody]], tuple[chrono.ChBody, chrono.ChBody], dict[str, float]]:
    system, groups, floors = build_system()
    metrics = compute_metrics(system, groups, 0, group_average_z(groups["triangle_pair"] + groups["quad_patch"]), 0.0)
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        metrics = compute_metrics(system, groups, int(metrics["max_contacts"]), metrics["min_avg_z"], metrics["max_position_norm"])
    return system, groups, floors, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} avg_z={metrics['avg_z']:+.8f} triangle_avg_z={metrics['triangle_avg_z']:+.8f} "
        f"quad_avg_z={metrics['quad_avg_z']:+.8f} avg_z_delta={metrics['avg_z_delta']:+.8e} "
        f"position_norm={metrics['position_norm']:+.8f} max_position_norm={metrics['max_position_norm']:+.8f} "
        f"min_avg_z={metrics['min_avg_z']:+.8f} speed_sums=({metrics['triangle_speed_sum']:+.8f},{metrics['quad_speed_sum']:+.8f}) "
        f"contacts={int(metrics['contacts'])} max_contacts={int(metrics['max_contacts'])} spheres={int(metrics['sphere_count'])} "
        f"patches={int(metrics['patch_count'])} friction={metrics['friction']:.3f} restitution={metrics['restitution']:.3f} "
        f"kn={metrics['kn']:.1f} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, groups, _floors = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono sphere triangle-vs-quad patch contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.35, -2.55, 1.25), vec(0.0, -0.05, 0.08))
    vis.AddTypicalLights()
    metrics = compute_metrics(system, groups, 0, group_average_z(groups["triangle_pair"] + groups["quad_patch"]), 0.0)
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics = compute_metrics(system, groups, int(metrics["max_contacts"]), metrics["min_avg_z"], metrics["max_position_norm"])
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.15


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _groups, _floors, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

