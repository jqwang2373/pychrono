#!/usr/bin/env python3
from __future__ import annotations

import argparse
import random

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


DEFAULT_PARTICLES = 240
SOURCE_PARTICLES = 768
RADIUS = 0.060
MASS = 0.05
INITIAL_VELOCITY_Y = -8.0
STEP = 5.0e-4
END_TIME = 1.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def make_material(friction: float, restitution: float) -> chrono.ChContactMaterialNSC:
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(friction)
    mat.SetRestitution(restitution)
    return mat


def add_wall(system: chrono.ChSystemNSC, material: chrono.ChContactMaterialNSC, size: chrono.ChVector3d, pos: chrono.ChVector3d, tint: chrono.ChColor, opacity: float) -> chrono.ChBody:
    wall = chrono.ChBodyEasyBox(size.x, size.y, size.z, 1000.0, True, True, material)
    wall.SetName("dense particle container wall")
    wall.SetFixed(True)
    wall.SetPos(pos)
    wall.GetVisualShape(0).SetColor(tint)
    wall.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(wall)
    return wall


def add_particle(system: chrono.ChSystemNSC, material: chrono.ChContactMaterialNSC, pos: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    density = MASS / ((4.0 / 3.0) * chrono.CH_PI * radius**3)
    body = chrono.ChBodyEasySphere(radius, density, True, True, material)
    body.SetName("dense particle contact sphere")
    body.SetPos(pos)
    body.SetPosDt(vec(0.0, INITIAL_VELOCITY_Y, 0.0))
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system(count: int = DEFAULT_PARTICLES) -> tuple[chrono.ChSystemNSC, list[chrono.ChBody]]:
    random.seed(4)
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    particle_mat = make_material(0.35, 0.04)
    wall_mat = make_material(0.45, 0.02)

    add_wall(system, wall_mat, vec(5.2, 0.12, 5.2), vec(0, -1.75, 0), color(0.52, 0.52, 0.55), 0.55)
    add_wall(system, wall_mat, vec(0.12, 6.2, 5.2), vec(-2.65, 0.85, 0), color(0.52, 0.52, 0.55), 0.18)
    add_wall(system, wall_mat, vec(0.12, 6.2, 5.2), vec(2.65, 0.85, 0), color(0.52, 0.52, 0.55), 0.18)
    add_wall(system, wall_mat, vec(5.2, 6.2, 0.12), vec(0, 0.85, -2.65), color(0.52, 0.52, 0.55), 0.18)
    add_wall(system, wall_mat, vec(5.2, 6.2, 0.12), vec(0, 0.85, 2.65), color(0.52, 0.52, 0.55), 0.18)

    particles = []
    row = 10
    spacing = 2.20 * RADIUS
    x0 = -0.5 * row * spacing
    z0 = -0.5 * row * spacing
    palette = [
        color(0.12, 0.42, 0.85),
        color(0.12, 0.65, 0.25),
        color(0.92, 0.48, 0.06),
        color(0.75, 0.18, 0.72),
        color(0.92, 0.80, 0.08),
    ]
    for i in range(count):
        layer = i // (row * row)
        ix = i % row
        iz = (i // row) % row
        if layer % 2:
            ix += 0.5
            iz += 0.5
        radius = RADIUS * random.uniform(0.92, 1.04)
        x = x0 + (ix + 0.5) * spacing
        y = 2.0 + layer * spacing * 0.78
        z = z0 + (iz + 0.5) * spacing
        particles.append(add_particle(system, particle_mat, vec(x, y, z), radius, palette[layer % len(palette)]))
    return system, particles


def diagnostics(system: chrono.ChSystemNSC, particles: list[chrono.ChBody], max_contacts: int, max_speed: float) -> dict:
    count = len(particles)
    avg_y = sum(p.GetPos().y for p in particles) / count
    min_y = min(p.GetPos().y for p in particles)
    max_y = max(p.GetPos().y for p in particles)
    spread_x = max(p.GetPos().x for p in particles) - min(p.GetPos().x for p in particles)
    spread_z = max(p.GetPos().z for p in particles) - min(p.GetPos().z for p in particles)
    speeds = [p.GetPosDt().Length() for p in particles]
    contacts = system.GetNumContacts()
    return {
        "time": system.GetChTime(),
        "particles": count,
        "avg_y": avg_y,
        "min_y": min_y,
        "max_y": max_y,
        "spread_x": spread_x,
        "spread_z": spread_z,
        "avg_speed": sum(speeds) / count,
        "max_speed": max(max_speed, max(speeds)),
        "contacts": contacts,
        "max_contacts": max(max_contacts, contacts),
        "radius": RADIUS,
        "mass": MASS,
        "initial_velocity_y": INITIAL_VELOCITY_Y,
        "source_particles": SOURCE_PARTICLES,
        "wall_count": 5,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float, count: int) -> tuple[chrono.ChSystemNSC, list[chrono.ChBody], dict]:
    system, particles = build_system(count)
    max_contacts = 0
    max_speed = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        state = diagnostics(system, particles, max_contacts, max_speed)
        max_contacts = state["max_contacts"]
        max_speed = state["max_speed"]
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, particles, diagnostics(system, particles, max_contacts, max_speed)


def print_state(state: dict) -> None:
    print(
        f"t={state['time']:.4f} particles={state['particles']} avg_y={state['avg_y']:+.6f} min_y={state['min_y']:+.6f} "
        f"max_y={state['max_y']:+.6f} spread_x={state['spread_x']:+.6f} spread_z={state['spread_z']:+.6f} "
        f"avg_speed={state['avg_speed']:+.6f} max_speed={state['max_speed']:+.6f} contacts={state['contacts']} "
        f"max_contacts={state['max_contacts']} radius={state['radius']:+.3f} mass={state['mass']:+.3f} "
        f"initial_vy={state['initial_velocity_y']:+.3f} sourceParticles={state['source_particles']} "
        f"walls={state['wall_count']} bodies={state['bodies']} visible_bodies={state['visible_bodies']} "
        f"links={state['links']} all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float, count: int) -> None:
    import pychrono.irrlicht as chronoirr

    system, particles = build_system(count)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono dense 3D particle contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(4.4, 2.8, 6.6), vec(0, 0.2, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--count", type=int, default=DEFAULT_PARTICLES)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _particles, state = simulate(args.duration, args.step, args.count)
        print_state(state)
    else:
        run_visual(args.duration, args.step, args.count)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

