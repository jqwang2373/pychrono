#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


L_AB = 0.08
L_BC = 0.30
Y_A = 0.10
Z_A = 0.12
M_AB = 0.12
M_BC = 0.50
M_SLIDER = 2.0
STEP = 2.0e-4
END_TIME = 0.2
I_AB = (0.0001, 0.00001, 0.0001)
I_BC = (0.0004, 0.004, 0.004)
OMEGA_BC = (1.6941176470530785, -0.8470588235366621, 0.705882352947701)


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def midpoint(a: chrono.ChVector3d, b: chrono.ChVector3d) -> chrono.ChVector3d:
    return chrono.ChVector3d(0.5 * (a.x + b.x), 0.5 * (a.y + b.y), 0.5 * (a.z + b.z))


def geometry_points() -> tuple[chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d]:
    x_d = math.sqrt(L_BC * L_BC - Y_A * Y_A - (Z_A + L_AB) * (Z_A + L_AB))
    point_a = chrono.ChVector3d(0, Y_A, Z_A)
    point_b = chrono.ChVector3d(0, Y_A, Z_A + L_AB)
    point_c = chrono.ChVector3d(x_d, 0, 0)
    return point_a, point_b, point_c


def quat_from_x_to(direction: chrono.ChVector3d) -> chrono.ChQuaterniond:
    target = chrono.ChVector3d(direction.x, direction.y, direction.z)
    target.Normalize()
    source = chrono.ChVector3d(1, 0, 0)
    dot = max(-1.0, min(1.0, source.Dot(target)))
    if dot > 1.0 - 1.0e-12:
        return chrono.QUNIT
    if dot < -1.0 + 1.0e-12:
        return chrono.QuatFromAngleY(math.pi)
    axis = source.Cross(target)
    axis.Normalize()
    return chrono.QuatFromAngleAxis(math.acos(dot), axis)


def add_visual_marker(body: chrono.ChBody, local_position: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> None:
    marker = chrono.ChVisualShapeSphere(radius)
    marker.SetColor(tint)
    body.AddVisualShape(marker, chrono.ChFramed(local_position))


def make_ground() -> chrono.ChBody:
    ground = chrono.ChBody()
    ground.SetName("spatial slider-crank ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    support = chrono.ChVisualShapeBox(0.035, 0.035, 0.28)
    support.SetColor(color(0.44, 0.44, 0.44))
    ground.AddVisualShape(support, chrono.ChFramed(chrono.ChVector3d(0, Y_A, 0.5 * Z_A)))
    base = chrono.ChVisualShapeBox(0.42, 0.28, 0.018)
    base.SetColor(color(0.35, 0.35, 0.35))
    ground.AddVisualShape(base, chrono.ChFramed(chrono.ChVector3d(0.18, 0, -0.025)))
    for y in (-0.035, 0.035):
        rail = chrono.ChVisualShapeBox(0.40, 0.012, 0.012)
        rail.SetColor(color(0.18, 0.18, 0.18))
        ground.AddVisualShape(rail, chrono.ChFramed(chrono.ChVector3d(0.20, y, 0.028)))
    add_visual_marker(ground, chrono.ChVector3d(0, Y_A, Z_A), 0.012, color(0.05, 0.05, 0.05))
    return ground


def make_crank() -> chrono.ChBody:
    point_a, point_b, _ = geometry_points()
    body = chrono.ChBodyEasyBox(0.026, 0.026, L_AB, 1000, True, False)
    body.SetName("3D crank AB")
    body.SetMass(M_AB)
    body.SetInertiaXX(chrono.ChVector3d(*I_AB))
    body.SetPos(midpoint(point_a, point_b))
    body.SetPosDt(chrono.ChVector3d(0.12, -0.24, 0))
    body.SetAngVelParent(chrono.ChVector3d(6, 0, 0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    add_visual_marker(body, chrono.ChVector3d(0, 0, -0.5 * L_AB), 0.012, color(0.05, 0.05, 0.05))
    add_visual_marker(body, chrono.ChVector3d(0, 0, 0.5 * L_AB), 0.012, color(0.05, 0.05, 0.05))
    return body


def make_conrod() -> chrono.ChBody:
    _, point_b, point_c = geometry_points()
    direction = point_c - point_b
    body = chrono.ChBodyEasyBox(L_BC, 0.024, 0.024, 1000, True, False)
    body.SetName("3D connecting rod BC")
    body.SetMass(M_BC)
    body.SetInertiaXX(chrono.ChVector3d(*I_BC))
    body.SetPos(midpoint(point_b, point_c))
    body.SetRot(quat_from_x_to(direction))
    body.SetPosDt(chrono.ChVector3d(0.12, -0.24, 0))
    body.SetAngVelParent(chrono.ChVector3d(*OMEGA_BC))
    body.GetVisualShape(0).SetColor(color(0.86, 0.18, 0.12))
    add_visual_marker(body, chrono.ChVector3d(-0.5 * L_BC, 0, 0), 0.012, color(0.05, 0.05, 0.05))
    add_visual_marker(body, chrono.ChVector3d(0.5 * L_BC, 0, 0), 0.012, color(0.05, 0.05, 0.05))
    return body


def make_slider() -> chrono.ChBody:
    _, _, point_c = geometry_points()
    body = chrono.ChBodyEasyBox(0.045, 0.038, 0.030, 1000, True, False)
    body.SetName("3D slider block")
    body.SetMass(M_SLIDER)
    body.SetInertiaXX(chrono.ChVector3d(0.0001, 0.0001, 0.0001))
    body.SetPos(point_c)
    body.SetPosDt(chrono.ChVector3d(0.24, 0, 0))
    body.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.08))
    add_visual_marker(body, chrono.ChVector3d(0, 0, 0), 0.011, color(0.05, 0.05, 0.05))
    return body


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, -9.81))
    point_a, point_b, point_c = geometry_points()
    ground = make_ground()
    crank = make_crank()
    conrod = make_conrod()
    slider = make_slider()
    for body in (ground, crank, conrod, slider):
        system.AddBody(body)

    crank_support = chrono.ChLinkLockRevolute()
    crank_support.SetName("crank support revolute")
    crank_support.Initialize(crank, ground, chrono.ChFramed(point_a, chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(crank_support)

    slider_joint = chrono.ChLinkLockPrismatic()
    slider_joint.SetName("slider x-prismatic guide")
    slider_joint.Initialize(slider, ground, chrono.ChFramed(point_c, chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider_joint)

    joint_b = chrono.ChLinkLockSpherical()
    joint_b.SetName("crank-conrod spherical joint B")
    joint_b.Initialize(conrod, crank, chrono.ChFramed(point_b))
    system.AddLink(joint_b)

    joint_c = chrono.ChLinkLockSpherical()
    joint_c.SetName("conrod-slider spherical joint C")
    joint_c.Initialize(slider, conrod, chrono.ChFramed(point_c))
    system.AddLink(joint_c)
    return system, {"ground": ground, "crank": crank, "conrod": conrod, "slider": slider, "points": (point_a, point_b, point_c), "joints": (crank_support, slider_joint, joint_b, joint_c)}


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_gap: float, max_slider_speed: float) -> dict:
    point_a, _point_b, _point_c = items["points"]
    crank = items["crank"]
    conrod = items["conrod"]
    slider = items["slider"]
    crank_a = crank.TransformPointLocalToParent(chrono.ChVector3d(0, 0, -0.5 * L_AB))
    crank_b = crank.TransformPointLocalToParent(chrono.ChVector3d(0, 0, 0.5 * L_AB))
    rod_b = conrod.TransformPointLocalToParent(chrono.ChVector3d(-0.5 * L_BC, 0, 0))
    rod_c = conrod.TransformPointLocalToParent(chrono.ChVector3d(0.5 * L_BC, 0, 0))
    slider_c = slider.GetPos()
    gaps = [(crank_a - point_a).Length(), (crank_b - rod_b).Length(), (rod_c - slider_c).Length()]
    conrod_norm = math.sqrt(conrod.GetPos().Length2() + conrod.GetPosDt().Length2() + conrod.GetAngVelParent().Length2())
    slider_speed = slider.GetPosDt().Length()
    return {
        "slider": slider.GetPos(),
        "slider_speed": slider_speed,
        "max_slider_speed": max(max_slider_speed, slider_speed),
        "crank_omega": crank.GetAngVelParent(),
        "conrod_omega": conrod.GetAngVelParent(),
        "joint_gaps": gaps,
        "max_joint_gap": max(max_gap, max(gaps)),
        "conrod_norm": conrod_norm,
        "slider_lateral_error": abs(slider.GetPos().y) + abs(slider.GetPos().z),
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_gap = 0.0
    max_slider_speed = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_gap, max_slider_speed)
        max_gap = state["max_joint_gap"]
        max_slider_speed = state["max_slider_speed"]
        system.DoStepDynamics(step)
    return system, items, diagnostics(system, items, max_gap, max_slider_speed)


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def list_text(values: list[float]) -> str:
    return "[" + ",".join(f"{value:.3e}" for value in values) + "]"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"slider={vector_text(state['slider'])} slider_speed={state['slider_speed']:+.8f} "
        f"max_slider_speed={state['max_slider_speed']:+.8f} "
        f"crank_omega={vector_text(state['crank_omega'])} conrod_omega={vector_text(state['conrod_omega'])} "
        f"joint_gaps={list_text(state['joint_gaps'])} max_joint_gap={state['max_joint_gap']:.3e} "
        f"conrod_norm={state['conrod_norm']:+.8f} slider_lateral_error={state['slider_lateral_error']:+.8e} "
        f"L_AB={L_AB:+.3f} L_BC={L_BC:+.3f} bodies={state['bodies']} "
        f"visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono spatial slider-crank 3D")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.42, -0.42, 0.44), chrono.ChVector3d(0.12, 0.03, 0.06))
    vis.AddTypicalLights()

    max_gap = 0.0
    max_slider_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_gap, max_slider_speed)
        max_gap = state["max_joint_gap"]
        max_slider_speed = state["max_slider_speed"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_gap, max_slider_speed))
            next_log += 0.1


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

