#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"


MASS = 30.0
RADIUS = 1.8
ARM_LENGTH = 3.0
WIDTH = 0.10
INERTIA_RADIUS = 1.2
STEP = 0.001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def make_material() -> chrono.ChContactMaterialNSC:
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(1.0)
    material.SetRollingFriction(0.0)
    material.SetSpinningFriction(0.0)
    material.SetRestitution(0.0)
    return material


def angular_rates() -> tuple[float, float]:
    normal_force = 400.0
    j_radial = MASS * INERTIA_RADIUS * INERTIA_RADIUS
    omega_y = math.sqrt(RADIUS * (normal_force - MASS * 9.81) / j_radial)
    omega_z = omega_y
    omega_x = -ARM_LENGTH / RADIUS * omega_z
    return omega_x, omega_z


def add_wheel_spokes(wheel: chrono.ChBody) -> None:
    spoke_a = chrono.ChVisualShapeBox(WIDTH * 1.25, 1.85 * RADIUS, 0.025)
    spoke_a.SetColor(color(0.95, 0.95, 0.95))
    wheel.AddVisualShape(spoke_a)
    spoke_b = chrono.ChVisualShapeBox(WIDTH * 1.25, 0.025, 1.85 * RADIUS)
    spoke_b.SetColor(color(0.95, 0.95, 0.95))
    wheel.AddVisualShape(spoke_b)


def build_system() -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChBody, tuple[chrono.ChLinkLockSpherical, chrono.ChLinkLockRevolute]]:
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, -9.81))
    material = make_material()
    omega_x, omega_z = angular_rates()
    forward_speed = omega_z * ARM_LENGTH

    ground = chrono.ChBodyEasyBox(3.2 * ARM_LENGTH, 3.2 * ARM_LENGTH, 0.10, 1000.0, True, True, material)
    ground.SetName("rolling disc ground")
    ground.SetFixed(True)
    ground.SetPos(chrono.ChVector3d(0.5 * ARM_LENGTH, 0, -0.05))
    ground.GetVisualShape(0).SetColor(color(0.55, 0.56, 0.50))
    ground.GetVisualShape(0).SetOpacity(0.45)
    system.AddBody(ground)

    support = chrono.ChBody()
    support.SetName("fixed spherical support")
    support.SetFixed(True)
    support.EnableCollision(False)
    pivot = chrono.ChVisualShapeSphere(0.09)
    pivot.SetColor(color(0.05, 0.05, 0.05))
    support.AddVisualShape(pivot, chrono.ChFramed(chrono.ChVector3d(0, 0, RADIUS)))
    system.AddBody(support)

    arm = chrono.ChBodyEasyBox(ARM_LENGTH, 0.10, 0.10, 1000.0, True, False)
    arm.SetName("rolling disc support arm")
    arm.SetMass(1.0)
    arm.SetPos(chrono.ChVector3d(0.5 * ARM_LENGTH, 0, RADIUS))
    arm.SetPosDt(chrono.ChVector3d(0, 0.5 * forward_speed, 0))
    arm.SetAngVelParent(chrono.ChVector3d(0, 0, omega_z))
    arm.GetVisualShape(0).SetColor(color(0.86, 0.18, 0.12))
    system.AddBody(arm)

    wheel = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, RADIUS, WIDTH, 1200.0, True, True, material)
    wheel.SetName("large articulated rolling disc")
    wheel.SetMass(MASS)
    wheel.SetInertiaXX(chrono.ChVector3d(MASS * INERTIA_RADIUS**2, MASS * RADIUS**2, MASS * RADIUS**2))
    wheel.SetPos(chrono.ChVector3d(ARM_LENGTH, 0, RADIUS))
    wheel.SetPosDt(chrono.ChVector3d(0, forward_speed, 0))
    wheel.SetAngVelParent(chrono.ChVector3d(omega_x, 0, omega_z))
    wheel.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.88))
    add_wheel_spokes(wheel)
    system.AddBody(wheel)

    pivot_joint = chrono.ChLinkLockSpherical()
    pivot_joint.SetName("arm spherical support")
    pivot_joint.Initialize(arm, support, chrono.ChFramed(chrono.ChVector3d(0, 0, RADIUS)))
    system.AddLink(pivot_joint)

    axle_joint = chrono.ChLinkLockRevolute()
    axle_joint.SetName("wheel axle revolute")
    axle_joint.Initialize(wheel, arm, chrono.ChFramed(chrono.ChVector3d(ARM_LENGTH, 0, RADIUS), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(axle_joint)
    return system, arm, wheel, (pivot_joint, axle_joint)


def world_point(body: chrono.ChBody, local: chrono.ChVector3d) -> chrono.ChVector3d:
    return body.GetPos() + body.GetRot().Rotate(local)


def compute_metrics(
    system: chrono.ChSystemNSC,
    arm: chrono.ChBody,
    wheel: chrono.ChBody,
    max_contacts: int,
    max_axle_gap: float,
) -> tuple[dict[str, float], int, float]:
    pos = wheel.GetPos()
    vel = wheel.GetPosDt()
    omega = wheel.GetAngVelParent()
    contacts = system.GetNumContacts()
    force_indicator = 1.0e-3 * MASS * vel.Length() * omega.Length()
    rolling_indicator = vel.y - omega.z * ARM_LENGTH
    pivot_gap = (world_point(arm, chrono.ChVector3d(-0.5 * ARM_LENGTH, 0, 0)) - chrono.ChVector3d(0, 0, RADIUS)).Length()
    axle_gap = (wheel.GetPos() - world_point(arm, chrono.ChVector3d(0.5 * ARM_LENGTH, 0, 0))).Length()
    max_contacts = max(max_contacts, contacts)
    max_axle_gap = max(max_axle_gap, axle_gap)
    metrics = {
        "time": system.GetChTime(),
        "wheel_x": pos.x,
        "wheel_y": pos.y,
        "wheel_z": pos.z,
        "vy": vel.y,
        "speed": vel.Length(),
        "omega_x": omega.x,
        "omega_z": omega.z,
        "rolling_indicator": rolling_indicator,
        "force_indicator": force_indicator,
        "contacts": float(contacts),
        "max_contacts": float(max_contacts),
        "pivot_gap": pivot_gap,
        "axle_gap": axle_gap,
        "max_axle_gap": max_axle_gap,
        "radius": RADIUS,
        "mass": MASS,
        "bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
    }
    return metrics, max_contacts, max_axle_gap


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChBody, dict[str, float]]:
    system, arm, wheel, _ = build_system()
    max_contacts = 0
    max_axle_gap = 0.0
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, max_contacts, max_axle_gap = compute_metrics(system, arm, wheel, max_contacts, max_axle_gap)
    return system, arm, wheel, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} wheel=({metrics['wheel_x']:+.8f},{metrics['wheel_y']:+.8f},{metrics['wheel_z']:+.8f}) "
        f"vy={metrics['vy']:+.8f} speed={metrics['speed']:+.8f} omega=({metrics['omega_x']:+.8f},{metrics['omega_z']:+.8f}) "
        f"rolling_indicator={metrics['rolling_indicator']:+.8f} force_indicator={metrics['force_indicator']:+.8f} "
        f"contacts={int(metrics['contacts'])} max_contacts={int(metrics['max_contacts'])} "
        f"pivot_gap={metrics['pivot_gap']:+.8e} axle_gap={metrics['axle_gap']:+.8e} max_axle_gap={metrics['max_axle_gap']:+.8e} "
        f"radius={metrics['radius']:.3f} mass={metrics['mass']:.3f} bodies={int(metrics['bodies'])} links={int(metrics['links'])}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, arm, wheel, _ = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono articulated rolling disc tangential indicator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(6.0, -7.0, 4.0), chrono.ChVector3d(1.8, 0.0, 1.2))
    vis.AddTypicalLights()
    max_contacts = 0
    max_axle_gap = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_contacts, max_axle_gap = compute_metrics(system, arm, wheel, max_contacts, max_axle_gap)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.05


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.1)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _, _, _, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
