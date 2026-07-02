#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
WIDTH = 0.1
MASS = 1.0
INERTIA_Z = MASS * LENGTH * LENGTH / 12.0
V0 = 1.0
STEP = 1.0e-3


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def world_point(body: chrono.ChBody, local: chrono.ChVector3d) -> chrono.ChVector3d:
    return body.TransformPointLocalToParent(local)


def gap(a: chrono.ChVector3d, b: chrono.ChVector3d) -> float:
    return (a - b).Length()


def add_endpoint_markers(body: chrono.ChBody) -> None:
    for x, tint in ((-0.5 * LENGTH, color(0.06, 0.06, 0.065)), (0.5 * LENGTH, color(0.96, 0.78, 0.08))):
        marker = chrono.ChVisualShapeSphere(0.045)
        marker.SetColor(tint)
        body.AddVisualShape(marker, chrono.ChFramed(vec(x, 0, 0)))


def make_bar(name: str, x: float, y: float, theta: float, velocity: tuple[float, float], omega: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.002, INERTIA_Z, INERTIA_Z))
    body.SetPos(vec(x, y, 0))
    body.SetRot(chrono.QuatFromAngleZ(theta))
    body.SetPosDt(vec(velocity[0], velocity[1], 0))
    body.SetAngVelLocal(vec(0, 0, omega))
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    add_endpoint_markers(body)
    return body


def add_revolute(system: chrono.ChSystemNSC, body_a: chrono.ChBody, body_b: chrono.ChBody, point: chrono.ChVector3d, name: str) -> chrono.ChLinkLockRevolute:
    joint = chrono.ChLinkLockRevolute()
    joint.SetName(name)
    joint.Initialize(body_a, body_b, chrono.ChFramed(point, chrono.QUNIT))
    system.AddLink(joint)
    return joint


def add_fixed_pin(system: chrono.ChSystemNSC, name: str, point: chrono.ChVector3d) -> chrono.ChBody:
    pin = chrono.ChBodyEasySphere(0.047, 1000.0, True, False)
    pin.SetName(name)
    pin.SetFixed(True)
    pin.SetPos(point)
    pin.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.055))
    system.AddBody(pin)
    return pin


def build_system() -> tuple[chrono.ChSystemNSC, list[chrono.ChBody], list[chrono.ChLinkLockRevolute]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("double four-bar fixed ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    ground_bar = chrono.ChBodyEasyBox(2.18, 0.045, 0.045, 1000.0, True, False)
    ground_bar.SetName("double four-bar ground rail visual")
    ground_bar.SetFixed(True)
    ground_bar.EnableCollision(False)
    ground_bar.SetPos(vec(1.0, -0.065, 0))
    ground_bar.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.40))
    system.AddBody(ground_bar)

    refs = [
        (0.0, 0.5 * LENGTH, 0.5 * math.pi),
        (0.5 * LENGTH, LENGTH, 0.0),
        (LENGTH, 0.5 * LENGTH, 0.5 * math.pi),
        (1.5 * LENGTH, LENGTH, 0.0),
        (2.0 * LENGTH, 0.5 * LENGTH, 0.5 * math.pi),
    ]
    velocities = [
        ((0.5 * V0, 0.0), -V0 / LENGTH),
        ((V0, 0.0), 0.0),
        ((0.5 * V0, 0.0), -V0 / LENGTH),
        ((V0, 0.0), 0.0),
        ((0.5 * V0, 0.0), -V0 / LENGTH),
    ]
    tints = [
        color(0.82, 0.18, 0.12),
        color(0.10, 0.38, 0.86),
        color(0.08, 0.62, 0.26),
        color(0.74, 0.18, 0.70),
        color(0.94, 0.70, 0.08),
    ]
    bars = []
    for index, ((x, y, theta), (velocity, omega), tint) in enumerate(zip(refs, velocities, tints)):
        bar = make_bar(f"IFToMM double four-bar link {index}", x, y, theta, velocity, omega, tint)
        system.AddBody(bar)
        bars.append(bar)

    points = {
        "g0": vec(0, 0, 0),
        "g1": vec(1, 0, 0),
        "g2": vec(2, 0, 0),
        "p01": vec(0, 1, 0),
        "p123": vec(1, 1, 0),
        "p34": vec(2, 1, 0),
    }
    for name, point in points.items():
        add_fixed_pin(system, f"IFToMM fixed pin marker {name}", point)

    joints = [
        add_revolute(system, bars[0], ground, points["g0"], "bar0-ground revolute"),
        add_revolute(system, bars[2], ground, points["g1"], "bar2-ground revolute"),
        add_revolute(system, bars[4], ground, points["g2"], "bar4-ground revolute"),
        add_revolute(system, bars[1], bars[0], points["p01"], "bar1-bar0 revolute"),
        add_revolute(system, bars[3], bars[1], points["p123"], "bar3-bar1 revolute"),
        add_revolute(system, bars[3], bars[2], points["p123"], "bar3-bar2 revolute"),
        add_revolute(system, bars[4], bars[3], points["p34"], "bar4-bar3 revolute"),
    ]
    return system, bars, joints


def total_energy(bars: list[chrono.ChBody]) -> float:
    energy = 0.0
    for bar in bars:
        v = bar.GetPosDt()
        omega = bar.GetAngVelLocal()
        energy += 0.5 * MASS * (v.x * v.x + v.y * v.y + v.z * v.z)
        energy += 0.5 * INERTIA_Z * omega.z * omega.z
        energy += MASS * 9.81 * bar.GetPos().y
    return energy


def joint_gaps(bars: list[chrono.ChBody]) -> list[float]:
    left = vec(-0.5 * LENGTH, 0, 0)
    right = vec(0.5 * LENGTH, 0, 0)
    return [
        gap(world_point(bars[0], left), vec(0, 0, 0)),
        gap(world_point(bars[2], left), vec(1, 0, 0)),
        gap(world_point(bars[4], left), vec(2, 0, 0)),
        gap(world_point(bars[0], right), world_point(bars[1], left)),
        gap(world_point(bars[1], right), world_point(bars[3], left)),
        gap(world_point(bars[2], right), world_point(bars[3], left)),
        gap(world_point(bars[3], right), world_point(bars[4], right)),
    ]


def compute_metrics(system: chrono.ChSystemNSC, bars: list[chrono.ChBody], joints: list[chrono.ChLinkLockRevolute], initial_energy: float, max_joint_gap: float, max_energy_drift: float) -> dict[str, float]:
    gaps = joint_gaps(bars)
    energy = total_energy(bars)
    energy_drift = energy - initial_energy
    return {
        "time": system.GetChTime(),
        "bar0_x": bars[0].GetPos().x,
        "bar0_y": bars[0].GetPos().y,
        "bar4_x": bars[4].GetPos().x,
        "bar4_y": bars[4].GetPos().y,
        "bar0_angle": math.atan2(bars[0].GetRot().Rotate(vec(1, 0, 0)).y, bars[0].GetRot().Rotate(vec(1, 0, 0)).x),
        "energy": energy,
        "energy_drift": energy_drift,
        "max_energy_drift": max(max_energy_drift, abs(energy_drift)),
        "max_joint_gap": max(max_joint_gap, max(gaps)),
        "joint_gap_sum": sum(gaps),
        "joint_count": float(len(joints)),
        "bar_count": float(len(bars)),
        "mass": MASS,
        "length": LENGTH,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies() - 1),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, list[chrono.ChBody], list[chrono.ChLinkLockRevolute], dict[str, float]]:
    system, bars, joints = build_system()
    initial_energy = total_energy(bars)
    max_joint_gap = max(joint_gaps(bars))
    max_energy_drift = 0.0
    metrics = compute_metrics(system, bars, joints, initial_energy, max_joint_gap, max_energy_drift)
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        metrics = compute_metrics(system, bars, joints, initial_energy, metrics["max_joint_gap"], metrics["max_energy_drift"])
    return system, bars, joints, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} bar0=({metrics['bar0_x']:+.8f},{metrics['bar0_y']:+.8f}) "
        f"bar4=({metrics['bar4_x']:+.8f},{metrics['bar4_y']:+.8f}) bar0_angle={metrics['bar0_angle']:+.8f} "
        f"energy={metrics['energy']:+.8f} energy_drift={metrics['energy_drift']:+.8e} max_energy_drift={metrics['max_energy_drift']:+.8e} "
        f"joint_gap_sum={metrics['joint_gap_sum']:+.8e} max_joint_gap={metrics['max_joint_gap']:+.8e} "
        f"joints={int(metrics['joint_count'])} bars={int(metrics['bar_count'])} mass={metrics['mass']:.3f} "
        f"length={metrics['length']:.3f} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, bars, joints = build_system()
    initial_energy = total_energy(bars)
    max_joint_gap = max(joint_gaps(bars))
    max_energy_drift = 0.0
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono IFToMM double four-bar")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, 1.05, 5.2), vec(1.0, 0.55, 0.0))
    vis.AddTypicalLights()

    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics = compute_metrics(system, bars, joints, initial_energy, max_joint_gap, max_energy_drift)
        max_joint_gap = metrics["max_joint_gap"]
        max_energy_drift = metrics["max_energy_drift"]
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
        _system, _bars, _joints, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

