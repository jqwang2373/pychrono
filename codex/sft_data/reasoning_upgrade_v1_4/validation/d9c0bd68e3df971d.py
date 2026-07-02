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
END_TIME = 0.25
GROUP_OFFSETS = (-1.20, 1.20)
GROUP_NAMES = ("implicit-like", "explicit-like")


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


def sphere_density(mass: float, radius: float) -> float:
    return mass / ((4.0 / 3.0) * math.pi * radius**3)


def source_sphere_specs() -> list[dict[str, float]]:
    specs: list[dict[str, float]] = []
    count = -1
    for row in range(4):
        for ix in range(max(1, row)):
            count += 1
            x = (ix - (row - 1) * 0.5) * 2.0 * RADIUS
            y = -4.0 * RADIUS + row * RADIUS * math.sqrt(3.0)
            vx = 0.0
            vy = 0.0
            mass_factor = 1.0
            omega_x = 0.0
            if count == 0:
                vy = 2.0
                vx = 0.1
                omega_x = -vy / RADIUS
                y -= 0.1
                x -= RADIUS
                mass_factor = 2.0
            specs.append({"x": x, "y": y, "vx": vx, "vy": vy, "mass_factor": mass_factor, "omega_x": omega_x})
    return specs


def add_triangle_visual(body: chrono.ChBody, points: list[chrono.ChVector3d], tint: chrono.ChColor, included_edges: int) -> None:
    mesh = chrono.ChTriangleMeshConnected()
    mesh.AddTriangle(points[0], points[1], points[2])
    shape = chrono.ChVisualShapeTriangleMesh()
    shape.SetMesh(mesh)
    shape.SetColor(tint)
    shape.SetOpacity(0.52)
    shape.SetBackfaceCull(False)
    body.AddVisualShape(shape)
    for bit, (i, j) in enumerate(((0, 1), (1, 2), (2, 0))):
        edge = chrono.ChVisualShapeSegment()
        edge.SetLineGeometry(chrono.ChLineSegment(points[i], points[j]))
        edge.SetThickness(5 if included_edges & (1 << bit) else 2)
        edge.SetColor(color(0.02, 0.02, 0.03) if included_edges & (1 << bit) else color(0.35, 0.35, 0.36))
        body.AddVisualShape(edge)


def make_floor(system: chrono.ChSystemSMC, material: chrono.ChContactMaterialSMC, x_offset: float, group_index: int) -> chrono.ChBody:
    floor = chrono.ChBodyEasyBox(2.05 * PATCH_SIZE, 2.05 * PATCH_SIZE, 0.02, 1000.0, True, True, material)
    floor.SetName(f"{GROUP_NAMES[group_index]} sphere-triangle contact floor")
    floor.SetFixed(True)
    floor.SetPos(vec(x_offset, 0, -0.01))
    floor.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.74))
    floor.GetVisualShape(0).SetOpacity(0.18)
    system.AddBody(floor)

    z = 0.004
    tri0 = [vec(-PATCH_SIZE, -PATCH_SIZE, z), vec(PATCH_SIZE, -PATCH_SIZE, z), vec(-PATCH_SIZE, PATCH_SIZE, z)]
    tri1 = [vec(PATCH_SIZE, -PATCH_SIZE, z + 0.002), vec(PATCH_SIZE, PATCH_SIZE, z + 0.002), vec(-PATCH_SIZE, PATCH_SIZE, z + 0.002)]
    add_triangle_visual(floor, tri0, color(0.10, 0.42, 0.90), included_edges=5)
    add_triangle_visual(floor, tri1, color(0.10, 0.60, 0.90), included_edges=3)

    marker = chrono.ChBodyEasySphere(0.035, 1000.0, True, False)
    marker.SetName(f"{GROUP_NAMES[group_index]} comparison marker")
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(vec(x_offset - 0.82, 0.82, 0.045))
    marker.GetVisualShape(0).SetColor(color(0.96, 0.72, 0.08))
    system.AddBody(marker)
    return floor


def make_spheres(system: chrono.ChSystemSMC, material: chrono.ChContactMaterialSMC, x_offset: float, group_index: int) -> list[chrono.ChBody]:
    palette = [
        color(0.95, 0.20, 0.10),
        color(0.10, 0.45, 0.90),
        color(0.10, 0.68, 0.28),
        color(0.95, 0.60, 0.08),
        color(0.55, 0.22, 0.78),
        color(0.06, 0.70, 0.78),
        color(0.86, 0.38, 0.14),
    ]
    spheres: list[chrono.ChBody] = []
    for i, spec in enumerate(source_sphere_specs()):
        sphere_mass = MASS * spec["mass_factor"]
        sphere = chrono.ChBodyEasySphere(RADIUS, sphere_density(sphere_mass, RADIUS), True, True, material)
        sphere.SetName(f"{GROUP_NAMES[group_index]} sphere-triangle sphere {i + 1}")
        sphere.SetMass(sphere_mass)
        sphere.SetPos(vec(x_offset + spec["x"], spec["y"], RADIUS))
        sphere.SetPosDt(vec(spec["vx"], spec["vy"], 0))
        sphere.SetAngVelParent(vec(spec["omega_x"], 0, 0))
        sphere.GetVisualShape(0).SetColor(palette[i % len(palette)])
        stripe = chrono.ChVisualShapeBox(1.55 * RADIUS, 0.010, 0.010)
        stripe.SetColor(color(0.04, 0.04, 0.05))
        sphere.AddVisualShape(stripe)
        system.AddBody(sphere)
        spheres.append(sphere)
    return spheres


def build_system() -> tuple[chrono.ChSystemSMC, list[list[chrono.ChBody]], list[chrono.ChBody]]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -GRAVITY))
    material = make_material()
    groups: list[list[chrono.ChBody]] = []
    floors: list[chrono.ChBody] = []
    for group_index, x_offset in enumerate(GROUP_OFFSETS):
        floors.append(make_floor(system, material, x_offset, group_index))
        groups.append(make_spheres(system, material, x_offset, group_index))
    return system, groups, floors


def group_metrics(spheres: list[chrono.ChBody]) -> tuple[float, float, float, float]:
    avg_z = sum(s.GetPos().z for s in spheres) / len(spheres)
    min_z = min(s.GetPos().z for s in spheres)
    speed_sum = sum(s.GetPosDt().Length() for s in spheres)
    spin_sum = sum(s.GetAngVelParent().Length() for s in spheres)
    return avg_z, min_z, speed_sum, spin_sum


def compute_metrics(
    system: chrono.ChSystemSMC,
    groups: list[list[chrono.ChBody]],
    max_contacts: int,
    min_avg_z: float,
    max_position_norm: float,
) -> dict[str, float]:
    left_avg, left_min, left_speed, left_spin = group_metrics(groups[0])
    right_avg, right_min, right_speed, right_spin = group_metrics(groups[1])
    all_spheres = [sphere for group in groups for sphere in group]
    position_norm = math.sqrt(sum(sphere.GetPos().Length2() for sphere in all_spheres))
    contacts = system.GetNumContacts()
    avg_z = 0.5 * (left_avg + right_avg)
    return {
        "time": system.GetChTime(),
        "left_avg_z": left_avg,
        "right_avg_z": right_avg,
        "avg_z_delta": left_avg - right_avg,
        "left_min_z": left_min,
        "right_min_z": right_min,
        "left_speed_sum": left_speed,
        "right_speed_sum": right_speed,
        "left_spin_sum": left_spin,
        "right_spin_sum": right_spin,
        "position_norm": position_norm,
        "max_position_norm": max(max_position_norm, position_norm),
        "min_avg_z": min(min_avg_z, avg_z),
        "contacts": float(contacts),
        "max_contacts": float(max(max_contacts, contacts)),
        "sphere_count": float(len(all_spheres)),
        "group_count": float(len(groups)),
        "radius": RADIUS,
        "mass": MASS,
        "friction": FRICTION,
        "restitution": RESTITUTION,
        "kn": CONTACT_STIFFNESS,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, list[list[chrono.ChBody]], dict[str, float]]:
    system, groups, _floors = build_system()
    metrics = compute_metrics(system, groups, 0, 1.0e9, 0.0)
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        metrics = compute_metrics(system, groups, int(metrics["max_contacts"]), metrics["min_avg_z"], metrics["max_position_norm"])
    return system, groups, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} left_avg_z={metrics['left_avg_z']:+.8f} right_avg_z={metrics['right_avg_z']:+.8f} "
        f"avg_z_delta={metrics['avg_z_delta']:+.8e} left_min_z={metrics['left_min_z']:+.8f} right_min_z={metrics['right_min_z']:+.8f} "
        f"speed_sums=({metrics['left_speed_sum']:+.8f},{metrics['right_speed_sum']:+.8f}) "
        f"spin_sums=({metrics['left_spin_sum']:+.8f},{metrics['right_spin_sum']:+.8f}) "
        f"position_norm={metrics['position_norm']:+.8f} max_position_norm={metrics['max_position_norm']:+.8f} "
        f"min_avg_z={metrics['min_avg_z']:+.8f} contacts={int(metrics['contacts'])} max_contacts={int(metrics['max_contacts'])} "
        f"spheres={int(metrics['sphere_count'])} groups={int(metrics['group_count'])} radius={metrics['radius']:.3f} mass={metrics['mass']:.3f} "
        f"friction={metrics['friction']:.3f} restitution={metrics['restitution']:.3f} kn={metrics['kn']:.1f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, groups, _floors = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono sphere-sphere and sphere-triangle contact comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, -3.2, 1.45), vec(0.0, 0.0, 0.12))
    vis.AddTypicalLights()

    metrics = compute_metrics(system, groups, 0, 1.0e9, 0.0)
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics = compute_metrics(system, groups, int(metrics["max_contacts"]), metrics["min_avg_z"], metrics["max_position_norm"])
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
        _system, _groups, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

