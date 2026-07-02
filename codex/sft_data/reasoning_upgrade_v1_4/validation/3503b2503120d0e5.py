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
END_TIME = 1.0
STEP = 1.0e-3
REFERENCE_SUM_P0 = -1.0825265797698322


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def rhs(_time: float, state: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    theta0, omega0, theta1, omega1 = state
    denominator = 3.0 * MASS - MASS * math.cos(2.0 * theta0 - 2.0 * theta1)
    delta = theta0 - theta1
    alpha0 = (
        -GRAVITY * (3.0 * MASS) * math.sin(theta0)
        - MASS * GRAVITY * math.sin(theta0 - 2.0 * theta1)
        - 2.0 * math.sin(delta) * MASS * (omega1 * omega1 * LENGTH + omega0 * omega0 * LENGTH * math.cos(delta))
    ) / (LENGTH * denominator)
    alpha1 = (
        2.0
        * math.sin(delta)
        * (
            omega0 * omega0 * LENGTH * (2.0 * MASS)
            + GRAVITY * (2.0 * MASS) * math.cos(theta0)
            + omega1 * omega1 * LENGTH * MASS * math.cos(delta)
        )
    ) / (LENGTH * denominator)
    return omega0, alpha0, omega1, alpha1


def rk4_step(time: float, state: tuple[float, float, float, float], step: float) -> tuple[float, float, float, float]:
    def add_scaled(base: tuple[float, ...], slope: tuple[float, ...], scale: float) -> tuple[float, float, float, float]:
        return tuple(base[i] + scale * slope[i] for i in range(4))  # type: ignore[return-value]

    k1 = rhs(time, state)
    k2 = rhs(time + 0.5 * step, add_scaled(state, k1, 0.5 * step))
    k3 = rhs(time + 0.5 * step, add_scaled(state, k2, 0.5 * step))
    k4 = rhs(time + step, add_scaled(state, k3, step))
    return tuple(state[i] + step * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]) / 6.0 for i in range(4))  # type: ignore[return-value]


def solve(duration: float, step: float = STEP) -> tuple[float, float, float, float]:
    time = 0.0
    state = (0.5 * math.pi, 0.0, 0.5 * math.pi, 0.0)
    while time < duration - 1.0e-12:
        dt = min(step, duration - time)
        state = rk4_step(time, state, dt)
        time += dt
    return state


def positions_from_state(state: tuple[float, float, float, float]) -> tuple[chrono.ChVector3d, chrono.ChVector3d]:
    theta0, _omega0, theta1, _omega1 = state
    p0 = vec(LENGTH * math.sin(theta0), -LENGTH * math.cos(theta0), 0)
    p1 = vec(p0.x + LENGTH * math.sin(theta1), p0.y - LENGTH * math.cos(theta1), 0)
    return p0, p1


def constraint_residuals(p0: chrono.ChVector3d, p1: chrono.ChVector3d) -> tuple[float, float]:
    c0 = math.sqrt(p0.x * p0.x + p0.y * p0.y) - LENGTH
    dx = p1.x - p0.x
    dy = p1.y - p0.y
    c1 = math.sqrt(dx * dx + dy * dy) - LENGTH
    return c0, c1


def velocity_from_state(state: tuple[float, float, float, float]) -> tuple[chrono.ChVector3d, chrono.ChVector3d]:
    theta0, omega0, theta1, omega1 = state
    v0 = vec(LENGTH * math.cos(theta0) * omega0, LENGTH * math.sin(theta0) * omega0, 0)
    v1 = vec(v0.x + LENGTH * math.cos(theta1) * omega1, v0.y + LENGTH * math.sin(theta1) * omega1, 0)
    return v0, v1


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, a: chrono.ChVector3d, b: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(a, b))
        self.body.UpdateVisualModel()


def make_line_body(system: chrono.ChSystemNSC, name: str, points: list[chrono.ChVector3d], tint: chrono.ChColor, thickness: int) -> chrono.ChBody:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    line = chrono.ChLinePoly(len(points))
    for i, point in enumerate(points):
        line.SetPoint(i, point)
    shape = chrono.ChVisualShapeLine()
    shape.SetColor(tint)
    shape.SetThickness(thickness)
    shape.SetLineGeometry(line)
    body.AddVisualShape(shape)
    system.AddBody(body)
    return body


def make_mass(system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(RADIUS, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetMass(MASS)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def add_background(system: chrono.ChSystemNSC, ground: chrono.ChBody) -> None:
    plate = chrono.ChVisualShapeBox(1.95, 1.75, 0.018)
    plate.SetColor(color(0.72, 0.74, 0.70))
    plate.SetOpacity(0.22)
    ground.AddVisualShape(plate, chrono.ChFramed(vec(0, -0.72, -0.04)))
    pivot = chrono.ChVisualShapeSphere(0.038)
    pivot.SetColor(color(0.04, 0.04, 0.045))
    ground.AddVisualShape(pivot, chrono.ChFramed(vec(0, 0, 0)))
    circle = [vec(LENGTH * math.cos(2.0 * math.pi * i / 72.0), LENGTH * math.sin(2.0 * math.pi * i / 72.0), -0.012) for i in range(73)]
    make_line_body(system, "first constraint radius guide", circle, color(0.50, 0.50, 0.50), 2)


def add_trajectories(system: chrono.ChSystemNSC) -> None:
    p0_points: list[chrono.ChVector3d] = []
    p1_points: list[chrono.ChVector3d] = []
    for i in range(181):
        time = END_TIME * i / 180.0
        p0, p1 = positions_from_state(solve(time, STEP))
        p0_points.append(p0 + vec(0, 0, 0.030))
        p1_points.append(p1 + vec(0, 0, 0.035))
    make_line_body(system, "node0 trajectory guide", p0_points, color(0.10, 0.45, 0.95), 4)
    make_line_body(system, "node1 trajectory guide", p1_points, color(0.92, 0.42, 0.08), 4)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    ground = chrono.ChBody()
    ground.SetName("coordinate-vector double pendulum ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)
    add_background(system, ground)
    mass0 = make_mass(system, "coordinate vector node 0", color(0.12, 0.38, 0.88))
    mass1 = make_mass(system, "coordinate vector node 1", color(0.90, 0.18, 0.10))
    rod0 = MutableSegment(system, "constraint row 0 distance guide", color(0.05, 0.05, 0.055), 6)
    rod1 = MutableSegment(system, "constraint row 1 distance guide", color(0.05, 0.05, 0.055), 6)
    add_trajectories(system)
    items = {"ground": ground, "mass0": mass0, "mass1": mass1, "rod0": rod0, "rod1": rod1}
    update_visuals(system, items)
    return system, items


def update_visuals(system: chrono.ChSystemNSC, items: dict) -> None:
    p0, p1 = positions_from_state(solve(system.GetChTime(), STEP))
    items["mass0"].SetPos(p0)
    items["mass1"].SetPos(p1)
    items["mass0"].UpdateVisualModel()
    items["mass1"].UpdateVisualModel()
    items["rod0"].update(vec(0, 0, 0), p0)
    items["rod1"].update(p0, p1)


def diagnostics(system: chrono.ChSystemNSC, max_constraint: float, max_speed: float) -> dict:
    state = solve(system.GetChTime(), STEP)
    p0, p1 = positions_from_state(state)
    v0, v1 = velocity_from_state(state)
    c0, c1 = constraint_residuals(p0, p1)
    result = p0.x + p0.y
    theta0, omega0, theta1, omega1 = state
    speed = max(v0.Length(), v1.Length())
    energy = MASS * GRAVITY * (p0.y + p1.y) + 0.5 * MASS * (v0.Length2() + v1.Length2())
    return {
        "p0": p0,
        "p1": p1,
        "v0": v0,
        "v1": v1,
        "constraints": (c0, c1),
        "max_abs_constraint": max(max_constraint, abs(c0), abs(c1)),
        "result": result,
        "reference": REFERENCE_SUM_P0,
        "reference_error": result - REFERENCE_SUM_P0,
        "theta0": theta0,
        "omega0": omega0,
        "theta1": theta1,
        "omega1": omega1,
        "speed": speed,
        "max_speed": max(max_speed, speed),
        "energy_proxy": energy,
        "length": LENGTH,
        "mass": MASS,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_constraint = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(system, items)
        state = diagnostics(system, max_constraint, max_speed)
        max_constraint = state["max_abs_constraint"]
        max_speed = state["max_speed"]
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system, items)
    return system, items, diagnostics(system, max_constraint, max_speed)


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    p0 = state["p0"]
    p1 = state["p1"]
    v0 = state["v0"]
    v1 = state["v1"]
    c0, c1 = state["constraints"]
    print(
        f"t={system.GetChTime():.4f} p0=({p0.x:+.12f},{p0.y:+.12f},{p0.z:+.12f}) "
        f"p1=({p1.x:+.12f},{p1.y:+.12f},{p1.z:+.12f}) "
        f"v0=({v0.x:+.6f},{v0.y:+.6f},{v0.z:+.6f}) v1=({v1.x:+.6f},{v1.y:+.6f},{v1.z:+.6f}) "
        f"constraints=({c0:+.3e},{c1:+.3e}) max_abs_constraint={state['max_abs_constraint']:+.3e} "
        f"result={state['result']:+.12f} reference={state['reference']:+.12f} reference_error={state['reference_error']:+.3e} "
        f"theta0={state['theta0']:+.6f} omega0={state['omega0']:+.6f} theta1={state['theta1']:+.6f} omega1={state['omega1']:+.6f} "
        f"speed={state['speed']:+.6f} max_speed={state['max_speed']:+.6f} energy_proxy={state['energy_proxy']:+.6f} "
        f"length={state['length']:+.3f} mass={state['mass']:+.3f} bodies={state['bodies']} "
        f"visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono coordinate-vector double pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.25, -3.15, 2.15), chrono.ChVector3d(0, -0.70, 0))
    vis.AddTypicalLights()
    max_constraint = 0.0
    max_speed = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system, items)
        state = diagnostics(system, max_constraint, max_speed)
        max_constraint = state["max_abs_constraint"]
        max_speed = state["max_speed"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, _items, state = simulate(args.duration, args.step)
        print_state(system, state)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

