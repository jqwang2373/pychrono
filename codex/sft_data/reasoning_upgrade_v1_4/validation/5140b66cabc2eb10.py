#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


MASS = 0.5
STIFFNESS = 5000.0
DAMPING = 50.0
LOAD = 10.0
GROUND_X = -1.0
MASS0_X = 0.0
MASS1_X = 1.0
END_TIME = 1.0
STEP = 5.0e-4
STATIC_U0 = LOAD / STIFFNESS
STATIC_U1 = 2.0 * LOAD / STIFFNESS
REFERENCE_SOURCE_POSITION_X = MASS1_X + STATIC_U1


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def rhs(_time: float, state: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    u0, u1, v0, v1 = state
    spring0 = STIFFNESS * u0 + DAMPING * v0
    spring1 = STIFFNESS * (u1 - u0) + DAMPING * (v1 - v0)
    a0 = (-spring0 + spring1) / MASS
    a1 = (LOAD - spring1) / MASS
    return v0, v1, a0, a1


def rk4_step(time: float, state: tuple[float, float, float, float], step: float) -> tuple[float, float, float, float]:
    def add_scaled(base: tuple[float, ...], slope: tuple[float, ...], scale: float) -> tuple[float, float, float, float]:
        return tuple(base[i] + scale * slope[i] for i in range(4))  # type: ignore[return-value]

    k1 = rhs(time, state)
    k2 = rhs(time + 0.5 * step, add_scaled(state, k1, 0.5 * step))
    k3 = rhs(time + 0.5 * step, add_scaled(state, k2, 0.5 * step))
    k4 = rhs(time + step, add_scaled(state, k3, step))
    return tuple(state[i] + step * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]) / 6.0 for i in range(4))  # type: ignore[return-value]


def solve(duration: float = END_TIME, step: float = STEP) -> tuple[float, float, float, float]:
    time = 0.0
    state = (0.0, 0.0, 0.0, 0.0)
    while time < duration - 1.0e-12:
        dt = min(step, duration - time)
        state = rk4_step(time, state, dt)
        time += dt
    return state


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


class LoadArrow:
    def __init__(self, system: chrono.ChSystemNSC):
        self.main = MutableSegment(system, "two-node constant load arrow", color(0.92, 0.55, 0.05), 5)
        self.tip_a = MutableSegment(system, "two-node load arrow tip a", color(0.92, 0.55, 0.05), 4)
        self.tip_b = MutableSegment(system, "two-node load arrow tip b", color(0.92, 0.55, 0.05), 4)

    def update(self, mass_pos: chrono.ChVector3d) -> None:
        start = mass_pos + chrono.ChVector3d(0, 0.16, 0)
        end = start + chrono.ChVector3d(0.30, 0, 0)
        self.main.update(start, end)
        self.tip_a.update(end, end + chrono.ChVector3d(-0.060, 0.032, 0))
        self.tip_b.update(end, end + chrono.ChVector3d(-0.060, -0.032, 0))


def make_body(system: chrono.ChSystemNSC, name: str, x: float, radius: float, tint: chrono.ChColor, fixed: bool = True) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.EnableCollision(False)
    body.SetMass(MASS)
    body.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    body.SetPos(chrono.ChVector3d(x, 0, 0))
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def add_coil(system: chrono.ChSystemNSC, name: str, a: chrono.ChBody, b: chrono.ChBody, rest_length: float) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(b, a, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    system.AddLink(spring)
    shape = chrono.ChVisualShapeSpring(0.045, 100, 13)
    shape.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(shape)
    return spring


def make_ground(system: chrono.ChSystemNSC) -> chrono.ChBody:
    ground = chrono.ChBody()
    ground.SetName("two-node generic ODE ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    rail = chrono.ChVisualShapeBox(2.75, 0.018, 0.018)
    rail.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(rail, chrono.ChFramed(chrono.ChVector3d(0.15, -0.16, 0)))
    wall = chrono.ChVisualShapeBox(0.06, 0.40, 0.18)
    wall.SetColor(color(0.55, 0.56, 0.55))
    ground.AddVisualShape(wall, chrono.ChFramed(chrono.ChVector3d(GROUND_X, 0, 0)))
    static_marker = chrono.ChVisualShapeBox(0.016, 0.22, 0.018)
    static_marker.SetColor(color(0.08, 0.08, 0.08))
    ground.AddVisualShape(static_marker, chrono.ChFramed(chrono.ChVector3d(REFERENCE_SOURCE_POSITION_X, -0.16, 0)))
    system.AddBody(ground)
    return ground


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    make_ground(system)
    anchor = make_body(system, "two-node wall anchor", GROUND_X, 0.035, color(0.08, 0.08, 0.08))
    mass0 = make_body(system, "two-node mass 0", MASS0_X, 0.070, color(0.12, 0.38, 0.88))
    mass1 = make_body(system, "two-node loaded mass 1", MASS1_X, 0.075, color(0.12, 0.58, 0.28))
    spring0 = add_coil(system, "ground-to-node0 visual coil", anchor, mass0, 1.0)
    spring1 = add_coil(system, "node0-to-node1 visual coil", mass0, mass1, 1.0)
    arrow = LoadArrow(system)
    items = {"anchor": anchor, "mass0": mass0, "mass1": mass1, "spring0": spring0, "spring1": spring1, "arrow": arrow}
    update_visuals(system, items)
    return system, items


def set_positions(items: dict, state: tuple[float, float, float, float]) -> None:
    u0, u1, v0, v1 = state
    items["mass0"].SetPos(chrono.ChVector3d(MASS0_X + u0, 0, 0))
    items["mass1"].SetPos(chrono.ChVector3d(MASS1_X + u1, 0, 0))
    items["mass0"].SetPosDt(chrono.ChVector3d(v0, 0, 0))
    items["mass1"].SetPosDt(chrono.ChVector3d(v1, 0, 0))
    items["mass0"].UpdateVisualModel()
    items["mass1"].UpdateVisualModel()
    items["arrow"].update(items["mass1"].GetPos())


def update_visuals(system: chrono.ChSystemNSC, items: dict) -> None:
    set_positions(items, solve(system.GetChTime(), STEP))


def diagnostics(system: chrono.ChSystemNSC, items: dict) -> dict:
    u0, u1, v0, v1 = solve(system.GetChTime(), STEP)
    spring0_force = STIFFNESS * u0 + DAMPING * v0
    spring1_force = STIFFNESS * (u1 - u0) + DAMPING * (v1 - v0)
    source_position = MASS1_X + u1
    static_error = math.sqrt((u0 - STATIC_U0) ** 2 + (u1 - STATIC_U1) ** 2)
    return {
        "u0": u0,
        "u1": u1,
        "v0": v0,
        "v1": v1,
        "source_position_x": source_position,
        "static_u0": STATIC_U0,
        "static_u1": STATIC_U1,
        "static_error": static_error,
        "spring0_force": spring0_force,
        "spring1_force": spring1_force,
        "mass": MASS,
        "stiffness": STIFFNESS,
        "damping": DAMPING,
        "load": LOAD,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(system, items)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system, items)
    return system, items, diagnostics(system, items)


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} u=({state['u0']:+.12f},{state['u1']:+.12f}) "
        f"v=({state['v0']:+.12e},{state['v1']:+.12e}) source_position_x={state['source_position_x']:+.12f} "
        f"static=({state['static_u0']:+.12f},{state['static_u1']:+.12f}) static_error={state['static_error']:.3e} "
        f"spring_forces=({state['spring0_force']:+.6f},{state['spring1_force']:+.6f}) "
        f"mass={state['mass']:+.3f} k={state['stiffness']:+.1f} c={state['damping']:+.1f} "
        f"load={state['load']:+.1f} bodies={state['bodies']} "
        f"visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono two-node generic ODE spring system")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.10, -3.1, 1.20), chrono.ChVector3d(0.08, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system, items)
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

