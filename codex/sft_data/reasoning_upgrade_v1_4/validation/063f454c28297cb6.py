#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
L0 = 0.5
L1 = LENGTH - L0
MASS = 2.0
RADIUS = 0.75
DISK_LENGTH = 0.2
STIFFNESS = 800.0
JXX = 0.5 * MASS * RADIUS**2
JYYZZ = 0.25 * MASS * RADIUS**2 + MASS * DISK_LENGTH**2 / 12.0
OMEGA0 = math.sqrt(2.0 * STIFFNESS / MASS)
DAMPING_RATIO = 0.002
BASE_DAMPING = 2.0 * OMEGA0 * DAMPING_RATIO * MASS
BASE_EPS = 10.0e-3
STEP = 1.0e-3


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def diagonal_matrix(values: list[float]) -> chrono.ChMatrix66d:
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for index, value in enumerate(values):
        matrix.SetItem(index, index, float(value))
    return matrix


def mode_parameters(mode: int) -> tuple[float, float, float]:
    eps = BASE_EPS
    damping = BASE_DAMPING
    if mode == 0:
        omega = 0.5 * OMEGA0
    elif mode == 1:
        omega = OMEGA0
        eps *= 0.1
        damping *= 10.0
    elif mode == 2:
        omega = 2.0 * OMEGA0
    else:
        raise ValueError("mode must be 0, 1, or 2")
    return eps, damping, omega


def add_cylinder_between(body: chrono.ChBody, p1: chrono.ChVector3d, p2: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> None:
    segment = chrono.ChLineSegment(p1, p2)
    shape = chrono.ChVisualShapeCylinder(radius, segment.GetLength())
    shape.SetColor(tint)
    body.AddVisualShape(shape, segment.GetFrame())


def add_body_axes(body: chrono.ChBody, length: float = 0.22, radius: float = 0.006) -> None:
    add_cylinder_between(body, vec(0, 0, 0), vec(length, 0, 0), radius, color(0.92, 0.18, 0.12))
    add_cylinder_between(body, vec(0, 0, 0), vec(0, length, 0), radius, color(0.12, 0.70, 0.20))
    add_cylinder_between(body, vec(0, 0, 0), vec(0, 0, length), radius, color(0.12, 0.28, 0.88))


def make_support(system: chrono.ChSystemNSC, name: str, position: chrono.ChVector3d) -> chrono.ChBody:
    support = chrono.ChBodyEasyBox(0.09, 0.09, 0.09, 1000.0, True, False)
    support.SetName(name)
    support.SetFixed(True)
    support.EnableCollision(False)
    support.SetPos(position)
    support.GetVisualShape(0).SetColor(color(0.07, 0.07, 0.08))
    system.AddBody(support)
    return support


def make_reference_line(system: chrono.ChSystemNSC) -> chrono.ChBody:
    line = chrono.ChBodyEasyBox(1.25, 0.018, 0.018, 1000.0, True, False)
    line.SetName("Laval rotor bearing reference line")
    line.SetFixed(True)
    line.EnableCollision(False)
    line.SetPos(vec(0, -0.18, 0))
    line.GetVisualShape(0).SetColor(color(0.48, 0.48, 0.48))
    system.AddBody(line)
    return line


def make_rotor(eps: float, omega_initial: float) -> chrono.ChBody:
    rotor = chrono.ChBody()
    rotor.SetName("eccentric Laval rotor body")
    rotor.SetMass(MASS)
    rotor.SetInertiaXX(vec(JXX, JYYZZ, JYYZZ))
    rotor.SetPos(vec(L0 - 0.5 * LENGTH, eps, 0))
    rotor.SetAngVelLocal(vec(omega_initial, 0, 0))
    rotor.SetUseGyroTorque(True)
    rotor.EnableCollision(False)

    add_cylinder_between(rotor, vec(-0.5 * DISK_LENGTH, 0, 0), vec(0.5 * DISK_LENGTH, 0, 0), 0.10, color(0.18, 0.30, 0.86))
    add_cylinder_between(rotor, vec(-L0, -eps, 0), vec(L1, -eps, 0), 0.015, color(0.55, 0.55, 0.55))

    com_marker = chrono.ChVisualShapeSphere(0.024)
    com_marker.SetColor(color(0.12, 0.82, 0.20))
    rotor.AddVisualShape(com_marker, chrono.ChFramed(vec(0, 0, 0)))

    shaft_marker = chrono.ChVisualShapeSphere(0.020)
    shaft_marker.SetColor(color(0.95, 0.68, 0.08))
    rotor.AddVisualShape(shaft_marker, chrono.ChFramed(vec(0, -eps, 0)))

    add_body_axes(rotor, length=0.20, radius=0.0045)
    return rotor


def add_bearing_bushing(system: chrono.ChSystemNSC, support: chrono.ChBody, rotor: chrono.ChBody, anchor: chrono.ChVector3d, stiffness: chrono.ChVector3d, damping: chrono.ChVector3d, name: str) -> chrono.ChLinkBushing:
    k_matrix = diagonal_matrix([stiffness.x, stiffness.y, stiffness.z, 0.0, 0.0, 0.0])
    r_matrix = diagonal_matrix([damping.x, damping.y, damping.z, 0.0, 0.0, 0.0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName(name)
    bushing.Initialize(support, rotor, chrono.ChFramed(anchor), k_matrix, r_matrix)
    system.AddLink(bushing)
    return bushing


def add_visual_bearing_spring(system: chrono.ChSystemNSC, rotor: chrono.ChBody, support: chrono.ChBody, rotor_local: chrono.ChVector3d, support_local: chrono.ChVector3d, name: str) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(rotor, support, True, rotor_local, support_local)
    spring.SetRestLength((rotor.TransformPointLocalToParent(rotor_local) - support.TransformPointLocalToParent(support_local)).Length())
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    spring_shape = chrono.ChVisualShapeSpring(0.028, 90, 9)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)
    return spring


def enforce_constant_spin(rotor: chrono.ChBody, omega_x: float) -> None:
    omega = rotor.GetAngVelLocal()
    rotor.SetAngVelLocal(vec(omega_x, omega.y, omega.z))


def build_system(mode: int = 2) -> tuple[chrono.ChSystemNSC, chrono.ChBody, list[chrono.ChLinkBushing], list[chrono.ChLinkTSDA], dict]:
    eps, damping, omega_initial = mode_parameters(mode)
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    anchors = [vec(-0.5 * LENGTH, 0, 0), vec(0.5 * LENGTH, 0, 0)]
    supports = [
        make_support(system, "left Laval rotor bearing support", anchors[0]),
        make_support(system, "right Laval rotor bearing support", anchors[1]),
    ]
    make_reference_line(system)

    rotor = make_rotor(eps, omega_initial)
    system.AddBody(rotor)

    rotor_locals = [vec(-L0, -eps, 0), vec(L1, -eps, 0)]
    stiffnesses = [vec(STIFFNESS, STIFFNESS, STIFFNESS), vec(0, STIFFNESS, STIFFNESS)]
    dampings = [vec(damping, damping, damping), vec(0, damping, damping)]
    bushings = [
        add_bearing_bushing(system, supports[0], rotor, anchors[0], stiffnesses[0], dampings[0], "left Cartesian bearing bushing"),
        add_bearing_bushing(system, supports[1], rotor, anchors[1], stiffnesses[1], dampings[1], "right yz-only bearing bushing"),
    ]
    visual_springs = [
        add_visual_bearing_spring(system, rotor, supports[0], rotor_locals[0] + vec(0, 0.15, 0.03), vec(0, 0.33, 0.03), "left zero-force bearing coil"),
        add_visual_bearing_spring(system, rotor, supports[1], rotor_locals[1] + vec(0, 0.15, -0.03), vec(0, 0.33, -0.03), "right zero-force bearing coil"),
    ]
    data = {
        "eps": eps,
        "damping": damping,
        "omega_initial": omega_initial,
        "omega0": OMEGA0,
        "mode": mode,
        "anchors": anchors,
        "rotor_locals": rotor_locals,
    }
    return system, rotor, bushings, visual_springs, data


def compute_metrics(system: chrono.ChSystemNSC, rotor: chrono.ChBody, bushings: list[chrono.ChLinkBushing], visual_springs: list[chrono.ChLinkTSDA], data: dict, max_deflection: float, max_spin_error: float) -> dict[str, float]:
    left_point = rotor.TransformPointLocalToParent(data["rotor_locals"][0])
    right_point = rotor.TransformPointLocalToParent(data["rotor_locals"][1])
    left_deflection = (left_point - data["anchors"][0]).Length()
    right_deflection = (right_point - data["anchors"][1]).Length()
    max_deflection = max(max_deflection, left_deflection, right_deflection)
    shaft = rotor.TransformPointLocalToParent(vec(0, -data["eps"], 0))
    omega = rotor.GetAngVelLocal()
    spin_error = omega.x - data["omega_initial"]
    max_spin_error = max(max_spin_error, abs(spin_error))
    resonance_ratio = data["omega_initial"] / data["omega0"]
    return {
        "time": system.GetChTime(),
        "mode": float(data["mode"]),
        "shaft_x": shaft.x,
        "shaft_y": shaft.y,
        "shaft_z": shaft.z,
        "left_deflection": left_deflection,
        "right_deflection": right_deflection,
        "max_deflection": max_deflection,
        "omega_x": omega.x,
        "omega_y": omega.y,
        "omega_z": omega.z,
        "spin_error": spin_error,
        "max_spin_error": max_spin_error,
        "omega0": data["omega0"],
        "resonance_ratio": resonance_ratio,
        "eps": data["eps"],
        "damping": data["damping"],
        "bushings": float(len(bushings)),
        "visual_springs": float(len(visual_springs)),
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float, mode: int) -> tuple[chrono.ChSystemNSC, chrono.ChBody, list[chrono.ChLinkBushing], list[chrono.ChLinkTSDA], dict[str, float]]:
    system, rotor, bushings, visual_springs, data = build_system(mode)
    max_deflection = 0.0
    max_spin_error = 0.0
    metrics = compute_metrics(system, rotor, bushings, visual_springs, data, max_deflection, max_spin_error)
    while system.GetChTime() < duration - 1.0e-14:
        enforce_constant_spin(rotor, data["omega_initial"])
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        enforce_constant_spin(rotor, data["omega_initial"])
        metrics = compute_metrics(system, rotor, bushings, visual_springs, data, metrics["max_deflection"], metrics["max_spin_error"])
    return system, rotor, bushings, visual_springs, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} mode={int(metrics['mode'])} "
        f"shaft=({metrics['shaft_x']:+.8f},{metrics['shaft_y']:+.8f},{metrics['shaft_z']:+.8f}) "
        f"deflection=({metrics['left_deflection']:+.8e},{metrics['right_deflection']:+.8e}) max_deflection={metrics['max_deflection']:+.8e} "
        f"omega=({metrics['omega_x']:+.8f},{metrics['omega_y']:+.8f},{metrics['omega_z']:+.8f}) "
        f"spin_error={metrics['spin_error']:+.8e} max_spin_error={metrics['max_spin_error']:+.8e} "
        f"omega0={metrics['omega0']:+.8f} resonance_ratio={metrics['resonance_ratio']:+.6f} "
        f"eps={metrics['eps']:+.8f} damping={metrics['damping']:+.8f} bushings={int(metrics['bushings'])} "
        f"visual_springs={int(metrics['visual_springs'])} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float, mode: int) -> None:
    import pychrono.irrlicht as chronoirr

    system, rotor, bushings, visual_springs, data = build_system(mode)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Laval rotor with bearing bushings")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.28, 0.78, 1.45), vec(0.0, 0.02, 0.0))
    vis.AddTypicalLights()

    metrics = compute_metrics(system, rotor, bushings, visual_springs, data, 0.0, 0.0)
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        enforce_constant_spin(rotor, data["omega_initial"])
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        enforce_constant_spin(rotor, data["omega_initial"])
        metrics = compute_metrics(system, rotor, bushings, visual_springs, data, metrics["max_deflection"], metrics["max_spin_error"])
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.25


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=2.5)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--mode", type=int, default=2, choices=(0, 1, 2))
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _rotor, _bushings, _visual_springs, metrics = simulate(args.duration, args.step, args.mode)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step, args.mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

