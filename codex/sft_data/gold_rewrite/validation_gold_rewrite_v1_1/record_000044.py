#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono


REST_LENGTH = 1.0
INITIAL_LENGTH = 1.05
STIFFNESS = 100.0
DAMPING = 1.0
MASS = 1.0
STEP = 1.0e-3


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed spring reference")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.035, 1000, True, False)
    anchor.SetName("visible fixed spring anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.060, 1000, True, False)
    mass.SetName("1 kg spring mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(INITIAL_LENGTH, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.36, 0.88))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.SetName("linear TSDA coil spring")
    spring.Initialize(mass, ground, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(REST_LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)

    coil = chrono.ChVisualShapeSpring(0.045, 90, 12)
    coil.SetColor(color(0.86, 0.18, 0.10))
    spring.AddVisualShape(coil)
    system.AddLink(spring)
    return system, mass, spring


def simulate(duration: float, step: float):
    system, mass, spring = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, mass, spring


def print_diagnostics(system, mass, spring) -> None:
    length = spring.GetLength()
    extension = length - REST_LENGTH
    velocity = mass.GetPosDt().x
    analytic_force = -(STIFFNESS * extension + DAMPING * velocity)
    print(
        f"t={system.GetChTime():.4f} "
        f"x={mass.GetPos().x:+.8f} vx={velocity:+.8f} "
        f"spring_length={length:+.8f} extension={extension:+.8f} "
        f"link_force={spring.GetForce():+.8f} analytic_force={analytic_force:+.8f} "
        f"rest_length={REST_LENGTH:.3f} k={STIFFNESS:.1f} c={DAMPING:.1f} "
        f"bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _mass, _spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono TSDA spring-mass oscillator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, 0.55, 1.75), vec(0.55, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        print_diagnostics(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
