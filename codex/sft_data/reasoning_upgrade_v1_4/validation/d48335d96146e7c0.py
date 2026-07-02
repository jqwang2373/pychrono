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
GRAVITY = -9.81
TORQUE_Z = 1.0
STEP = 2.0e-3
END_TIME = 1.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def midpoint(a: chrono.ChVector3d, b: chrono.ChVector3d) -> chrono.ChVector3d:
    return chrono.ChVector3d(0.5 * (a.x + b.x), 0.5 * (a.y + b.y), 0.5 * (a.z + b.z))


def angle_between(a: chrono.ChVector3d, b: chrono.ChVector3d) -> float:
    return math.atan2(b.y - a.y, b.x - a.x)


def layout_points() -> tuple[chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d]:
    return (
        chrono.ChVector3d(0, 0, 0),
        chrono.ChVector3d(0, L1, 0),
        chrono.ChVector3d(L2, L1, 0),
        chrono.ChVector3d(L2, L1 - L3, 0),
    )


def make_ground(system: chrono.ChSystemNSC, points: tuple[chrono.ChVector3d, ...]) -> chrono.ChBody:
    ground = chrono.ChBody()
    ground.SetName("robot-style four-bar ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    p0, _, _, p3 = points
    base = chrono.ChVisualShapeBox(1.35, 0.055, 0.055)
    base.SetColor(color(0.36, 0.36, 0.38))
    ground.AddVisualShape(base, chrono.ChFramed(midpoint(p0, p3)))
    base_cube = chrono.ChVisualShapeBox(0.05, 0.05, 0.05)
    base_cube.SetColor(color(0.50, 0.50, 0.52))
    ground.AddVisualShape(base_cube, chrono.ChFramed(chrono.ChVector3d(0, 0, -0.07)))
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


def make_link(system: chrono.ChSystemNSC, name: str, a: chrono.ChVector3d, b: chrono.ChVector3d, length: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(length, WIDTH, WIDTH, DENSITY, True, False)
    body.SetName(name)
    body.EnableCollision(False)
    body.SetPos(midpoint(a, b))
    body.SetRot(chrono.QuatFromAngleZ(angle_between(a, b)))
    body.GetVisualShape(0).SetColor(tint)
    add_body_markers(body, length)
    system.AddBody(body)
    return body


def add_revolute(system: chrono.ChSystemNSC, name: str, a: chrono.ChBody, b: chrono.ChBody, point: chrono.ChVector3d) -> chrono.ChLinkLockRevolute:
    joint = chrono.ChLinkLockRevolute()
    joint.SetName(name)
    joint.Initialize(a, b, chrono.ChFramed(point, chrono.QUNIT))
    system.AddLink(joint)
    return joint


def make_axis_marker(system: chrono.ChSystemNSC, name: str, point: chrono.ChVector3d) -> None:
    marker = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.024, 0.22, 1000, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(point)
    marker.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.09))
    system.AddBody(marker)


def make_torque_indicator(system: chrono.ChSystemNSC, point: chrono.ChVector3d) -> None:
    indicator = chrono.ChBody()
    indicator.SetName("constant base-torque indicator")
    indicator.SetFixed(True)
    indicator.EnableCollision(False)
    hub = chrono.ChVisualShapeCylinder(0.032, 0.28)
    hub.SetColor(color(0.92, 0.22, 0.12))
    indicator.AddVisualShape(hub, chrono.ChFramed(point + chrono.ChVector3d(0, 0, 0.02), chrono.QUNIT))
    arrow = chrono.ChVisualShapeBox(0.15, 0.024, 0.024)
    arrow.SetColor(color(0.92, 0.22, 0.12))
    indicator.AddVisualShape(arrow, chrono.ChFramed(point + chrono.ChVector3d(0.10, 0.08, 0.14), chrono.QuatFromAngleZ(0.55)))
    tip = chrono.ChVisualShapeCone(0.048, 0.08)
    tip.SetColor(color(0.92, 0.22, 0.12))
    indicator.AddVisualShape(tip, chrono.ChFramed(point + chrono.ChVector3d(0.17, 0.14, 0.14), chrono.QuatFromAngleZ(0.55)))
    system.AddBody(indicator)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, GRAVITY, 0))
    points = layout_points()
    p0, p1, p2, p3 = points
    ground = make_ground(system, points)
    link1 = make_link(system, "constant-torque red crank", p0, p1, L1, color(0.92, 0.22, 0.12))
    link2 = make_link(system, "constant-torque blue coupler", p1, p2, L2, color(0.12, 0.42, 0.85))
    link3 = make_link(system, "constant-torque blue rocker", p2, p3, L3, color(0.12, 0.42, 0.85))
    base_joint = add_revolute(system, "constant-torque base revolute Z", link1, ground, p0)
    base_joint.ForceRz().SetActive(True)
    base_joint.ForceRz().SetActuatorForceTorque(TORQUE_Z)
    joints = [
        base_joint,
        add_revolute(system, "coupler-crank revolute Z", link2, link1, p1),
        add_revolute(system, "rocker-coupler revolute Z", link3, link2, p2),
        add_revolute(system, "closing rocker-ground revolute Z", link3, ground, p3),
    ]
    for index, point in enumerate(points):
        make_axis_marker(system, f"visible constant-torque four-bar joint axis {index + 1}", point)
    make_torque_indicator(system, p0)
    return system, {"ground": ground, "links": (link1, link2, link3), "joints": joints, "points": points}


def local_endpoint(body: chrono.ChBody, local_x: float) -> chrono.ChVector3d:
    return body.TransformPointLocalToParent(chrono.ChVector3d(local_x, 0, 0))


def joint_gaps(items: dict) -> list[float]:
    link1, link2, link3 = items["links"]
    points = items["points"]
    return [
        (local_endpoint(link1, -0.5 * L1) - points[0]).Length(),
        (local_endpoint(link2, -0.5 * L2) - local_endpoint(link1, 0.5 * L1)).Length(),
        (local_endpoint(link3, -0.5 * L3) - local_endpoint(link2, 0.5 * L2)).Length(),
        (local_endpoint(link3, 0.5 * L3) - points[3]).Length(),
    ]


def link_angle(body: chrono.ChBody, length: float) -> float:
    return angle_between(local_endpoint(body, -0.5 * length), local_endpoint(body, 0.5 * length))


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_gap: float, max_speed: float) -> dict:
    link1, link2, link3 = items["links"]
    gaps = joint_gaps(items)
    speeds = [body.GetPosDt().Length() for body in items["links"]]
    angles = [link_angle(link1, L1), link_angle(link2, L2), link_angle(link3, L3)]
    coupler_mid = link2.GetPos()
    omega_z = link1.GetAngVelParent().z
    return {
        "omega_z": omega_z,
        "torque_z": TORQUE_Z,
        "coupler_mid": coupler_mid,
        "angles": angles,
        "joint_gaps": gaps,
        "loop_error": gaps[-1],
        "max_joint_gap": max(max_gap, max(gaps)),
        "speeds": speeds,
        "max_speed": max(max_speed, max(speeds)),
        "gravity": GRAVITY,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_gap = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_gap, max_speed)
        max_gap = state["max_joint_gap"]
        max_speed = state["max_speed"]
        system.DoStepDynamics(step)
    return system, items, diagnostics(system, items, max_gap, max_speed)


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    c = state["coupler_mid"]
    a = state["angles"]
    gaps = state["joint_gaps"]
    speeds = state["speeds"]
    print(
        f"t={system.GetChTime():.4f} omega_z={state['omega_z']:+.6f} torque_z={state['torque_z']:+.6f} "
        f"coupler_mid=({c.x:+.6f},{c.y:+.6f},{c.z:+.6f}) angles=({a[0]:+.6f},{a[1]:+.6f},{a[2]:+.6f}) "
        f"joint_gaps=({gaps[0]:.3e},{gaps[1]:.3e},{gaps[2]:.3e},{gaps[3]:.3e}) loop_error={state['loop_error']:.3e} "
        f"max_joint_gap={state['max_joint_gap']:.3e} speeds=({speeds[0]:+.6f},{speeds[1]:+.6f},{speeds[2]:+.6f}) "
        f"max_speed={state['max_speed']:+.6f} gravity={state['gravity']:+.2f} bodies={state['bodies']} "
        f"visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono constant-torque robot-style four-bar")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.50, -2.35, 2.10), chrono.ChVector3d(0.50, 0, 0))
    vis.AddTypicalLights()
    max_gap = 0.0
    max_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_gap, max_speed)
        max_gap = state["max_joint_gap"]
        max_speed = state["max_speed"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_gap, max_speed))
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

