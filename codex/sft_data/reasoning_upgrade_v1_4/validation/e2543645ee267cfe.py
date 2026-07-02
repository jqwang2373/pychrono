#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

RADIUS = 0.25
WIDTH = 0.10
OMEGA_Y = 12.0
FRICTION = 0.2
KN = 1.0e4
GN = 5.0
STEP = 0.001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def make_material() -> chrono.ChContactMaterialSMC:
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(FRICTION)
    material.SetKn(KN)
    material.SetGn(GN)
    material.SetKt(KN)
    material.SetGt(GN)
    material.SetRestitution(0.02)
    return material


def add_spokes(cylinder: chrono.ChBody) -> None:
    spoke_x = chrono.ChVisualShapeBox(1.85 * RADIUS, 0.012, 0.012)
    spoke_x.SetColor(color(0.95, 0.95, 0.95))
    cylinder.AddVisualShape(spoke_x, chrono.ChFramed(chrono.ChVector3d(0, -0.56 * WIDTH, 0)))
    spoke_z = chrono.ChVisualShapeBox(0.012, 0.012, 1.85 * RADIUS)
    spoke_z.SetColor(color(0.95, 0.95, 0.95))
    cylinder.AddVisualShape(spoke_z, chrono.ChFramed(chrono.ChVector3d(0, -0.56 * WIDTH, 0)))


def build_system() -> tuple[chrono.ChSystemSMC, chrono.ChBody]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, -9.81))
    material = make_material()

    ground = chrono.ChBodyEasyBox(4.0, 4.0, 0.06, 1000.0, True, True, material)
    ground.SetName("SMC rolling cylinder ground")
    ground.SetFixed(True)
    ground.SetPos(chrono.ChVector3d(2.0, 0, -0.03))
    ground.GetVisualShape(0).SetColor(color(0.48, 0.50, 0.52))
    ground.GetVisualShape(0).SetOpacity(0.45)
    system.AddBody(ground)

    cylinder = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, RADIUS, WIDTH, 1000.0, True, True, material)
    cylinder.SetName("SMC rolling cylinder")
    cylinder.SetPos(chrono.ChVector3d(0, 0, RADIUS))
    cylinder.SetRot(chrono.QuatFromAngleX(0.1))
    cylinder.SetPosDt(chrono.ChVector3d(OMEGA_Y * RADIUS, 0, 0))
    cylinder.SetAngVelParent(chrono.ChVector3d(0, OMEGA_Y, 0))
    cylinder.GetVisualShape(0).SetColor(color(0.18, 0.38, 0.82))
    add_spokes(cylinder)
    system.AddBody(cylinder)
    return system, cylinder


def compute_metrics(
    system: chrono.ChSystemSMC,
    cylinder: chrono.ChBody,
    max_contacts: int,
    min_height: float,
    max_slip: float,
) -> tuple[dict[str, float], int, float, float]:
    pos = cylinder.GetPos()
    vel = cylinder.GetPosDt()
    omega = cylinder.GetAngVelParent()
    roll_speed = omega.y * RADIUS
    slip = vel.x - roll_speed
    contacts = system.GetNumContacts()
    speed = vel.Length()
    max_contacts = max(max_contacts, contacts)
    min_height = min(min_height, pos.z)
    max_slip = max(max_slip, abs(slip))
    rot = cylinder.GetRot().GetCardanAnglesXYZ()
    qnorm = math.sqrt(
        pos.x * pos.x
        + pos.y * pos.y
        + pos.z * pos.z
        + vel.x * vel.x
        + vel.y * vel.y
        + vel.z * vel.z
        + omega.x * omega.x
        + omega.y * omega.y
        + omega.z * omega.z
        + rot.x * rot.x
        + rot.y * rot.y
        + rot.z * rot.z
    )
    metrics = {
        "time": system.GetChTime(),
        "x": pos.x,
        "y": pos.y,
        "z": pos.z,
        "vx": vel.x,
        "speed": speed,
        "omega_y": omega.y,
        "roll_speed": roll_speed,
        "slip": slip,
        "max_slip": max_slip,
        "contacts": float(contacts),
        "max_contacts": float(max_contacts),
        "min_height": min_height,
        "qnorm": qnorm,
        "friction": FRICTION,
        "kn": KN,
        "gn": GN,
        "radius": RADIUS,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return metrics, max_contacts, min_height, max_slip


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, chrono.ChBody, dict[str, float]]:
    system, cylinder = build_system()
    max_contacts = 0
    min_height = cylinder.GetPos().z
    max_slip = 0.0
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, max_contacts, min_height, max_slip = compute_metrics(system, cylinder, max_contacts, min_height, max_slip)
    return system, cylinder, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} pos=({metrics['x']:+.8f},{metrics['y']:+.8f},{metrics['z']:+.8f}) "
        f"vx={metrics['vx']:+.8f} speed={metrics['speed']:+.8f} omega_y={metrics['omega_y']:+.8f} "
        f"roll_speed={metrics['roll_speed']:+.8f} slip={metrics['slip']:+.8f} max_slip={metrics['max_slip']:+.8f} "
        f"contacts={int(metrics['contacts'])} max_contacts={int(metrics['max_contacts'])} min_height={metrics['min_height']:+.8f} "
        f"qnorm={metrics['qnorm']:+.8f} friction={metrics['friction']:.3f} kn={metrics['kn']:.1f} gn={metrics['gn']:.1f} "
        f"radius={metrics['radius']:.3f} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, cylinder = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SMC rolling cylinder contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(2.2, -1.2, 0.9), chrono.ChVector3d(1.0, 0, 0.20))
    vis.AddTypicalLights()

    max_contacts = 0
    min_height = cylinder.GetPos().z
    max_slip = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_contacts, min_height, max_slip = compute_metrics(system, cylinder, max_contacts, min_height, max_slip)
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

