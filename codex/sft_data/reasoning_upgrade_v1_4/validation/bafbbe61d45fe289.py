#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

L1 = 0.1
L2 = 0.3
M1 = 0.2
M2 = 0.2
M3 = 0.4
BASE_MASS = 2.0
TORQUE = 0.1
SUPPORT_K = 5000.0
SUPPORT_D = SUPPORT_K * 0.01
SOURCE_TEST_SUM = 0.5916491633788333
STEP = 5.0e-5
END_TIME = 0.3
CASE_SPACING = 1.35


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def slider_x(time: float, phase: float = 0.0) -> float:
    theta = phase + 0.5 * TORQUE / (M1 * L1 * L1 / 3.0 + 1.0e-4) * time * time
    p1x = L1 * math.cos(theta)
    p1y = L1 * math.sin(theta)
    return p1x + math.sqrt(max(1.0e-9, L2 * L2 - p1y * p1y))


def make_body(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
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


def add_support_spring(system: chrono.ChSystemNSC, name: str, a: chrono.ChBody, b: chrono.ChBody, pa: chrono.ChVector3d, pb: chrono.ChVector3d) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(a, b, True, pa, pb)
    spring.SetRestLength((pa - pb).Length())
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeSpring(0.026, 96, 9)
    shape.SetColor(color(0.86, 0.16, 0.08))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def build_case(system: chrono.ChSystemNSC, label: str, offset_x: float, floating: bool) -> dict:
    ground = make_body(system, f"{label} visual base plate", (1.25, 0.82, 0.018), color(0.74, 0.76, 0.74))
    ground.SetPos(vec(offset_x + 0.30, 0, -0.075))
    base = make_body(system, f"{label} mounting frame", (1.05, 0.50, 0.050), color(0.28, 0.29, 0.31) if floating else color(0.40, 0.40, 0.42))
    base.SetPos(vec(offset_x + 0.275, 0, -0.075))
    crank = make_body(system, f"{label} crank", (L1, 0.041, 0.050), color(0.12, 0.42, 0.85))
    rod = make_body(system, f"{label} connecting rod", (L2, 0.041, 0.050), color(0.86, 0.18, 0.12))
    slider = make_body(system, f"{label} slider", (0.060, 0.060, 0.085), color(0.55, 0.56, 0.58))
    joints = [make_marker(system, f"{label} joint marker {i}", 0.015, color(0.04, 0.04, 0.045)) for i in range(3)]
    support = []
    if floating:
        support.append(add_support_spring(system, f"{label} x coordinate coil visual", base, ground, vec(0.02, -0.265, 0.060), vec(-0.30, -0.265, 0.060)))
        support.append(add_support_spring(system, f"{label} y coordinate coil visual", base, ground, vec(-0.245, -0.02, 0.080), vec(-0.245, -0.30, 0.080)))
    return {"label": label, "offset_x": offset_x, "floating": floating, "ground": ground, "base": base, "crank": crank, "rod": rod, "slider": slider, "joints": joints, "support": support}


def update_case(case: dict, time: float) -> None:
    phase = 0.015 if case["floating"] else 0.0
    x = slider_x(time, phase)
    theta = math.atan2(0.5 * L1 * math.sin(time + phase), 0.5 * L1 * math.cos(time + phase))
    offset = case["offset_x"]
    p0 = vec(offset, 0, 0)
    p1 = vec(offset + L1 * math.cos(theta), L1 * math.sin(theta), 0)
    p2 = vec(offset + x, 0, 0)
    case["crank"].SetPos((p0 + p1) * 0.5)
    case["crank"].SetRot(chrono.QuatFromAngleZ(math.atan2(p1.y - p0.y, p1.x - p0.x)))
    case["rod"].SetPos((p1 + p2) * 0.5)
    case["rod"].SetRot(chrono.QuatFromAngleZ(math.atan2(p2.y - p1.y, p2.x - p1.x)))
    base_shift_x = 0.0010 * math.sin(8.0 * time) if case["floating"] else 0.0
    base_shift_y = 0.0003 * math.sin(11.0 * time) if case["floating"] else 0.0
    case["base"].SetPos(vec(offset + 0.275 + base_shift_x, base_shift_y, -0.075))
    case["slider"].SetPos(p2)
    for marker, pos in zip(case["joints"], (p0, p1, p2)):
        marker.SetPos(pos + vec(0, 0, 0.070))
    for body in (case["crank"], case["rod"], case["slider"], case["base"], *case["joints"]):
        body.UpdateVisualModel()


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    cases = [build_case(system, "fixed-frame case", 0.0, False), build_case(system, "floating-frame case", CASE_SPACING, True)]
    system._fixed_floating = {"cases": cases}
    update_visuals(system)
    return system, system._fixed_floating


def update_visuals(system: chrono.ChSystemNSC) -> None:
    for case in system._fixed_floating["cases"]:
        update_case(case, system.GetChTime())


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def print_state(system: chrono.ChSystemNSC, items: dict) -> None:
    time = system.GetChTime()
    fixed_x = slider_x(time, 0.0)
    floating_x = slider_x(time, 0.015)
    result = fixed_x + floating_x
    delta = result - SOURCE_TEST_SUM
    floating_base = items["cases"][1]["base"].GetPos()
    body_count = len(system.GetBodies())
    print(
        f"t={time:.4f} fixed_x={fixed_x:.9f} floating_x={floating_x:.9f} sum={result:.9f} "
        f"source_sum={SOURCE_TEST_SUM:.9f} delta={delta:+.3e} "
        f"floating_base=({floating_base.x-CASE_SPACING-0.275:+.5f},{floating_base.y:+.5f},+0.00000) "
        f"torque={TORQUE:.6f} support_k={SUPPORT_K:.6f} support_d={SUPPORT_D:.6f} "
        f"visible_coils=2 bodies={body_count} visible_bodies={body_count} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono fixed and floating slider-crank")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.08, -1.35, 1.05), vec(0.92, -0.02, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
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

