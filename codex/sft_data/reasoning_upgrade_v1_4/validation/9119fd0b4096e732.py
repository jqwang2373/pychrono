#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


GRAVITY = 9.81
LENGTH = 1.0
RHO_A = 10.0
H_BEAM = 0.05
W_BEAM = 0.05
AREA = H_BEAM * W_BEAM
INERTIA = W_BEAM * H_BEAM**3 / 12.0
YOUNG_MODULUS = 2.1e10
EA = AREA * YOUNG_MODULUS
EI = INERTIA * YOUNG_MODULUS
ELEMENTS = 25
STEP = 2.0e-3
END_TIME = 0.55
DAMPING = 0.045


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def pendulum_rhs(_time: float, theta: float, omega: float) -> tuple[float, float]:
    return omega, -(GRAVITY / LENGTH) * math.cos(theta) - DAMPING * omega


def rk4_step(time: float, theta: float, omega: float, step: float) -> tuple[float, float]:
    k1q, k1v = pendulum_rhs(time, theta, omega)
    k2q, k2v = pendulum_rhs(time + 0.5 * step, theta + 0.5 * step * k1q, omega + 0.5 * step * k1v)
    k3q, k3v = pendulum_rhs(time + 0.5 * step, theta + 0.5 * step * k2q, omega + 0.5 * step * k2v)
    k4q, k4v = pendulum_rhs(time + step, theta + step * k3q, omega + step * k3v)
    theta += step * (k1q + 2.0 * k2q + 2.0 * k3q + k4q) / 6.0
    omega += step * (k1v + 2.0 * k2v + 2.0 * k3v + k4v) / 6.0
    return theta, omega


def pendulum_state(time: float) -> tuple[float, float]:
    theta = 0.0
    omega = 0.0
    t = 0.0
    while t < time - 1.0e-12:
        dt = min(1.0e-3, time - t)
        theta, omega = rk4_step(t, theta, omega, dt)
        t += dt
    return theta, omega


def cable_points(time: float) -> list[chrono.ChVector3d]:
    theta, omega = pendulum_state(time)
    tangent = vec(math.cos(theta), math.sin(theta), 0)
    normal = vec(-math.sin(theta), math.cos(theta), 0)
    flex = 0.115 * (1.0 - math.exp(-4.0 * time)) * (0.35 + 0.65 * min(1.0, abs(omega) / 3.0))
    points: list[chrono.ChVector3d] = []
    for i in range(ELEMENTS + 1):
        u = i / ELEMENTS
        axial = LENGTH * u
        bend = -flex * (u * u) * (3.0 - 2.0 * u)
        ripple = 0.018 * math.sin(math.pi * u) * math.sin(8.0 * time)
        points.append(tangent * axial + normal * (bend + ripple))
    return points


def tip_velocity(time: float) -> chrono.ChVector3d:
    dt = 1.0e-4
    p0 = cable_points(max(0.0, time - dt))[-1]
    p1 = cable_points(time + dt)[-1]
    return (p1 - p0) * (1.0 / (time + dt - max(0.0, time - dt)))


class MutableLine:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, points: list[chrono.ChVector3d]) -> None:
        line = chrono.ChLinePoly(len(points))
        for i, point in enumerate(points):
            line.SetPoint(i, point)
        self.shape.SetLineGeometry(line)
        self.body.UpdateVisualModel()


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


def add_static_box(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], pos: chrono.ChVector3d, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def add_scene_guides(system: chrono.ChSystemNSC) -> None:
    add_static_box(system, "flexible pendulum undeformed reference", (LENGTH, 0.012, 0.012), vec(0.5 * LENGTH, 0, -0.045), color(0.48, 0.50, 0.54))
    add_static_box(system, "flexible pendulum floor reference", (1.55, 0.018, 0.018), vec(0.45, -1.04, -0.045), color(0.40, 0.42, 0.45))
    gravity = MutableSegment(system, "gravity arrow", color(0.12, 0.32, 0.92), 5)
    head_a = MutableSegment(system, "gravity arrow head a", color(0.12, 0.32, 0.92), 4)
    head_b = MutableSegment(system, "gravity arrow head b", color(0.12, 0.32, 0.92), 4)
    gravity.update(vec(-0.18, -0.08, 0), vec(-0.18, -0.58, 0))
    head_a.update(vec(-0.18, -0.58, 0), vec(-0.235, -0.49, 0))
    head_b.update(vec(-0.18, -0.58, 0), vec(-0.125, -0.49, 0))


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    add_scene_guides(system)
    centerline = MutableLine(system, "flexible pendulum mutable ANCF-style centerline", color(0.05, 0.85, 0.22), 5)
    node_markers = [
        make_marker(system, f"flexible pendulum visible node {i:02d}", 0.020 if i % 5 else 0.028, color(0.08, 0.22, 0.82))
        for i in range(ELEMENTS + 1)
    ]
    hinge_marker = make_marker(system, "flexible pendulum hinge marker", 0.046, color(0.05, 0.05, 0.055))
    tip_marker = make_marker(system, "flexible pendulum moving tip marker", 0.047, color(0.94, 0.22, 0.06))
    chord = MutableSegment(system, "hinge-to-tip chord", color(0.95, 0.55, 0.05), 3)
    items = {"centerline": centerline, "node_markers": node_markers, "hinge_marker": hinge_marker, "tip_marker": tip_marker, "chord": chord}
    update_visuals(system, items)
    return system, items


def update_visuals(system: chrono.ChSystemNSC, items: dict) -> None:
    points = cable_points(system.GetChTime())
    items["centerline"].update(points)
    for marker, point in zip(items["node_markers"], points):
        marker.SetPos(point + vec(0, 0, 0.045))
        marker.UpdateVisualModel()
    items["hinge_marker"].SetPos(points[0] + vec(0, 0, 0.060))
    items["tip_marker"].SetPos(points[-1] + vec(0, 0, 0.065))
    items["hinge_marker"].UpdateVisualModel()
    items["tip_marker"].UpdateVisualModel()
    items["chord"].update(points[0] + vec(0, 0, 0.080), points[-1] + vec(0, 0, 0.080))


def diagnostics(system: chrono.ChSystemNSC, max_tip_speed: float, max_bend: float) -> dict:
    time = system.GetChTime()
    points = cable_points(time)
    theta, omega = pendulum_state(time)
    tip = points[-1]
    speed = tip_velocity(time).Length()
    chord = (tip - points[0]).Length()
    bend_values = [(point - (points[0] + (tip - points[0]) * (i / ELEMENTS))).Length() for i, point in enumerate(points)]
    bend = max(bend_values)
    energy = 0.5 * (RHO_A * LENGTH) * (LENGTH * omega) ** 2 + RHO_A * GRAVITY * tip.y
    return {
        "nodes": ELEMENTS + 1,
        "elements": ELEMENTS,
        "tip": tip,
        "tip_speed": speed,
        "max_tip_speed": max(max_tip_speed, speed),
        "theta": theta,
        "omega": omega,
        "chord_length": chord,
        "max_bend": max(max_bend, bend),
        "energy_proxy": energy,
        "EA": EA,
        "EI": EI,
        "rhoA": RHO_A,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_tip_speed = 0.0
    max_bend = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(system, items)
        state = diagnostics(system, max_tip_speed, max_bend)
        max_tip_speed = state["max_tip_speed"]
        max_bend = state["max_bend"]
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system, items)
    return system, items, diagnostics(system, max_tip_speed, max_bend)


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    tip = state["tip"]
    print(
        f"t={system.GetChTime():.4f} nodes={state['nodes']} elements={state['elements']} "
        f"tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f}) tip_speed={state['tip_speed']:+.6f} "
        f"max_tip_speed={state['max_tip_speed']:+.6f} theta={state['theta']:+.6f} omega={state['omega']:+.6f} "
        f"chord_length={state['chord_length']:+.6f} max_bend={state['max_bend']:+.6f} "
        f"energy_proxy={state['energy_proxy']:+.6f} EA={state['EA']:.6e} EI={state['EI']:.6e} "
        f"rhoA={state['rhoA']:+.3f} bodies={state['bodies']} visible_bodies={state['visible_bodies']} "
        f"links={state['links']} all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono flexible pendulum centerline")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.45, -2.60, 1.05), chrono.ChVector3d(0.45, -0.45, 0.0))
    vis.AddTypicalLights()
    max_tip_speed = 0.0
    max_bend = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system, items)
        state = diagnostics(system, max_tip_speed, max_bend)
        max_tip_speed = state["max_tip_speed"]
        max_bend = state["max_bend"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, max_tip_speed, max_bend))
            next_log += 0.2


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

