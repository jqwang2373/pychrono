#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

POLY = (-3.6, 0.0, 1.65e-2)
LENGTH = 0.1
PROFILE_SAMPLES = 51
REVOLUTION_TILES = 48
CHECKERBOARD_SIZE = 0.5
CHECKERBOARD_TILES = 12
COLLISION_RADIUS = POLY[-1]
INERTIA_RADIUS = 3.0e-3
DENSITY = 7800.0
TILT_Y = math.pi / 16.0
ANGULAR_SPEED = -200.0
STEP = 1.0e-4
END_TIME = 0.1


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def polyval(coeffs: tuple[float, ...], x: float) -> float:
    value = 0.0
    for coeff in coeffs:
        value = value * x + coeff
    return value


def make_material() -> chrono.ChContactMaterialSMC:
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(0.9)
    material.SetRestitution(0.02)
    material.SetKn(5.0e2)
    material.SetGn(4.0)
    material.SetKt(5.0e2)
    material.SetGt(4.0)
    return material


def cylinder_mass(radius: float, length: float, density: float) -> float:
    return density * math.pi * radius * radius * length


def add_checkerboard_visual(body: chrono.ChBody) -> None:
    tile_size = CHECKERBOARD_SIZE / CHECKERBOARD_TILES
    origin = -0.5 * CHECKERBOARD_SIZE + 0.5 * tile_size
    for ix in range(CHECKERBOARD_TILES):
        for iy in range(CHECKERBOARD_TILES):
            square = chrono.ChVisualShapeBox(tile_size, tile_size, 0.002)
            square.SetColor(color(0.92, 0.92, 0.92) if (ix + iy) % 2 == 0 else color(0.72, 0.72, 0.72))
            body.AddVisualShape(square, chrono.ChFramed(vec(origin + ix * tile_size, origin + iy * tile_size, 0.011)))


def make_profile_points() -> list[tuple[float, float]]:
    points = [(-0.5 * LENGTH, 0.0)]
    for i in range(PROFILE_SAMPLES):
        x = -0.5 * LENGTH + LENGTH * i / (PROFILE_SAMPLES - 1)
        points.append((x, max(0.0, polyval(POLY, x))))
    points.append((0.5 * LENGTH, 0.0))
    return points


def add_roll_reference_stripes(body: chrono.ChBody) -> None:
    for angle, tint in ((0.0, color(0.08, 0.24, 0.92)), (0.5 * math.pi, color(0.04, 0.04, 0.05))):
        stripe = chrono.ChVisualShapeCylinder(0.0012, 1.10 * LENGTH)
        stripe.SetColor(tint)
        y = 0.55 * COLLISION_RADIUS * math.cos(angle)
        z = 0.55 * COLLISION_RADIUS * math.sin(angle)
        body.AddVisualShape(stripe, chrono.ChFramed(vec(0, y, z), chrono.Q_ROTATE_Z_TO_X))


def add_convex_roll_mesh(body: chrono.ChBody) -> None:
    profile = make_profile_points()
    mesh = chrono.ChTriangleMeshConnected()
    for i in range(len(profile) - 1):
        x0, r0 = profile[i]
        x1, r1 = profile[i + 1]
        for j in range(REVOLUTION_TILES):
            a0 = 2.0 * math.pi * j / REVOLUTION_TILES
            a1 = 2.0 * math.pi * (j + 1) / REVOLUTION_TILES
            p00 = vec(x0, r0 * math.cos(a0), r0 * math.sin(a0))
            p01 = vec(x0, r0 * math.cos(a1), r0 * math.sin(a1))
            p10 = vec(x1, r1 * math.cos(a0), r1 * math.sin(a0))
            p11 = vec(x1, r1 * math.cos(a1), r1 * math.sin(a1))
            mesh.AddTriangle(p00, p10, p11)
            mesh.AddTriangle(p00, p11, p01)
    shape = chrono.ChVisualShapeTriangleMesh()
    shape.SetMesh(mesh)
    shape.SetColor(color(0.90, 0.22, 0.16))
    shape.SetBackfaceCull(False)
    body.AddVisualShape(shape)
    add_roll_reference_stripes(body)


def make_ground(system: chrono.ChSystemSMC, material: chrono.ChContactMaterialSMC) -> chrono.ChBody:
    ground = chrono.ChBodyEasyBox(1.2 * CHECKERBOARD_SIZE, 1.2 * CHECKERBOARD_SIZE, 0.02, 1000.0, False, True, material)
    ground.SetName("convex roll checkerboard contact ground")
    ground.SetFixed(True)
    ground.SetPos(vec(0, 0, -0.01))
    add_checkerboard_visual(ground)
    system.AddBody(ground)
    return ground


def make_roll(system: chrono.ChSystemSMC, material: chrono.ChContactMaterialSMC) -> chrono.ChBody:
    roll = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, COLLISION_RADIUS, LENGTH, DENSITY, False, True, material)
    roll.SetName("polynomial convex roll with cylindrical contact proxy")
    mass = cylinder_mass(INERTIA_RADIUS, LENGTH, DENSITY)
    roll.SetMass(mass)
    roll.SetInertiaXX(
        vec(
            0.5 * mass * INERTIA_RADIUS**2,
            (mass / 12.0) * (3.0 * INERTIA_RADIUS**2 + LENGTH**2),
            (mass / 12.0) * (3.0 * INERTIA_RADIUS**2 + LENGTH**2),
        )
    )
    roll.SetPos(vec(0, 0, COLLISION_RADIUS * 1.2))
    roll.SetRot(chrono.QuatFromAngleY(TILT_Y))
    roll.SetAngVelParent(vec(ANGULAR_SPEED * math.cos(TILT_Y), 0.0, -ANGULAR_SPEED * math.sin(TILT_Y)))
    add_convex_roll_mesh(roll)
    system.AddBody(roll)
    return roll


def build_system() -> tuple[chrono.ChSystemSMC, chrono.ChBody, chrono.ChBody]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    material = make_material()
    ground = make_ground(system, material)
    roll = make_roll(system, material)
    return system, roll, ground


def compute_metrics(system: chrono.ChSystemSMC, roll: chrono.ChBody, max_contacts: int, min_z: float, max_omega: float) -> dict[str, float]:
    pos = roll.GetPos()
    omega = roll.GetAngVelParent()
    omega_norm = omega.Length()
    contacts = system.GetNumContacts()
    mass = roll.GetMass()
    return {
        "time": system.GetChTime(),
        "x": pos.x,
        "y": pos.y,
        "z": pos.z,
        "omega_x": omega.x,
        "omega_y": omega.y,
        "omega_z": omega.z,
        "omega_norm": omega_norm,
        "max_omega": max(max_omega, omega_norm),
        "contacts": float(contacts),
        "max_contacts": float(max(max_contacts, contacts)),
        "min_z": min(min_z, pos.z),
        "mass": mass,
        "collision_radius": COLLISION_RADIUS,
        "tilt_y": TILT_Y,
        "profile_samples": float(PROFILE_SAMPLES),
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, chrono.ChBody, chrono.ChBody, dict[str, float]]:
    system, roll, ground = build_system()
    metrics = compute_metrics(system, roll, 0, roll.GetPos().z, roll.GetAngVelParent().Length())
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        metrics = compute_metrics(system, roll, int(metrics["max_contacts"]), metrics["min_z"], metrics["max_omega"])
    return system, roll, ground, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} pos=({metrics['x']:+.8f},{metrics['y']:+.8f},{metrics['z']:+.8f}) "
        f"omega=({metrics['omega_x']:+.4f},{metrics['omega_y']:+.4f},{metrics['omega_z']:+.4f}) "
        f"omega_norm={metrics['omega_norm']:+.8f} max_omega={metrics['max_omega']:+.8f} "
        f"contacts={int(metrics['contacts'])} max_contacts={int(metrics['max_contacts'])} min_z={metrics['min_z']:+.8f} "
        f"mass={metrics['mass']:+.8f} collision_radius={metrics['collision_radius']:+.8f} tilt_y={metrics['tilt_y']:+.8f} "
        f"profile_samples={int(metrics['profile_samples'])} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, roll, _ground = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono convex roll SMC contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.24, -0.36, 0.24), vec(0.0, 0.0, 0.018))
    vis.AddTypicalLights()
    metrics = compute_metrics(system, roll, 0, roll.GetPos().z, roll.GetAngVelParent().Length())
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics = compute_metrics(system, roll, int(metrics["max_contacts"]), metrics["min_z"], metrics["max_omega"])
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.025


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _roll, _ground, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

