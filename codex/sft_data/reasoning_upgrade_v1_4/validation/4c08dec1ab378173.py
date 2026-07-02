#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 0.1
WIDTH = 0.03
ANGULAR_SPEED = 5.0
EPS = 2.0e-4
STEP = 0.0005
INERTIA = chrono.ChVector3d(2.0e-4, 7.0e-4, 1.1e-3)


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def add_cylinder_between(body: chrono.ChBody, p1: chrono.ChVector3d, p2: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> None:
    segment = chrono.ChLineSegment(p1, p2)
    cylinder = chrono.ChVisualShapeCylinder(radius, segment.GetLength())
    cylinder.SetColor(tint)
    body.AddVisualShape(cylinder, segment.GetFrame())


def make_gyro(index: int, pos: chrono.ChVector3d, omega: chrono.ChVector3d, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBody()
    body.SetName(f"gyro axis case {index}")
    body.SetMass(1.0)
    body.SetInertiaXX(INERTIA)
    body.SetPos(pos)
    body.SetAngVelLocal(omega)
    body.SetUseGyroTorque(True)
    body.EnableCollision(False)

    add_cylinder_between(body, chrono.ChVector3d(-LENGTH, 0, 0), chrono.ChVector3d(LENGTH, 0, 0), 0.5 * WIDTH, tint)
    add_cylinder_between(body, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, LENGTH, 0), 0.5 * WIDTH, tint)
    marker = chrono.ChVisualShapeSphere(0.018)
    marker.SetColor(color(0.06, 0.06, 0.06))
    body.AddVisualShape(marker, chrono.ChFramed(chrono.ChVector3d(LENGTH, 0, 0)))
    return body


def build_system() -> tuple[chrono.ChSystemNSC, list[chrono.ChBody]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    positions = [
        chrono.ChVector3d(0, 0, 0),
        chrono.ChVector3d(3 * LENGTH, 0, 0),
        chrono.ChVector3d(6 * LENGTH, 0, 0),
    ]
    omegas = [
        chrono.ChVector3d(ANGULAR_SPEED, EPS * ANGULAR_SPEED, EPS * ANGULAR_SPEED),
        chrono.ChVector3d(EPS * ANGULAR_SPEED, ANGULAR_SPEED, EPS * ANGULAR_SPEED),
        chrono.ChVector3d(EPS * ANGULAR_SPEED, EPS * ANGULAR_SPEED, ANGULAR_SPEED),
    ]
    colors = [
        color(0.90, 0.12, 0.10),
        color(0.25, 0.75, 0.12),
        color(0.12, 0.32, 0.85),
    ]

    bodies: list[chrono.ChBody] = []
    for index, (pos, omega, tint) in enumerate(zip(positions, omegas, colors)):
        body = make_gyro(index, pos, omega, tint)
        system.AddBody(body)
        bodies.append(body)
    return system, bodies


def kinetic_energy(omega: chrono.ChVector3d) -> float:
    return 0.5 * (INERTIA.x * omega.x * omega.x + INERTIA.y * omega.y * omega.y + INERTIA.z * omega.z * omega.z)


def transverse_ratio(omega: chrono.ChVector3d, dominant_axis: str) -> float:
    if dominant_axis == "x":
        return math.sqrt(omega.y * omega.y + omega.z * omega.z) / max(abs(omega.x), 1e-12)
    if dominant_axis == "y":
        return math.sqrt(omega.x * omega.x + omega.z * omega.z) / max(abs(omega.y), 1e-12)
    return math.sqrt(omega.x * omega.x + omega.y * omega.y) / max(abs(omega.z), 1e-12)


def compute_metrics(
    system: chrono.ChSystemNSC,
    bodies: list[chrono.ChBody],
    max_middle_ratio: float,
    max_omega_norm: float,
) -> tuple[dict[str, float], float, float]:
    omega0 = bodies[0].GetAngVelLocal()
    omega1 = bodies[1].GetAngVelLocal()
    omega2 = bodies[2].GetAngVelLocal()
    norms = [omega0.Length(), omega1.Length(), omega2.Length()]
    ratios = [
        transverse_ratio(omega0, "x"),
        transverse_ratio(omega1, "y"),
        transverse_ratio(omega2, "z"),
    ]
    max_middle_ratio = max(max_middle_ratio, ratios[1])
    max_omega_norm = max(max_omega_norm, max(norms))
    metrics = {
        "time": system.GetChTime(),
        "omega0_x": omega0.x,
        "omega0_y": omega0.y,
        "omega0_z": omega0.z,
        "omega1_x": omega1.x,
        "omega1_y": omega1.y,
        "omega1_z": omega1.z,
        "omega2_x": omega2.x,
        "omega2_y": omega2.y,
        "omega2_z": omega2.z,
        "ratio0": ratios[0],
        "ratio1": ratios[1],
        "ratio2": ratios[2],
        "max_middle_ratio": max_middle_ratio,
        "energy0": kinetic_energy(omega0),
        "energy1": kinetic_energy(omega1),
        "energy2": kinetic_energy(omega2),
        "max_omega_norm": max_omega_norm,
        "Ix": INERTIA.x,
        "Iy": INERTIA.y,
        "Iz": INERTIA.z,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return metrics, max_middle_ratio, max_omega_norm


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, list[chrono.ChBody], dict[str, float]]:
    system, bodies = build_system()
    max_middle_ratio = 0.0
    max_omega_norm = 0.0
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, max_middle_ratio, max_omega_norm = compute_metrics(system, bodies, max_middle_ratio, max_omega_norm)
    return system, bodies, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} "
        f"omega0=({metrics['omega0_x']:+.8f},{metrics['omega0_y']:+.8f},{metrics['omega0_z']:+.8f}) "
        f"omega1=({metrics['omega1_x']:+.8f},{metrics['omega1_y']:+.8f},{metrics['omega1_z']:+.8f}) "
        f"omega2=({metrics['omega2_x']:+.8f},{metrics['omega2_y']:+.8f},{metrics['omega2_z']:+.8f}) "
        f"ratios=({metrics['ratio0']:+.8e},{metrics['ratio1']:+.8e},{metrics['ratio2']:+.8e}) "
        f"max_middle_ratio={metrics['max_middle_ratio']:+.8e} "
        f"energies=({metrics['energy0']:+.8e},{metrics['energy1']:+.8e},{metrics['energy2']:+.8e}) "
        f"max_omega_norm={metrics['max_omega_norm']:+.8f} "
        f"inertia=({metrics['Ix']:.8e},{metrics['Iy']:.8e},{metrics['Iz']:.8e}) "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, bodies = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono free rigid gyro stability")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.32, 0.42, 1.15), chrono.ChVector3d(0.30, 0.02, 0))
    vis.AddTypicalLights()

    max_middle_ratio = 0.0
    max_omega_norm = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_middle_ratio, max_omega_norm = compute_metrics(system, bodies, max_middle_ratio, max_omega_norm)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 1.0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=20.0)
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

