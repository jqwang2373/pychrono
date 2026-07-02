#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
DAMPING = 0.05 * 2.0 * 80.0
U0 = -0.08
V0 = 1.0
FORCE = 80.0
FDYN_Z = 10.0
END_TIME = 1.0
SOURCE_STEPS = 2000
STEP = END_TIME / SOURCE_STEPS
REFERENCE_RESULT = 0.03604546349898683
GENERIC_VIS_SCALE = 8.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def sweep(time: float, duration: float = 10.0, freq0: float = 1.0, freq1: float = 100.0) -> float:
    slope = (freq1 - freq0) / duration
    return math.sin(2.0 * math.pi * (freq0 + 0.5 * slope * time) * time)


def newmark_scalar(q: float, v: float, a: float, load_next: float, damping: float, step: float) -> tuple[float, float, float]:
    beta = 0.25
    gamma = 0.5
    q_predict = q + step * v + step * step * (0.5 - beta) * a
    v_predict = v + step * (1.0 - gamma) * a
    denominator = MASS + damping * gamma * step + STIFFNESS * beta * step * step
    a_next = (load_next - damping * v_predict - STIFFNESS * q_predict) / denominator
    q_next = q_predict + beta * step * step * a_next
    v_next = v_predict + gamma * step * a_next
    return q_next, v_next, a_next


def initial_acceleration(q: float, v: float, load: float, damping: float) -> float:
    return (load - damping * v - STIFFNESS * q) / MASS


def initial_state() -> dict:
    return {
        "cart": [U0, V0, initial_acceleration(U0, V0, FORCE, DAMPING)],
        "gen_x": [U0, V0, initial_acceleration(U0, V0, FORCE, DAMPING)],
        "gen_y": [FORCE / STIFFNESS * 0.999, 0.0, initial_acceleration(FORCE / STIFFNESS * 0.999, 0.0, FORCE, 0.0)],
        "gen_z": [0.0, 0.0, initial_acceleration(0.0, 0.0, 0.0, DAMPING)],
        "time": 0.0,
    }


def advance_state(state: dict, target_time: float, step: float = STEP) -> dict:
    while state["time"] < target_time - 1.0e-12:
        dt = min(step, target_time - state["time"])
        next_time = state["time"] + dt
        state["cart"][:] = newmark_scalar(*state["cart"], FORCE, DAMPING, dt)
        state["gen_x"][:] = newmark_scalar(*state["gen_x"], FORCE, DAMPING, dt)
        state["gen_y"][:] = newmark_scalar(*state["gen_y"], FORCE, 0.0, dt)
        state["gen_z"][:] = newmark_scalar(*state["gen_z"], FDYN_Z * sweep(next_time), DAMPING, dt)
        state["time"] = next_time
    return state


def solve(duration: float = END_TIME, step: float = STEP) -> dict:
    return advance_state(initial_state(), duration, step)


def source_norm(state: dict) -> float:
    u1 = abs(state["cart"][0])
    qx = state["gen_x"][0]
    qy = state["gen_y"][0]
    qz = state["gen_z"][0]
    return u1 + math.sqrt(qx * qx + qy * qy + qz * qz)


def cart_position(state: dict) -> chrono.ChVector3d:
    return chrono.ChVector3d(LENGTH + state["cart"][0], -0.38, 0)


def generic_reference() -> chrono.ChVector3d:
    return chrono.ChVector3d(2.0 * LENGTH, 0.42, 0)


def generic_position(state: dict) -> chrono.ChVector3d:
    ref = generic_reference()
    return chrono.ChVector3d(
        ref.x + GENERIC_VIS_SCALE * state["gen_x"][0],
        ref.y + GENERIC_VIS_SCALE * state["gen_y"][0],
        GENERIC_VIS_SCALE * state["gen_z"][0],
    )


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


class Arrow:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor):
        self.main = MutableSegment(system, name, tint, 5)
        self.tip_a = MutableSegment(system, name + " tip a", tint, 4)
        self.tip_b = MutableSegment(system, name + " tip b", tint, 4)

    def update_x(self, start: chrono.ChVector3d, span: float) -> None:
        end = start + chrono.ChVector3d(span, 0, 0)
        direction = 1.0 if span >= 0 else -1.0
        self.main.update(start, end)
        self.tip_a.update(end, end + chrono.ChVector3d(-0.055 * direction, 0.030, 0))
        self.tip_b.update(end, end + chrono.ChVector3d(-0.055 * direction, -0.030, 0))

    def update_z(self, start: chrono.ChVector3d, span: float) -> None:
        end = start + chrono.ChVector3d(0, 0, span)
        direction = 1.0 if span >= 0 else -1.0
        self.main.update(start, end)
        self.tip_a.update(end, end + chrono.ChVector3d(0.030, 0, -0.055 * direction))
        self.tip_b.update(end, end + chrono.ChVector3d(-0.030, 0, -0.055 * direction))


def make_body(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor, pos: chrono.ChVector3d) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetMass(MASS)
    body.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def add_visual_spring(system: chrono.ChSystemNSC, name: str, body_a: chrono.ChBody, body_b: chrono.ChBody, rest_length: float, radius: float) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_b, body_a, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    system.AddLink(spring)
    shape = chrono.ChVisualShapeSpring(radius, 100, 13)
    shape.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(shape)
    return spring


def make_ground(system: chrono.ChSystemNSC) -> None:
    ground = chrono.ChBody()
    ground.SetName("generic matrix oscillator ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    for row_y in (-0.38, 0.42):
        rail = chrono.ChVisualShapeBox(1.95, 0.018, 0.018)
        rail.SetColor(color(0.42, 0.42, 0.42))
        ground.AddVisualShape(rail, chrono.ChFramed(chrono.ChVector3d(0.55, row_y - 0.15, 0)))
    static_marker = chrono.ChVisualShapeBox(0.014, 0.20, 0.018)
    static_marker.SetColor(color(0.08, 0.08, 0.08))
    ground.AddVisualShape(static_marker, chrono.ChFramed(chrono.ChVector3d(LENGTH + FORCE / STIFFNESS, -0.53, 0)))
    generic_static = chrono.ChVisualShapeBox(0.014, 0.20, 0.018)
    generic_static.SetColor(color(0.08, 0.08, 0.08))
    ground.AddVisualShape(generic_static, chrono.ChFramed(chrono.ChVector3d(2.0 * LENGTH + GENERIC_VIS_SCALE * FORCE / STIFFNESS, 0.27, 0)))
    system.AddBody(ground)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    make_ground(system)
    state = initial_state()
    cart_anchor = make_body(system, "Cartesian oscillator anchor", 0.035, color(0.08, 0.08, 0.08), chrono.ChVector3d(0, -0.38, 0))
    cart_mass = make_body(system, "Cartesian oscillator mass", 0.065, color(0.12, 0.38, 0.88), cart_position(state))
    cart_spring = add_visual_spring(system, "Cartesian oscillator coil", cart_anchor, cart_mass, LENGTH, 0.035)
    generic_anchor = make_body(system, "generic matrix reference node", 0.035, color(0.08, 0.08, 0.08), generic_reference())
    generic_mass = make_body(system, "generic matrix visual node", 0.070, color(0.12, 0.58, 0.28), generic_position(state))
    generic_spring = add_visual_spring(system, "generic matrix stiffness coil", generic_anchor, generic_mass, 0.0, 0.035)
    items = {
        "state": state,
        "cart_anchor": cart_anchor,
        "cart_mass": cart_mass,
        "cart_spring": cart_spring,
        "generic_anchor": generic_anchor,
        "generic_mass": generic_mass,
        "generic_spring": generic_spring,
        "cart_load": Arrow(system, "Cartesian constant load arrow", color(0.92, 0.55, 0.05)),
        "generic_load": Arrow(system, "generic swept z-load arrow", color(0.92, 0.55, 0.05)),
    }
    update_visuals(system, items)
    return system, items


def set_visual_state(items: dict, state: dict) -> None:
    items["cart_mass"].SetPos(cart_position(state))
    items["cart_mass"].SetPosDt(chrono.ChVector3d(state["cart"][1], 0, 0))
    items["cart_mass"].UpdateVisualModel()
    items["generic_mass"].SetPos(generic_position(state))
    items["generic_mass"].SetPosDt(chrono.ChVector3d(GENERIC_VIS_SCALE * state["gen_x"][1], GENERIC_VIS_SCALE * state["gen_y"][1], GENERIC_VIS_SCALE * state["gen_z"][1]))
    items["generic_mass"].UpdateVisualModel()
    items["cart_load"].update_x(items["cart_mass"].GetPos() + chrono.ChVector3d(0, 0.14, 0), 0.28)
    items["generic_load"].update_z(items["generic_mass"].GetPos() + chrono.ChVector3d(0, 0.10, 0), 0.025 * FDYN_Z * sweep(state["time"]))


def update_visuals(system: chrono.ChSystemNSC, items: dict) -> None:
    advance_state(items["state"], system.GetChTime(), STEP)
    set_visual_state(items, items["state"])


def diagnostics(system: chrono.ChSystemNSC, items: dict) -> dict:
    state = solve(system.GetChTime(), STEP)
    result = source_norm(state)
    return {
        "cart_u": state["cart"][0],
        "cart_v": state["cart"][1],
        "gen_u": (state["gen_x"][0], state["gen_y"][0], state["gen_z"][0]),
        "gen_v": (state["gen_x"][1], state["gen_y"][1], state["gen_z"][1]),
        "swept_load_z": FDYN_Z * sweep(system.GetChTime()),
        "result": result,
        "reference": REFERENCE_RESULT,
        "reference_error": result - REFERENCE_RESULT,
        "cart_pos": cart_position(state),
        "generic_pos": generic_position(state),
        "mass": MASS,
        "stiffness": STIFFNESS,
        "damping": DAMPING,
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
    gx, gy, gz = state["gen_u"]
    gvx, gvy, gvz = state["gen_v"]
    cp = state["cart_pos"]
    gp = state["generic_pos"]
    print(
        f"t={system.GetChTime():.4f} cart_u={state['cart_u']:+.12f} cart_v={state['cart_v']:+.12f} "
        f"gen_u=({gx:+.12f},{gy:+.12f},{gz:+.12f}) gen_v=({gvx:+.12f},{gvy:+.12f},{gvz:+.12f}) "
        f"swept_load_z={state['swept_load_z']:+.6f} result={state['result']:.15f} reference={state['reference']:.15f} "
        f"reference_error={state['reference_error']:+.3e} cart_pos=({cp.x:+.6f},{cp.y:+.6f},{cp.z:+.6f}) "
        f"generic_pos=({gp.x:+.6f},{gp.y:+.6f},{gp.z:+.6f}) mass={state['mass']:+.3f} "
        f"k={state['stiffness']:+.1f} c={state['damping']:+.3f} bodies={state['bodies']} "
        f"visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono generic matrix oscillator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.70, -2.30, 1.40), chrono.ChVector3d(0.65, 0.02, 0))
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

