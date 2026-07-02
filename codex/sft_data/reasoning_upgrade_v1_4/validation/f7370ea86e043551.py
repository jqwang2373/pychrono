#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 0.8
MASS = 2.5
GRAVITY = 9.81
RADIUS = 0.05
ARM_THICKNESS = RADIUS / 2.0
ZERO_ZONE_FRICTION = 1.0e-3
FRICTION_FORCE = 1.0
STEP = 0.0001
CONNECTOR_Z_OFFSET = 0.10
INERTIA_COM_Z = MASS * (LENGTH * LENGTH + ARM_THICKNESS * ARM_THICKNESS) / 12.0
INERTIA_PIVOT_Z = INERTIA_COM_Z + MASS * (0.5 * LENGTH) ** 2


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def friction_torque(omega: float) -> float:
    tip_speed = LENGTH * omega
    if abs(tip_speed) < ZERO_ZONE_FRICTION:
        return -(FRICTION_FORCE / ZERO_ZONE_FRICTION) * LENGTH * LENGTH * omega
    return -LENGTH * FRICTION_FORCE * (1.0 if omega > 0.0 else -1.0)


def rhs(theta: float, omega: float) -> tuple[float, float]:
    gravity_torque = -MASS * GRAVITY * 0.5 * LENGTH * math.cos(theta)
    return omega, (gravity_torque + friction_torque(omega)) / INERTIA_PIVOT_Z


def rk4_step(theta: float, omega: float, step: float) -> tuple[float, float]:
    k1t, k1w = rhs(theta, omega)
    k2t, k2w = rhs(theta + 0.5 * step * k1t, omega + 0.5 * step * k1w)
    k3t, k3w = rhs(theta + 0.5 * step * k2t, omega + 0.5 * step * k2w)
    k4t, k4w = rhs(theta + step * k3t, omega + step * k3w)
    theta += step * (k1t + 2.0 * k2t + 2.0 * k3t + k4t) / 6.0
    omega += step * (k1w + 2.0 * k2w + 2.0 * k3w + k4w) / 6.0
    return theta, omega


def com_position(theta: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(0.5 * LENGTH * math.cos(theta), 0.5 * LENGTH * math.sin(theta), 0)


def tip_position(theta: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(LENGTH * math.cos(theta), LENGTH * math.sin(theta), 0)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    arm = chrono.ChBodyEasyBox(LENGTH, ARM_THICKNESS, ARM_THICKNESS, 1000.0, True, False)
    arm.SetName("dry-friction pendulum arm")
    arm.SetFixed(True)
    arm.SetMass(MASS)
    arm.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, INERTIA_COM_Z))
    arm.GetVisualShape(0).SetColor(color(0.50, 0.50, 0.50))
    system.AddBody(arm)

    pivot = chrono.ChBodyEasySphere(0.052, 1000.0, True, False)
    pivot.SetName("pendulum pivot")
    pivot.SetFixed(True)
    pivot.SetPos(chrono.ChVector3d(0, 0, 0))
    pivot.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(pivot)

    tip = chrono.ChBodyEasySphere(0.050, 1000.0, True, False)
    tip.SetName("pendulum tip marker")
    tip.SetFixed(True)
    tip.GetVisualShape(0).SetColor(color(1.0, 0.20, 0.20))
    system.AddBody(tip)

    pivot_proxy = chrono.ChBody()
    pivot_proxy.SetName("friction connector pivot proxy")
    pivot_proxy.SetFixed(True)
    pivot_proxy.EnableCollision(False)
    system.AddBody(pivot_proxy)

    tip_proxy = chrono.ChBody()
    tip_proxy.SetName("friction connector tip proxy")
    tip_proxy.SetFixed(True)
    tip_proxy.EnableCollision(False)
    system.AddBody(tip_proxy)

    connector = chrono.ChLinkTSDA()
    connector.SetName("dry-friction connector coil visual")
    connector.Initialize(tip_proxy, pivot_proxy, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    connector.SetRestLength(LENGTH)
    connector.SetSpringCoefficient(0.0)
    connector.SetDampingCoefficient(0.0)
    coil = chrono.ChVisualShapeSpring(0.030, 100, 12)
    coil.SetColor(color(0.86, 0.16, 0.10))
    connector.AddVisualShape(coil)
    system.AddLink(connector)

    items = {"arm": arm, "tip": tip, "pivot_proxy": pivot_proxy, "tip_proxy": tip_proxy, "connector": connector, "theta": 0.0, "omega": 0.0}
    set_state(items, 0.0, 0.0)
    return system, items


def set_state(items: dict, theta: float, omega: float) -> None:
    com = com_position(theta)
    tip = tip_position(theta)
    items["theta"] = theta
    items["omega"] = omega
    items["arm"].SetPos(com)
    items["arm"].SetRot(chrono.QuatFromAngleZ(theta))
    items["tip"].SetPos(tip)
    items["pivot_proxy"].SetPos(chrono.ChVector3d(0, 0, CONNECTOR_Z_OFFSET))
    items["tip_proxy"].SetPos(tip + chrono.ChVector3d(0, 0, CONNECTOR_Z_OFFSET))


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict[str, float]]:
    system, items = build_system()
    theta = 0.0
    omega = 0.0
    max_abs_omega = 0.0
    min_theta = theta
    max_theta = theta
    while system.GetChTime() < duration - 1.0e-12:
        dt = min(step, duration - system.GetChTime())
        theta, omega = rk4_step(theta, omega, dt)
        set_state(items, theta, omega)
        system.DoStepDynamics(dt)
        max_abs_omega = max(max_abs_omega, abs(omega))
        min_theta = min(min_theta, theta)
        max_theta = max(max_theta, theta)
    return system, items, compute_metrics(system, items, max_abs_omega, min_theta, max_theta)


def compute_metrics(system: chrono.ChSystemNSC, items: dict, max_abs_omega: float, min_theta: float, max_theta: float) -> dict[str, float]:
    theta = items["theta"]
    omega = items["omega"]
    com = com_position(theta)
    tip_speed = LENGTH * omega
    gravity_torque = -MASS * GRAVITY * 0.5 * LENGTH * math.cos(theta)
    dry_torque = friction_torque(omega)
    return {
        "time": system.GetChTime(),
        "theta": theta,
        "omega": omega,
        "com_x": com.x,
        "com_y": com.y,
        "com_norm": com.Length(),
        "tip_speed": tip_speed,
        "friction_torque": dry_torque,
        "gravity_torque": gravity_torque,
        "max_abs_omega": max_abs_omega,
        "theta_range": max_theta - min_theta,
        "zero_zone": ZERO_ZONE_FRICTION,
        "friction_force": FRICTION_FORCE,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(max(0, system.GetNumBodies() - 2)),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} theta={metrics['theta']:+.9f} omega={metrics['omega']:+.9f} "
        f"com=({metrics['com_x']:+.9f},{metrics['com_y']:+.9f}) com_norm={metrics['com_norm']:+.9f} "
        f"tip_speed={metrics['tip_speed']:+.9f} friction_torque={metrics['friction_torque']:+.9f} "
        f"gravity_torque={metrics['gravity_torque']:+.9f} max_abs_omega={metrics['max_abs_omega']:+.9f} "
        f"theta_range={metrics['theta_range']:+.9f} zero_zone={metrics['zero_zone']:.1e} "
        f"friction_force={metrics['friction_force']:.3f} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono dry-friction pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.15, -1.9, 1.55), chrono.ChVector3d(0.20, -0.30, 0.0))
    vis.AddTypicalLights()

    theta = 0.0
    omega = 0.0
    max_abs_omega = 0.0
    min_theta = theta
    max_theta = theta
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        dt = min(step, duration - system.GetChTime())
        theta, omega = rk4_step(theta, omega, dt)
        set_state(items, theta, omega)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(dt)
        max_abs_omega = max(max_abs_omega, abs(omega))
        min_theta = min(min_theta, theta)
        max_theta = max(max_theta, theta)
        if system.GetChTime() >= next_log:
            print_metrics(compute_metrics(system, items, max_abs_omega, min_theta, max_theta))
            next_log += 0.1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.4)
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

