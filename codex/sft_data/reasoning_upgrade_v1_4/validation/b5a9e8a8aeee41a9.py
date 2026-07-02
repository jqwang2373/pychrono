#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


L1 = 0.5
L2 = 1.0
L3 = 1.0
WIDTH = 0.10
DENSITY = 1000.0
GRAVITY = -9.81
TARGET_OMEGA_Z = 5.0
D_CONTROL = 20.0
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
    ground.SetName("D-controlled four-bar ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)

    p0, _, _, p3 = points
    base = chrono.ChVisualShapeBox(1.35, 0.065, 0.065)
    base.SetColor(color(0.36, 0.36, 0.38))
    ground.AddVisualShape(base, chrono.ChFramed(midpoint(p0, p3)))

    for point in (p0, p3):
        hub = chrono.ChVisualShapeSphere(0.065)
        hub.SetColor(color(0.04, 0.04, 0.045))
        ground.AddVisualShape(hub, chrono.ChFramed(point))

        axis = chrono.ChVisualShapeCylinder(0.024, 0.25)
        axis.SetColor(color(0.72, 0.72, 0.74))
        ground.AddVisualShape(axis, chrono.ChFramed(point, chrono.QUNIT))

    system.AddBody(ground)
    return ground


def add_body_markers(body: chrono.ChBody, length: float) -> None:
    for x, tint in (
        (-0.5 * length, color(0.04, 0.04, 0.045)),
        (0.5 * length, color(0.96, 0.72, 0.08)),
    ):
        marker = chrono.ChVisualShapeSphere(0.045)
        marker.SetColor(tint)
        body.AddVisualShape(marker, chrono.ChFramed(chrono.ChVector3d(x, 0, 0)))

    axis = chrono.ChVisualShapeCylinder(0.018, 0.22)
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
    marker = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.030, 0.30, 1000, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(point)
    marker.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.09))
    system.AddBody(marker)
    return marker


def make_control_indicator(system: chrono.ChSystemNSC, point: chrono.ChVector3d) -> chrono.ChBody:
    indicator = chrono.ChBody()
    indicator.SetName("D-control torque indicator")
    indicator.SetFixed(True)
    indicator.EnableCollision(False)

    hub = chrono.ChVisualShapeCylinder(0.040, 0.32)
    hub.SetColor(color(0.92, 0.22, 0.12))
    indicator.AddVisualShape(hub, chrono.ChFramed(point + chrono.ChVector3d(0, 0, 0.04), chrono.QUNIT))

    arrow = chrono.ChVisualShapeBox(0.18, 0.026, 0.026)
    arrow.SetColor(color(0.92, 0.22, 0.12))
    indicator.AddVisualShape(arrow, chrono.ChFramed(point + chrono.ChVector3d(0.12, 0.08, 0.16), chrono.QuatFromAngleZ(0.45)))

    system.AddBody(indicator)
    return indicator


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, GRAVITY, 0))

    points = source_points()
    p0, p1, p2, p3 = points
    ground = make_ground(system, points)
    link1 = make_link(system, "D-controlled crank", p0, p1, L1, color(0.92, 0.22, 0.12))
    link2 = make_link(system, "D-controlled coupler", p1, p2, L2, color(0.12, 0.42, 0.85))
    link3 = make_link(system, "D-controlled rocker", p2, p3, L3, color(0.10, 0.62, 0.28))

    base_joint = add_revolute(system, "base revolute with Rz torque", link1, ground, p0)
    base_joint.ForceRz().SetActive(True)
    joints = [
        base_joint,
        add_revolute(system, "crank-coupler revolute", link2, link1, p1),
        add_revolute(system, "coupler-rocker revolute", link3, link2, p2),
        add_revolute(system, "right closing revolute", link3, ground, p3),
    ]

    for index, point in enumerate(points):
        make_axis_marker(system, f"visible D-controlled pin axis {index + 1}", point)
    make_control_indicator(system, p0)

    items = {"ground": ground, "links": (link1, link2, link3), "joints": joints, "base_joint": base_joint, "points": points, "last_torque": 0.0}
    update_joint_control(items)
    return system, items


def update_joint_control(items: dict) -> float:
    link1 = items["links"][0]
    omega_z = link1.GetAngVelParent().z
    torque_z = D_CONTROL * (TARGET_OMEGA_Z - omega_z)
    items["base_joint"].ForceRz().SetActuatorForceTorque(torque_z)
    items["last_torque"] = torque_z
    return torque_z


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
    speeds = [body.GetPosDt().Length() for body in items["links"]]
    omega_z = link1.GetAngVelParent().z
    return {
        "omega_z": omega_z,
        "omega_error": TARGET_OMEGA_Z - omega_z,
        "control_torque": items["last_torque"],
        "coupler_mid": link2.GetPos(),
        "joint_gaps": gaps,
        "loop_error": gaps[-1],
        "speeds": speeds,
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_gap = 0.0
    max_speed = 0.0
    max_torque = 0.0
    while system.GetChTime() < duration:
        update_joint_control(items)
        state = diagnostics(system, items)
        max_gap = max(max_gap, max(state["joint_gaps"]))
        max_speed = max(max_speed, max(state["speeds"]))
        max_torque = max(max_torque, abs(state["control_torque"]))
        system.DoStepDynamics(step)
    update_joint_control(items)
    state = diagnostics(system, items)
    state["max_joint_gap"] = max(max_gap, max(state["joint_gaps"]))
    state["max_speed"] = max(max_speed, max(state["speeds"]))
    state["max_abs_torque"] = max(max_torque, abs(state["control_torque"]))
    return system, items, state


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def list_text(values: list[float]) -> str:
    return "[" + ",".join(f"{value:+.6f}" for value in values) + "]"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"omega_z={state['omega_z']:+.8f} "
        f"target_omega={TARGET_OMEGA_Z:+.4f} "
        f"omega_error={state['omega_error']:+.8f} "
        f"control_torque={state['control_torque']:+.8f} "
        f"max_abs_torque={state['max_abs_torque']:+.8f} "
        f"coupler_mid={vector_text(state['coupler_mid'])} "
        f"joint_gaps={list_text(state['joint_gaps'])} "
        f"loop_error={state['loop_error']:.3e} "
        f"max_joint_gap={state['max_joint_gap']:.3e} "
        f"speeds={list_text(state['speeds'])} "
        f"max_speed={state['max_speed']:+.8f} "
        f"d_gain={D_CONTROL:+.3f} bodies={state['bodies']} visible_bodies={state['bodies']} "
        f"links={state['links']} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono D-controlled four-bar kinematic tree")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.50, -2.35, 2.10), chrono.ChVector3d(0.50, 0.0, 0.0))
    vis.AddTypicalLights()

    max_gap = 0.0
    max_speed = 0.0
    max_torque = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_joint_control(items)
        state = diagnostics(system, items)
        max_gap = max(max_gap, max(state["joint_gaps"]))
        max_speed = max(max_speed, max(state["speeds"]))
        max_torque = max(max_torque, abs(state["control_torque"]))
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            state = diagnostics(system, items)
            state["max_joint_gap"] = max_gap
            state["max_speed"] = max_speed
            state["max_abs_torque"] = max_torque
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

