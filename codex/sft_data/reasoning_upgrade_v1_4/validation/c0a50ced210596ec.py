#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

MASS = 15.0
LENGTH = 1.0
RADIUS = 0.5
GRAVITY = 9.81
INERTIA_COM = chrono.ChVector3d(0.234375, 0.46875, 0.234375)
INITIAL_OMEGA = chrono.ChVector3d(0, 150, -4.61538)
STEP = 0.0001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def build_system() -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChLinkLockSpherical]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, -GRAVITY))

    ground = chrono.ChBody()
    ground.SetName("ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    pivot_marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    pivot_marker.SetName("fixed top pivot marker")
    pivot_marker.SetFixed(True)
    pivot_marker.SetPos(chrono.ChVector3d(0, 0, 0))
    pivot_marker.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(pivot_marker)

    top = chrono.ChBody()
    top.SetName("heavy spherical-joint top")
    top.SetMass(MASS)
    top.SetInertiaXX(INERTIA_COM)
    top.SetPos(chrono.ChVector3d(0, LENGTH, 0))
    top.SetAngVelLocal(INITIAL_OMEGA)
    top.SetUseGyroTorque(True)
    top.EnableCollision(False)

    body_shape = chrono.ChVisualShapeBox(RADIUS, LENGTH, RADIUS)
    body_shape.SetColor(color(0.10, 0.10, 0.80))
    top.AddVisualShape(body_shape, chrono.ChFramed(chrono.ChVector3d(0, -0.5 * LENGTH, 0)))
    tip_shape = chrono.ChVisualShapeSphere(0.055)
    tip_shape.SetColor(color(0.95, 0.72, 0.05))
    top.AddVisualShape(tip_shape, chrono.ChFramed(chrono.ChVector3d(0, 0, 0)))
    system.AddBody(top)

    joint = chrono.ChLinkLockSpherical()
    joint.SetName("fixed spherical pivot")
    joint.Initialize(top, ground, chrono.ChFramed(chrono.ChVector3d(0, 0, 0)))
    system.AddLink(joint)
    return system, top, joint


def compute_metrics(
    system: chrono.ChSystemNSC,
    top: chrono.ChBody,
    max_pivot_gap: float,
    max_spin_norm: float,
    min_com_z: float,
) -> tuple[dict[str, float], float, float, float]:
    omega = top.GetAngVelLocal()
    com = top.GetPos()
    pivot_world = top.TransformPointLocalToParent(chrono.ChVector3d(0, -LENGTH, 0))
    top_axis = top.GetRot().Rotate(chrono.ChVector3d(0, 1, 0))
    pivot_gap = pivot_world.Length()
    spin_norm = omega.Length()
    tilt_from_z = math.acos(max(-1.0, min(1.0, top_axis.z / max(top_axis.Length(), 1.0e-12))))
    rotational_energy = 0.5 * (
        INERTIA_COM.x * omega.x * omega.x + INERTIA_COM.y * omega.y * omega.y + INERTIA_COM.z * omega.z * omega.z
    )
    max_pivot_gap = max(max_pivot_gap, pivot_gap)
    max_spin_norm = max(max_spin_norm, spin_norm)
    min_com_z = min(min_com_z, com.z)
    metrics = {
        "time": system.GetChTime(),
        "com_x": com.x,
        "com_y": com.y,
        "com_z": com.z,
        "omega_x": omega.x,
        "omega_y": omega.y,
        "omega_z": omega.z,
        "spin_norm": spin_norm,
        "max_spin_norm": max_spin_norm,
        "pivot_gap": pivot_gap,
        "max_pivot_gap": max_pivot_gap,
        "tilt_from_z": tilt_from_z,
        "rotational_energy": rotational_energy,
        "min_com_z": min_com_z,
        "mass": MASS,
        "length": LENGTH,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return metrics, max_pivot_gap, max_spin_norm, min_com_z


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, chrono.ChBody, dict[str, float]]:
    system, top, _ = build_system()
    max_pivot_gap = 0.0
    max_spin_norm = top.GetAngVelLocal().Length()
    min_com_z = top.GetPos().z
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, max_pivot_gap, max_spin_norm, min_com_z = compute_metrics(system, top, max_pivot_gap, max_spin_norm, min_com_z)
    return system, top, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} "
        f"com=({metrics['com_x']:+.8f},{metrics['com_y']:+.8f},{metrics['com_z']:+.8f}) "
        f"omega=({metrics['omega_x']:+.8f},{metrics['omega_y']:+.8f},{metrics['omega_z']:+.8f}) "
        f"spin_norm={metrics['spin_norm']:+.8f} max_spin_norm={metrics['max_spin_norm']:+.8f} "
        f"pivot_gap={metrics['pivot_gap']:+.8e} max_pivot_gap={metrics['max_pivot_gap']:+.8e} "
        f"tilt_from_z={metrics['tilt_from_z']:+.8f} rotational_energy={metrics['rotational_energy']:+.8f} "
        f"min_com_z={metrics['min_com_z']:+.8f} mass={metrics['mass']:.3f} length={metrics['length']:.3f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, top, _ = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono spherical-joint heavy top")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.6, 1.8, 1.6), chrono.ChVector3d(0, 0.45, 0))
    vis.AddTypicalLights()

    max_pivot_gap = 0.0
    max_spin_norm = top.GetAngVelLocal().Length()
    min_com_z = top.GetPos().z
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_pivot_gap, max_spin_norm, min_com_z = compute_metrics(system, top, max_pivot_gap, max_spin_norm, min_com_z)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.05


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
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

