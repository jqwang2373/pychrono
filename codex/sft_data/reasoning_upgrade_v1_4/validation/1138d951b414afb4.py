#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
DAMPING = 8.0
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
FORCE = 80.0
STEP = 1.0e-3
END_TIME = 1.0


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def exact_displacement(time: float) -> float:
    omega0 = math.sqrt(STIFFNESS / MASS)
    damping_ratio = DAMPING / (2.0 * math.sqrt(STIFFNESS * MASS))
    omega = omega0 * math.sqrt(1.0 - damping_ratio**2)
    static_displacement = FORCE / STIFFNESS
    c1 = INITIAL_DISPLACEMENT - static_displacement
    c2 = (INITIAL_VELOCITY + omega0 * damping_ratio * c1) / omega
    return math.exp(-omega0 * damping_ratio * time) * (c1 * math.cos(omega * time) + c2 * math.sin(omega * time)) + static_displacement


def add_visual_box(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], pos: chrono.ChVector3d, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed spring anchor frame")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor.SetName("fixed spring anchor marker")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.085))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.065, 1000.0, True, False)
    mass.SetName("forced oscillator mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(LENGTH + INITIAL_DISPLACEMENT, 0, 0))
    mass.SetPosDt(vec(INITIAL_VELOCITY, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.10, 0.36, 0.90))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("x-axis prismatic guide")
    slider.Initialize(mass, ground, chrono.ChFramed(vec(LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.SetName("forced oscillator coil spring damper")
    spring.Initialize(mass, ground, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.055, 100, 15)
    spring_shape.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    load = chrono.ChForce()
    load.SetF_x(chrono.ChFunctionConst(FORCE))
    mass.AddForce(load)

    add_visual_box(system, "x-axis guide rail", (1.2, 0.018, 0.018), vec(0.55, -0.14, 0), color(0.45, 0.45, 0.45))
    force_arrow = add_visual_box(system, "positive x load cue", (0.20, 0.018, 0.018), vec(LENGTH + 0.22, 0.16, 0), color(0.92, 0.48, 0.08))
    force_arrow.EnableCollision(False)
    system._oscillator_items = {"mass": mass, "spring": spring, "slider": slider}
    return system, mass, spring


def simulate(duration: float, step: float):
    system, mass, spring = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, mass, spring


def print_state(system: chrono.ChSystemNSC, mass: chrono.ChBody, spring: chrono.ChLinkTSDA) -> None:
    time = system.GetChTime()
    displacement = mass.GetPos().x - LENGTH
    reference = exact_displacement(time)
    damping_ratio = DAMPING / (2.0 * math.sqrt(STIFFNESS * MASS))
    omega0 = math.sqrt(STIFFNESS / MASS)
    body_count = len(system.GetBodies())
    print(
        f"t={time:.4f} u={displacement:+.8f} exact={reference:+.8f} "
        f"error={displacement - reference:+.3e} length={spring.GetLength():.8f} "
        f"rest_length={LENGTH:.6f} spring_force={spring.GetForce():+.6f} load={FORCE:.6f} "
        f"k={STIFFNESS:.6f} c={DAMPING:.6f} mass={MASS:.6f} "
        f"damping_ratio={damping_ratio:.8f} omega0={omega0:.8f} visible_coils=1 "
        f"bodies={body_count} visible_bodies={body_count} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _mass, _spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono forced TSDA tutorial oscillator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.52, 0.62, 1.75), vec(0.50, 0.0, 0.0))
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
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

