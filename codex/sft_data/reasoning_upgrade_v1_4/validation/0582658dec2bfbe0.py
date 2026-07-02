#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


L1 = 0.5
L2 = 1.0
L3 = 1.0
WIDTH = 0.05
DENSITY = 1000.0
GRAVITY_X = 0.5
GRAVITY_Y = -9.81
STEP = 5.0e-3
END_TIME = 1.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def midpoint(a: chrono.ChVector3d, b: chrono.ChVector3d) -> chrono.ChVector3d:
    return chrono.ChVector3d(0.5 * (a.x + b.x), 0.5 * (a.y + b.y), 0.5 * (a.z + b.z))


def angle_between(a: chrono.ChVector3d, b: chrono.ChVector3d) -> float:
    return math.atan2(b.y - a.y, b.x - a.x)


def source_points() -> tuple[chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d]:
    p0 = chrono.ChVector3d(0, 0, 0)
    p1 = chrono.ChVector3d(0, L1, 0)
    p2 = chrono.ChVector3d(L2, L1, 0)
    p3 = chrono.ChVector3d(L2, L1 - L3, 0)
    return p0, p1, p2, p3


def make_ground(system: chrono.ChSystemNSC, points: tuple[chrono.ChVector3d, ...]) -> chrono.ChBody:
    ground = chrono.ChBody()
    ground.SetName("gravity four-bar ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)

    p0, _, _, p3 = points
    base = chrono.ChVisualShapeBox(1.35, 0.055, 0.055)
    base.SetColor(color(0.36, 0.36, 0.38))
    ground.AddVisualShape(base, chrono.ChFramed(midpoint(p0, p3)))

    for point in (p0, p3):
        hub = chrono.ChVisualShapeSphere(0.055)
        hub.SetColor(color(0.04, 0.04, 0.045))
        ground.AddVisualShape(hub, chrono.ChFramed(point))

        axis = chrono.ChVisualShapeCylinder(0.018, 0.18)
        axis.SetColor(color(0.72, 0.72, 0.74))
        ground.AddVisualShape(axis, chrono.ChFramed(point, chrono.QUNIT))

    system.AddBody(ground)
    return ground


def add_body_markers(body: chrono.ChBody, length: float) -> None:
    for x, tint in (
        (-0.5 * length, color(0.04, 0.04, 0.045)),
        (0.5 * length, color(0.96, 0.72, 0.08)),
    ):
        marker = chrono.ChVisualShapeSphere(0.040)
        marker.SetColor(tint)
        body.AddVisualShape(marker, chrono.ChFramed(chrono.ChVector3d(x, 0, 0)))

    axis = chrono.ChVisualShapeCylinder(0.014, 0.16)
    axis.SetColor(color(0.70, 0.70, 0.72))
    body.AddVisualShape(axis, chrono.ChFramed(chrono.ChVector3d(-0.5 * length, 0, 0), chrono.QUNIT))


def make_link(
    system: chrono.ChSystemNSC,
    name: str,
    p0: chrono.ChVector3d,
    p1: chrono.ChVector3d,
    length: float,
    tint: chrono.ChColor,
) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(length, WIDTH, WIDTH, DENSITY, True, False)
    body.SetName(name)
    body.EnableCollision(False)
    body.SetPos(midpoint(p0, p1))
    body.SetRot(chrono.QuatFromAngleZ(angle_between(p0, p1)))
    body.GetVisualShape(0).SetColor(tint)
    add_body_markers(body, length)
    system.AddBody(body)
    return body


def add_revolute(
    system: chrono.ChSystemNSC,
    name: str,
    body_a: chrono.ChBody,
    body_b: chrono.ChBody,
    point: chrono.ChVector3d,
) -> chrono.ChLinkLockRevolute:
    joint = chrono.ChLinkLockRevolute()
    joint.SetName(name)
    joint.Initialize(body_a, body_b, chrono.ChFramed(point, chrono.QUNIT))
    system.AddLink(joint)
    return joint


def make_axis_marker(system: chrono.ChSystemNSC, name: str, point: chrono.ChVector3d) -> chrono.ChBody:
    marker = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.024, 0.22, 1000, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(point)
    marker.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.09))
    system.AddBody(marker)
    return marker


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(GRAVITY_X, GRAVITY_Y, 0))

    points = source_points()
    p0, p1, p2, p3 = points
    ground = make_ground(system, points)
    link1 = make_link(system, "gravity four-bar short crank", p0, p1, L1, color(0.12, 0.42, 0.85))
    link2 = make_link(system, "gravity four-bar coupler", p1, p2, L2, color(0.10, 0.62, 0.28))
    link3 = make_link(system, "gravity four-bar closing rocker", p2, p3, L3, color(0.92, 0.22, 0.12))

    joints = [
        add_revolute(system, "left ground revolute", link1, ground, p0),
        add_revolute(system, "crank-coupler revolute", link2, link1, p1),
        add_revolute(system, "coupler-rocker revolute", link3, link2, p2),
        add_revolute(system, "right closing revolute", link3, ground, p3),
    ]

    for index, point in enumerate(points):
        make_axis_marker(system, f"visible four-bar pin axis {index + 1}", point)

    items = {"ground": ground, "links": (link1, link2, link3), "joints": joints, "points": points}
    return system, items


def local_endpoint(body: chrono.ChBody, local_x: float) -> chrono.ChVector3d:
    return body.TransformPointLocalToParent(chrono.ChVector3d(local_x, 0, 0))


def diagnostics(system: chrono.ChSystemNSC, items: dict) -> dict:
    link1, link2, link3 = items["links"]
    p0, p1, p2, p3 = items["points"]
    endpoints = [
        local_endpoint(link1, -0.5 * L1),
        local_endpoint(link1, 0.5 * L1),
        local_endpoint(link2, -0.5 * L2),
        local_endpoint(link2, 0.5 * L2),
        local_endpoint(link3, -0.5 * L3),
        local_endpoint(link3, 0.5 * L3),
    ]
    gaps = [
        (endpoints[0] - p0).Length(),
        (endpoints[1] - endpoints[2]).Length(),
        (endpoints[3] - endpoints[4]).Length(),
        (endpoints[5] - p3).Length(),
    ]
    angles = [
        angle_between(endpoints[0], endpoints[1]),
        angle_between(endpoints[2], endpoints[3]),
        angle_between(endpoints[4], endpoints[5]),
    ]
    speeds = [body.GetPosDt().Length() for body in items["links"]]
    return {
        "coupler_mid": link2.GetPos(),
        "joint_gaps": gaps,
        "angles": angles,
        "speeds": speeds,
        "loop_error": gaps[-1],
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_gap = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items)
        max_gap = max(max_gap, max(state["joint_gaps"]))
        max_speed = max(max_speed, max(state["speeds"]))
        system.DoStepDynamics(step)
    state = diagnostics(system, items)
    max_gap = max(max_gap, max(state["joint_gaps"]))
    max_speed = max(max_speed, max(state["speeds"]))
    state["max_joint_gap"] = max_gap
    state["max_speed"] = max_speed
    return system, items, state


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def list_text(values: list[float]) -> str:
    return "[" + ",".join(f"{value:+.6f}" for value in values) + "]"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"coupler_mid={vector_text(state['coupler_mid'])} "
        f"angles={list_text(state['angles'])} "
        f"joint_gaps={list_text(state['joint_gaps'])} "
        f"loop_error={state['loop_error']:.3e} "
        f"max_joint_gap={state['max_joint_gap']:.3e} "
        f"speeds={list_text(state['speeds'])} "
        f"max_speed={state['max_speed']:+.8f} "
        f"gravity=({GRAVITY_X:+.3f},{GRAVITY_Y:+.3f},+0.000) "
        f"bodies={state['bodies']} visible_bodies={state['bodies']} "
        f"links={state['links']} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono gravity four-bar kinematic tree")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.50, -2.35, 2.10), chrono.ChVector3d(0.50, 0.0, 0.0))
    vis.AddTypicalLights()

    max_gap = 0.0
    max_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items)
        max_gap = max(max_gap, max(state["joint_gaps"]))
        max_speed = max(max_speed, max(state["speeds"]))
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            state = diagnostics(system, items)
            state["max_joint_gap"] = max_gap
            state["max_speed"] = max_speed
            print_state(system, state)
            next_log += 0.25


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

