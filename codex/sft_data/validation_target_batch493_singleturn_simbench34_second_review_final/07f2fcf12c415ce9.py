#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono


LENGTH = 1.0
MASS = 50.0
GRAVITY = 9.81
STEP = 1.0e-3


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def add_segment(system, name: str, a: chrono.ChVector3d, b: chrono.ChVector3d, thickness: int = 3) -> None:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeSegment()
    shape.SetColor(color(0.05, 0.05, 0.05))
    shape.SetThickness(thickness)
    shape.SetLineGeometry(chrono.ChLineSegment(a, b))
    body.AddVisualShape(shape)
    system.AddBody(body)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed distance-constraint anchor body")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000, True, False)
    anchor.SetName("visible distance anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.075, 1000, True, False)
    mass.SetName("50 kg constrained point mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.02, 0.02, 0.02))
    mass.SetPos(vec(LENGTH, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.90, 0.18, 0.12))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    distance.SetName("one-meter distance constraint")
    distance.Initialize(mass, ground, True, vec(0, 0, 0), vec(0, 0, 0), False, LENGTH)
    system.AddLink(distance)

    add_segment(system, "visible one-meter constraint line", vec(0, 0, 0), vec(LENGTH, 0, 0))
    return system, mass, distance


def simulate(duration: float, step: float):
    system, mass, distance = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, mass, distance


def print_diagnostics(system, mass, distance) -> None:
    pos = mass.GetPos()
    current = distance.GetCurrentDistance()
    error = current - LENGTH
    print(
        f"t={system.GetChTime():.4f} "
        f"pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"distance={current:+.8f} length_error={error:+.3e} "
        f"target_length={LENGTH:.3f} mass={MASS:.1f} gravity={GRAVITY:.2f} "
        f"bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _mass, _distance = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono distance-constrained mass")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, 0.35, 2.25), vec(0.45, -0.25, 0))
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
