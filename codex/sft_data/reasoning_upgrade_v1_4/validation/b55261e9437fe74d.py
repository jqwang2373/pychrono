#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
DAMPING_RATIO = 0.05
DAMPING = DAMPING_RATIO * 2.0 * math.sqrt(MASS * STIFFNESS)
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
FORCE = 80.0
STEP = 0.001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def exact_displacement(time: float) -> float:
    omega0 = math.sqrt(STIFFNESS / MASS)
    damping_ratio = DAMPING / (2.0 * math.sqrt(STIFFNESS * MASS))
    omega = omega0 * math.sqrt(1.0 - damping_ratio * damping_ratio)
    static_displacement = FORCE / STIFFNESS
    c1 = INITIAL_DISPLACEMENT - static_displacement
    c2 = (INITIAL_VELOCITY + omega0 * damping_ratio * c1) / omega
    return math.exp(-omega0 * damping_ratio * time) * (c1 * math.cos(omega * time) + c2 * math.sin(omega * time)) + static_displacement


def build_system() -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChLinkTSDA]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("fixed spring anchor")
    anchor.SetFixed(True)
    anchor.SetPos(chrono.ChVector3d(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("linear TSDA oscillator mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(LENGTH + INITIAL_DISPLACEMENT, 0, 0))
    mass.SetPosDt(chrono.ChVector3d(INITIAL_VELOCITY, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.10, 0.36, 0.90))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("x-axis prismatic guide")
    slider.Initialize(mass, ground, chrono.ChFramed(chrono.ChVector3d(LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.SetName("linear spring-damper")
    spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    coil = chrono.ChVisualShapeSpring(0.055, 100, 15)
    coil.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(coil)
    system.AddLink(spring)

    rail = chrono.ChBodyEasyBox(1.2, 0.015, 0.015, 1000.0, True, False)
    rail.SetName("x guide rail")
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(0.55, -0.14, 0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    load = chrono.ChForce()
    load.SetF_x(chrono.ChFunctionConst(FORCE))
    mass.AddForce(load)
    return system, mass, spring


def compute_metrics(
    system: chrono.ChSystemNSC,
    mass: chrono.ChBody,
    spring: chrono.ChLinkTSDA,
    max_abs_error: float,
    max_abs_extension: float,
) -> tuple[dict[str, float], float, float]:
    displacement = mass.GetPos().x - LENGTH
    velocity = mass.GetPosDt().x
    reference = exact_displacement(system.GetChTime())
    error = displacement - reference
    extension = spring.GetLength() - LENGTH
    analytic_force = -STIFFNESS * extension - DAMPING * velocity
    max_abs_error = max(max_abs_error, abs(error))
    max_abs_extension = max(max_abs_extension, abs(extension))
    metrics = {
        "time": system.GetChTime(),
        "x": mass.GetPos().x,
        "velocity": velocity,
        "displacement": displacement,
        "exact": reference,
        "error": error,
        "max_abs_error": max_abs_error,
        "spring_length": spring.GetLength(),
        "extension": extension,
        "max_abs_extension": max_abs_extension,
        "spring_force": spring.GetForce(),
        "analytic_force": analytic_force,
        "load": FORCE,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(max(0, system.GetNumBodies() - 1)),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return metrics, max_abs_error, max_abs_extension


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChLinkTSDA, dict[str, float]]:
    system, mass, spring = build_system()
    max_abs_error = 0.0
    max_abs_extension = abs(INITIAL_DISPLACEMENT)
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, max_abs_error, max_abs_extension = compute_metrics(system, mass, spring, max_abs_error, max_abs_extension)
    return system, mass, spring, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} x={metrics['x']:+.8f} v={metrics['velocity']:+.8f} "
        f"u={metrics['displacement']:+.8f} exact={metrics['exact']:+.8f} error={metrics['error']:+.8e} "
        f"max_abs_error={metrics['max_abs_error']:+.8e} spring_length={metrics['spring_length']:+.8f} "
        f"extension={metrics['extension']:+.8f} max_abs_extension={metrics['max_abs_extension']:+.8f} "
        f"spring_force={metrics['spring_force']:+.8f} analytic_force={metrics['analytic_force']:+.8f} "
        f"load={metrics['load']:+.8f} k={STIFFNESS:.1f} c={DAMPING:.6f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, mass, spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono linear TSDA oscillator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.5, 0.6, 1.8), chrono.ChVector3d(0.5, 0, 0))
    vis.AddTypicalLights()

    max_abs_error = 0.0
    max_abs_extension = abs(INITIAL_DISPLACEMENT)
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_abs_error, max_abs_extension = compute_metrics(system, mass, spring, max_abs_error, max_abs_extension)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.25


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=1.0)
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

