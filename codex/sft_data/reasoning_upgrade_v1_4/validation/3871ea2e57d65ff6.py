#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 1.0
RADIUS = 0.05
MASS = 0.025
GRAVITY = 10.0
KN = 1000.0
GN = 0.2
FRICTION = 0.8
RESTITUTION = 0.02
STEP = 2.0e-4
END_TIME = 1.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def make_material() -> chrono.ChContactMaterialSMC:
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(FRICTION)
    material.SetKn(KN)
    material.SetGn(GN)
    material.SetKt(KN)
    material.SetGt(GN)
    material.SetRestitution(RESTITUTION)
    return material


def build_system() -> tuple[chrono.ChSystemSMC, chrono.ChBody, chrono.ChBody]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, -GRAVITY))
    material = make_material()

    ground = chrono.ChBodyEasyBox(LENGTH, LENGTH, 0.025, 1000, True, True, material)
    ground.SetName("SMC contact floor")
    ground.SetFixed(True)
    ground.SetPos(chrono.ChVector3d(0, 0, -0.0125))
    ground.GetVisualShape(0).SetColor(color(0.84, 0.84, 0.68))
    ground.GetVisualShape(0).SetOpacity(0.55)
    system.AddBody(ground)

    density = MASS / ((4.0 / 3.0) * math.pi * RADIUS**3)
    sphere = chrono.ChBodyEasySphere(RADIUS, density, True, True, material)
    sphere.SetName("falling SMC sphere")
    sphere.SetMass(MASS)
    sphere.SetPos(chrono.ChVector3d(-0.1 * LENGTH, -0.1 * LENGTH, 0.5 * LENGTH + RADIUS))
    sphere.GetVisualShape(0).SetColor(color(0.90, 0.12, 0.10))
    system.AddBody(sphere)

    height_gauge = chrono.ChBody()
    height_gauge.SetName("contact height gauge")
    height_gauge.SetFixed(True)
    height_gauge.EnableCollision(False)
    for z, tint in ((RADIUS, color(0.12, 0.48, 0.18)), (0.5 * LENGTH + RADIUS, color(0.25, 0.25, 0.25))):
        tick = chrono.ChVisualShapeBox(0.18, 0.012, 0.012)
        tick.SetColor(tint)
        height_gauge.AddVisualShape(tick, chrono.ChFramed(chrono.ChVector3d(-0.42, -0.42, z)))
    system.AddBody(height_gauge)
    return system, ground, sphere


def diagnostics(system: chrono.ChSystemSMC, sphere: chrono.ChBody, max_speed: float, max_penetration: float, max_contacts: int) -> dict:
    pos = sphere.GetPos()
    vel = sphere.GetPosDt()
    omega = sphere.GetAngVelParent()
    speed = vel.Length()
    penetration = max(0.0, RADIUS - pos.z)
    impact_height = pos.z - RADIUS
    impact_time = math.sqrt(max(0.0, 2.0 * impact_height / GRAVITY)) if vel.z <= 0 and impact_height > 0 else 0.0
    contacts = system.GetNumContacts()
    coordinate_sum = abs(pos.x) + abs(pos.y) + abs(pos.z) + abs(omega.x) + abs(omega.y) + abs(omega.z)
    return {
        "pos": pos,
        "vel": vel,
        "omega": omega,
        "speed": speed,
        "max_speed": max(max_speed, speed),
        "penetration": penetration,
        "max_penetration": max(max_penetration, penetration),
        "contacts": contacts,
        "max_contacts": max(max_contacts, contacts),
        "impact_time_estimate": impact_time,
        "coordinate_sum": coordinate_sum,
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, chrono.ChBody, dict]:
    system, _ground, sphere = build_system()
    max_speed = 0.0
    max_penetration = 0.0
    max_contacts = 0
    while system.GetChTime() < duration:
        state = diagnostics(system, sphere, max_speed, max_penetration, max_contacts)
        max_speed = state["max_speed"]
        max_penetration = state["max_penetration"]
        max_contacts = state["max_contacts"]
        system.DoStepDynamics(step)
    state = diagnostics(system, sphere, max_speed, max_penetration, max_contacts)
    return system, sphere, state


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def print_state(system: chrono.ChSystemSMC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"pos={vector_text(state['pos'])} "
        f"vel={vector_text(state['vel'])} "
        f"omega={vector_text(state['omega'])} "
        f"speed={state['speed']:+.8f} max_speed={state['max_speed']:+.8f} "
        f"penetration={state['penetration']:+.8e} max_penetration={state['max_penetration']:+.8e} "
        f"contacts={state['contacts']} max_contacts={state['max_contacts']} "
        f"impact_time_estimate={state['impact_time_estimate']:+.8f} "
        f"coordinate_sum={state['coordinate_sum']:+.8f} "
        f"radius={RADIUS:+.4f} mass={MASS:+.4f} kn={KN:+.1f} gn={GN:+.3f} "
        f"friction={FRICTION:+.3f} restitution={RESTITUTION:+.3f} "
        f"bodies={state['bodies']} visible_bodies={state['bodies']} "
        f"links={state['links']} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _ground, sphere = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SMC sphere-floor contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.55, -0.75, 0.65), chrono.ChVector3d(0, 0, 0.20))
    vis.AddTypicalLights()

    max_speed = 0.0
    max_penetration = 0.0
    max_contacts = 0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, sphere, max_speed, max_penetration, max_contacts)
        max_speed = state["max_speed"]
        max_penetration = state["max_penetration"]
        max_contacts = state["max_contacts"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, sphere, max_speed, max_penetration, max_contacts))
            next_log += 0.25


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    if args.no_vis:
        system, _sphere, state = simulate(args.duration, args.step)
        print_state(system, state)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

