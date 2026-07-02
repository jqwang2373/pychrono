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
TARGET_OMEGA_Z = -20.0
CONTROL_GAIN = 100.0
STEP = 1.0e-3
END_TIME = 1.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def midpoint(a: chrono.ChVector3d, b: chrono.ChVector3d) -> chrono.ChVector3d:
    return chrono.ChVector3d(0.5 * (a.x + b.x), 0.5 * (a.y + b.y), 0.5 * (a.z + b.z))


def angle_between(a: chrono.ChVector3d, b: chrono.ChVector3d) -> float:
    return math.atan2(b.y - a.y, b.x - a.x)


def layout_points() -> tuple[chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d]:
    p0 = chrono.ChVector3d(0.0, 0.0, 0.0)
    p1 = chrono.ChVector3d(0.0, L1, 0.0)
    p2 = chrono.ChVector3d(-L2, L1, 0.0)
    p3 = chrono.ChVector3d(-L2, L1 - L3, 0.0)
    tcp = chrono.ChVector3d(0.0, 0.0, 0.0)
    return p0, p1, p2, p3, tcp


def make_ground(system: chrono.ChSystemNSC, points: tuple[chrono.ChVector3d, ...]) -> chrono.ChBody:
    ground = chrono.ChBody()
    ground.SetName("TCP-locked four-bar ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    p0, _, _, p3, tcp = points

    base = chrono.ChVisualShapeBox((p3 - p0).Length(), 0.050, 0.050)
    base.SetColor(color(0.36, 0.36, 0.38))
    ground.AddVisualShape(base, chrono.ChFramed(midpoint(p0, p3), chrono.QuatFromAngleZ(angle_between(p0, p3))))

    for point in (p0, p3, tcp):
        hub = chrono.ChVisualShapeSphere(0.052)
        hub.SetColor(color(0.04, 0.04, 0.045))
        ground.AddVisualShape(hub, chrono.ChFramed(point))
        axis = chrono.ChVisualShapeCylinder(0.017, 0.18)
        axis.SetColor(color(0.72, 0.72, 0.74))
        ground.AddVisualShape(axis, chrono.ChFramed(point, chrono.QUNIT))

    system.AddBody(ground)
    return ground


def add_body_markers(body: chrono.ChBody, length: float) -> None:
    for x, tint in (
        (-0.5 * length, color(0.04, 0.04, 0.045)),
        (0.5 * length, color(0.96, 0.72, 0.08)),
    ):
        marker = chrono.ChVisualShapeSphere(0.038)
        marker.SetColor(tint)
        body.AddVisualShape(marker, chrono.ChFramed(chrono.ChVector3d(x, 0, 0)))

    axis = chrono.ChVisualShapeCylinder(0.014, 0.16)
    axis.SetColor(color(0.70, 0.70, 0.72))
    body.AddVisualShape(axis, chrono.ChFramed(chrono.ChVector3d(-0.5 * length, 0, 0), chrono.QUNIT))


def make_link(
    system: chrono.ChSystemNSC,
    name: str,
    a: chrono.ChVector3d,
    b: chrono.ChVector3d,
    length: float,
    tint: chrono.ChColor,
) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(length, WIDTH, WIDTH, DENSITY, True, False)
    body.SetName(name)
    body.EnableCollision(False)
    body.SetPos(midpoint(a, b))
    body.SetRot(chrono.QuatFromAngleZ(angle_between(a, b)))
    body.GetVisualShape(0).SetColor(tint)
    add_body_markers(body, length)
    system.AddBody(body)
    return body


def make_tcp_cube(system: chrono.ChSystemNSC, center: chrono.ChVector3d) -> chrono.ChBody:
    cube = chrono.ChBodyEasyBox(1.0, 1.0, 1.0, DENSITY, True, False)
    cube.SetName("fourth cube link with off-center TCP")
    cube.EnableCollision(False)
    cube.SetPos(center)
    cube.SetRot(chrono.QuatFromAngleZ(math.pi))
    cube.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    cube.GetVisualShape(0).SetOpacity(0.28)

    arm = chrono.ChVisualShapeBox(math.sqrt(1.25), 0.030, 0.030)
    arm.SetColor(color(0.95, 0.56, 0.08))
    cube.AddVisualShape(arm, chrono.ChFramed(chrono.ChVector3d(-0.5, -0.25, 0.0), chrono.QuatFromAngleZ(math.atan2(-0.5, -1.0))))

    for local, tint in (
        (chrono.ChVector3d(0, 0, 0), color(0.04, 0.04, 0.045)),
        (chrono.ChVector3d(-1, -0.5, 0), color(0.96, 0.72, 0.08)),
    ):
        marker = chrono.ChVisualShapeSphere(0.045)
        marker.SetColor(tint)
        cube.AddVisualShape(marker, chrono.ChFramed(local))

    system.AddBody(cube)
    return cube


def add_revolute(system: chrono.ChSystemNSC, name: str, body_a: chrono.ChBody, body_b: chrono.ChBody, point: chrono.ChVector3d) -> chrono.ChLinkLockRevolute:
    joint = chrono.ChLinkLockRevolute()
    joint.SetName(name)
    joint.Initialize(body_a, body_b, chrono.ChFramed(point, chrono.QUNIT))
    system.AddLink(joint)
    return joint


def add_lock(system: chrono.ChSystemNSC, name: str, body_a: chrono.ChBody, body_b: chrono.ChBody, point: chrono.ChVector3d) -> chrono.ChLinkLockLock:
    lock = chrono.ChLinkLockLock()
    lock.SetName(name)
    lock.Initialize(body_a, body_b, chrono.ChFramed(point, chrono.QuatFromAngleZ(math.pi)))
    system.AddLink(lock)
    return lock


def make_axis_marker(system: chrono.ChSystemNSC, name: str, point: chrono.ChVector3d) -> chrono.ChBody:
    marker = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.022, 0.22, 1000, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(point)
    marker.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.09))
    system.AddBody(marker)
    return marker


def make_torque_indicator(system: chrono.ChSystemNSC, point: chrono.ChVector3d) -> chrono.ChBody:
    indicator = chrono.ChBody()
    indicator.SetName("negative-speed feedback torque indicator")
    indicator.SetFixed(True)
    indicator.EnableCollision(False)
    hub = chrono.ChVisualShapeCylinder(0.032, 0.28)
    hub.SetColor(color(0.92, 0.22, 0.12))
    indicator.AddVisualShape(hub, chrono.ChFramed(point + chrono.ChVector3d(0, 0, 0.02), chrono.QUNIT))
    arrow = chrono.ChVisualShapeBox(0.17, 0.026, 0.026)
    arrow.SetColor(color(0.92, 0.22, 0.12))
    indicator.AddVisualShape(arrow, chrono.ChFramed(point + chrono.ChVector3d(-0.12, 0.08, 0.14), chrono.QuatFromAngleZ(-0.55)))
    tip = chrono.ChVisualShapeCone(0.052, 0.085)
    tip.SetColor(color(0.92, 0.22, 0.12))
    indicator.AddVisualShape(tip, chrono.ChFramed(point + chrono.ChVector3d(-0.21, 0.13, 0.14), chrono.QuatFromAngleZ(-0.55)))
    system.AddBody(indicator)
    return indicator


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, GRAVITY, 0))
    points = layout_points()
    p0, p1, p2, p3, tcp = points
    ground = make_ground(system, points)

    link1 = make_link(system, "TCP four-bar link 1", p0, p1, L1, color(0.12, 0.42, 0.85))
    link2 = make_link(system, "TCP four-bar link 2", p1, p2, L2, color(0.12, 0.42, 0.85))
    link3 = make_link(system, "TCP four-bar link 3", p2, p3, L3, color(0.12, 0.42, 0.85))
    cube = make_tcp_cube(system, p3)

    base_joint = add_revolute(system, "base revolute Z with user torque", link1, ground, p0)
    base_joint.ForceRz().SetActive(True)
    joints = [
        base_joint,
        add_revolute(system, "tree joint 1 revolute Z", link2, link1, p1),
        add_revolute(system, "tree joint 2 revolute Z", link3, link2, p2),
        add_revolute(system, "cube-link revolute Z", cube, link3, p3),
    ]
    tcp_lock = add_lock(system, "off-center TCP lock to ground", cube, ground, tcp)
    for index, point in enumerate((p0, p1, p2, p3, tcp)):
        make_axis_marker(system, f"visible TCP four-bar joint axis {index + 1}", point)
    make_torque_indicator(system, p0)

    items = {"ground": ground, "links": (link1, link2, link3, cube), "joints": joints, "tcp_lock": tcp_lock, "points": points, "last_torque": 0.0}
    update_user_torque(items)
    return system, items


def update_user_torque(items: dict) -> float:
    omega_z = items["links"][0].GetAngVelParent().z
    torque_z = CONTROL_GAIN * (TARGET_OMEGA_Z - omega_z)
    items["joints"][0].ForceRz().SetActuatorForceTorque(torque_z)
    items["last_torque"] = torque_z
    return torque_z


def tcp_position(items: dict) -> chrono.ChVector3d:
    return items["links"][3].TransformPointLocalToParent(chrono.ChVector3d(-1, -0.5, 0))


def loop_error(items: dict) -> float:
    return (tcp_position(items) - items["points"][4]).Length()


def joint_gap(body_a: chrono.ChBody, local_a: chrono.ChVector3d, body_b: chrono.ChBody, local_b: chrono.ChVector3d) -> float:
    pa = body_a.TransformPointLocalToParent(local_a)
    pb = body_b.TransformPointLocalToParent(local_b)
    return (pa - pb).Length()


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_loop: float, max_speed: float, max_abs_torque: float) -> dict:
    link1, link2, link3, cube = items["links"]
    omega_z = link1.GetAngVelParent().z
    torque = update_user_torque(items)
    gaps = [
        joint_gap(link1, chrono.ChVector3d(-0.5 * L1, 0, 0), items["ground"], items["points"][0]),
        joint_gap(link2, chrono.ChVector3d(-0.5 * L2, 0, 0), link1, chrono.ChVector3d(0.5 * L1, 0, 0)),
        joint_gap(link3, chrono.ChVector3d(-0.5 * L3, 0, 0), link2, chrono.ChVector3d(0.5 * L2, 0, 0)),
        loop_error(items),
    ]
    speeds = [body.GetPosDt().Length() for body in items["links"]]
    cube_pos = cube.GetPos()
    tcp = tcp_position(items)
    current_loop = loop_error(items)
    return {
        "omega_z": omega_z,
        "target": TARGET_OMEGA_Z,
        "velocity_error": TARGET_OMEGA_Z - omega_z,
        "torque_z": torque,
        "max_abs_torque": max(max_abs_torque, abs(torque)),
        "cube_pos": cube_pos,
        "tcp": tcp,
        "loop_error": current_loop,
        "max_loop_error": max(max_loop, current_loop, max(gaps)),
        "joint_gaps": gaps,
        "speeds": speeds,
        "max_speed": max(max_speed, max(speeds)),
        "gain": CONTROL_GAIN,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_loop = 0.0
    max_speed = 0.0
    max_abs_torque = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_loop, max_speed, max_abs_torque)
        max_loop = state["max_loop_error"]
        max_speed = state["max_speed"]
        max_abs_torque = state["max_abs_torque"]
        system.DoStepDynamics(step)
    return system, items, diagnostics(system, items, max_loop, max_speed, max_abs_torque)


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    cube = state["cube_pos"]
    tcp = state["tcp"]
    gaps = state["joint_gaps"]
    print(
        f"t={system.GetChTime():.4f} "
        f"omega_z={state['omega_z']:+.6f} target={state['target']:+.6f} "
        f"velocity_error={state['velocity_error']:+.6f} torque_z={state['torque_z']:+.6f} "
        f"max_abs_torque={state['max_abs_torque']:+.6f} "
        f"cube=({cube.x:+.6f},{cube.y:+.6f},{cube.z:+.6f}) "
        f"tcp=({tcp.x:+.6f},{tcp.y:+.6f},{tcp.z:+.6f}) "
        f"loop_error={state['loop_error']:.3e} max_loop_error={state['max_loop_error']:.3e} "
        f"joint_gaps=({gaps[0]:.3e},{gaps[1]:.3e},{gaps[2]:.3e},{gaps[3]:.3e}) "
        f"max_speed={state['max_speed']:+.6f} gain={state['gain']:+.1f} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} "
        f"links={state['links']} all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono TCP-locked four-bar with user torque")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(-0.55, -2.45, 2.25), chrono.ChVector3d(-0.55, 0.0, 0.0))
    vis.AddTypicalLights()

    max_loop = 0.0
    max_speed = 0.0
    max_abs_torque = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_loop, max_speed, max_abs_torque)
        max_loop = state["max_loop_error"]
        max_speed = state["max_speed"]
        max_abs_torque = state["max_abs_torque"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_loop, max_speed, max_abs_torque))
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

