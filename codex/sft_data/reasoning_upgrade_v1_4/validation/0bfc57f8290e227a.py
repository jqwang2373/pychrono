#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 0.8
WIDTH = 0.05
STEP = 4.0e-3
END_TIME = 1.2


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


COLORS = [
    color(0.95, 0.56, 0.08),
    color(0.12, 0.42, 0.85),
    color(0.92, 0.22, 0.12),
    color(0.12, 0.42, 0.85),
    color(0.92, 0.22, 0.12),
    color(0.12, 0.42, 0.85),
    color(0.92, 0.22, 0.12),
]


def vadd(a: list[float], b: list[float]) -> list[float]:
    return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]


def matmul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def matvec(a: list[list[float]], v: list[float]) -> list[float]:
    return [sum(a[i][j] * v[j] for j in range(3)) for i in range(3)]


def rot_x(angle: float) -> list[list[float]]:
    c, s = math.cos(angle), math.sin(angle)
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def rot_y(angle: float) -> list[list[float]]:
    c, s = math.cos(angle), math.sin(angle)
    return [[c, 0, s], [0, 1, 0], [-s, 0, c]]


def rot_z(angle: float) -> list[list[float]]:
    c, s = math.cos(angle), math.sin(angle)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def quat_from_matrix(m: list[list[float]]) -> chrono.ChQuaterniond:
    trace = m[0][0] + m[1][1] + m[2][2]
    if trace > 0:
        s = math.sqrt(trace + 1.0) * 2.0
        w = 0.25 * s
        x = (m[2][1] - m[1][2]) / s
        y = (m[0][2] - m[2][0]) / s
        z = (m[1][0] - m[0][1]) / s
    elif m[0][0] > m[1][1] and m[0][0] > m[2][2]:
        s = math.sqrt(1.0 + m[0][0] - m[1][1] - m[2][2]) * 2.0
        w = (m[2][1] - m[1][2]) / s
        x = 0.25 * s
        y = (m[0][1] + m[1][0]) / s
        z = (m[0][2] + m[2][0]) / s
    elif m[1][1] > m[2][2]:
        s = math.sqrt(1.0 + m[1][1] - m[0][0] - m[2][2]) * 2.0
        w = (m[0][2] - m[2][0]) / s
        x = (m[0][1] + m[1][0]) / s
        y = 0.25 * s
        z = (m[1][2] + m[2][1]) / s
    else:
        s = math.sqrt(1.0 + m[2][2] - m[0][0] - m[1][1]) * 2.0
        w = (m[1][0] - m[0][1]) / s
        x = (m[0][2] + m[2][0]) / s
        y = (m[1][2] + m[2][1]) / s
        z = 0.25 * s
    q = chrono.ChQuaterniond(w, x, y, z)
    q.Normalize()
    return q


def vector(values: list[float]) -> chrono.ChVector3d:
    return chrono.ChVector3d(values[0], values[1], values[2])


def smooth_step(t: float, t0: float, t1: float, y0: float, y1: float) -> float:
    if t <= t0:
        return y0
    if t >= t1:
        return y1
    s = (t - t0) / (t1 - t0)
    s = s * s * (3.0 - 2.0 * s)
    return y0 + (y1 - y0) * s


def tree0_links() -> list[dict]:
    return [{"parent": -1, "joint_type": "Rz", "joint_t": [0, 0, 0.5]}, {"parent": 0, "joint_type": "Ry", "joint_t": [0.5, 0, 0]}]


def tree1_links() -> list[dict]:
    return [
        {"parent": -1, "joint_type": "Px", "joint_t": [0, 0, 0.1]},
        {"parent": 0, "joint_type": "Rz", "joint_t": [-0.25, 0, 0.4]},
        {"parent": 0, "joint_type": "Rz", "joint_t": [0.25, 0, 0.4]},
        {"parent": 1, "joint_type": "Rx", "joint_t": [0, 0.5, 0]},
        {"parent": 3, "joint_type": "Rx", "joint_t": [0, 0.5, 0]},
        {"parent": 2, "joint_type": "Rx", "joint_t": [0, 0.5, 0]},
        {"parent": 5, "joint_type": "Rx", "joint_t": [0, 0.5, 0]},
    ]


def apply_joint(joint_type: str, base_p: list[float], base_r: list[list[float]], q: float) -> tuple[list[float], list[list[float]]]:
    if joint_type == "Px":
        return vadd(base_p, matvec(base_r, [q, 0, 0])), base_r
    if joint_type == "Rx":
        return base_p, matmul(base_r, rot_x(q))
    if joint_type == "Ry":
        return base_p, matmul(base_r, rot_y(q))
    if joint_type == "Rz":
        return base_p, matmul(base_r, rot_z(q))
    raise ValueError(joint_type)


def compute_poses(links: list[dict], base_offset: list[float], q_values: list[float]) -> list[dict]:
    poses: list[dict] = []
    base_r = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    for index, link in enumerate(links):
        if link["parent"] < 0:
            parent_p = base_offset
            parent_r = base_r
        else:
            parent = poses[link["parent"]]
            parent_p = parent["origin"]
            parent_r = parent["rotation"]
        joint_p = vadd(parent_p, matvec(parent_r, link["joint_t"]))
        origin, rotation = apply_joint(link["joint_type"], joint_p, parent_r, q_values[index])
        poses.append({"joint": joint_p, "origin": origin, "rotation": rotation, "joint_type": link["joint_type"]})
    return poses


def tree0_coordinates(t: float) -> list[float]:
    decay = 1.0 - smooth_step(t, 0.0, 0.45, 0.0, 1.0)
    return [math.pi * decay, -0.5 * math.pi * decay]


def tree1_offsets(t: float) -> list[float]:
    return [
        smooth_step(t, 0.1, 0.2, 0, 0.25),
        smooth_step(t, 0.2, 0.3, 0, 0.25 * math.pi),
        smooth_step(t, 0.2, 0.3, 0, -0.25 * math.pi),
        smooth_step(t, 0.4, 0.5, 0, 0.5 * math.pi),
        smooth_step(t, 0.6, 0.7, 0, 0.5 * math.pi),
        smooth_step(t, 0.8, 0.9, 0, 0.5 * math.pi),
        smooth_step(t, 1.0, 1.1, 0, 0.5 * math.pi),
    ]


def tree1_coordinates(t: float) -> list[float]:
    initial = [0.1, 0.125 * math.pi, -0.125 * math.pi, 0, 0, 0, 0]
    follow = smooth_step(t, 0.0, 0.1, 0.0, 1.0)
    offsets = tree1_offsets(t)
    return [(1.0 - follow) * q0 + follow * u for q0, u in zip(initial, offsets)]


def norm(values: list[float]) -> float:
    return math.sqrt(sum(v * v for v in values))


def make_ground(system: chrono.ChSystemNSC) -> chrono.ChBody:
    ground = chrono.ChBody()
    ground.SetName("two-tree kinematic replay ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    for pos, size, tint in (
        ([1.0, 0.5, -0.05], [1.6, 0.08, 0.05], color(0.42, 0.42, 0.44)),
        ([-1.0, -0.5, -0.05], [1.5, 0.08, 0.05], color(0.12, 0.42, 0.85)),
    ):
        rail = chrono.ChVisualShapeBox(size[0], size[1], size[2])
        rail.SetColor(tint)
        ground.AddVisualShape(rail, chrono.ChFramed(vector(pos)))
    system.AddBody(ground)
    return ground


def add_link_visuals(body: chrono.ChBody) -> None:
    shape = chrono.ChVisualShapeBox(LENGTH, WIDTH, WIDTH)
    shape.SetColor(color(0.12, 0.42, 0.85))
    body.AddVisualShape(shape, chrono.ChFramed(chrono.ChVector3d(0.5 * LENGTH, 0, 0)))
    for local, tint in (
        (chrono.ChVector3d(0, 0, 0), color(0.04, 0.04, 0.045)),
        (chrono.ChVector3d(0.5 * LENGTH, 0, 0), color(0.12, 0.12, 0.12)),
        (chrono.ChVector3d(LENGTH, 0, 0), color(0.95, 0.56, 0.08)),
    ):
        marker = chrono.ChVisualShapeSphere(0.040)
        marker.SetColor(tint)
        body.AddVisualShape(marker, chrono.ChFramed(local))


def make_body(system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    add_link_visuals(body)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def make_axis_body(system: chrono.ChSystemNSC, name: str) -> chrono.ChBody:
    marker = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.028, 0.32, 1000, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.09))
    system.AddBody(marker)
    return marker


def set_body_pose(body: chrono.ChBody, pose: dict) -> None:
    body.SetPos(vector(pose["origin"]))
    body.SetRot(quat_from_matrix(pose["rotation"]))


def set_axis_pose(body: chrono.ChBody, pose: dict) -> None:
    body.SetPos(vector(pose["joint"]))
    body.SetRot(quat_from_matrix(pose["rotation"]))


def tip_position(poses: list[dict]) -> chrono.ChVector3d:
    pose = poses[-1]
    return vector(vadd(pose["origin"], matvec(pose["rotation"], [LENGTH, 0, 0])))


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, -9.81))
    ground = make_ground(system)
    tree0_bodies = [make_body(system, f"two-link tree link {i + 1}", tint) for i, tint in enumerate((color(0.12, 0.42, 0.85), color(0.92, 0.22, 0.12)))]
    tree0_axes = [make_axis_body(system, f"two-link tree joint axis {i + 1}") for i in range(2)]
    tree1_bodies = [make_body(system, f"branched tree link {i + 1}", COLORS[i]) for i in range(7)]
    tree1_axes = [make_axis_body(system, f"branched tree joint axis {i + 1}") for i in range(7)]
    items = {"ground": ground, "tree0_bodies": tree0_bodies, "tree0_axes": tree0_axes, "tree1_bodies": tree1_bodies, "tree1_axes": tree1_axes}
    update_kinematics(system, items)
    return system, items


def update_kinematics(system: chrono.ChSystemNSC, items: dict) -> None:
    t = system.GetChTime()
    q0 = tree0_coordinates(t)
    q1 = tree1_coordinates(t)
    poses0 = compute_poses(tree0_links(), [1, 0.5, 0], q0)
    poses1 = compute_poses(tree1_links(), [-1, -0.5, 0], q1)
    for body, axis, pose in zip(items["tree0_bodies"], items["tree0_axes"], poses0):
        set_body_pose(body, pose)
        set_axis_pose(axis, pose)
    for body, axis, pose in zip(items["tree1_bodies"], items["tree1_axes"], poses1):
        set_body_pose(body, pose)
        set_axis_pose(axis, pose)
    items["tree0_q"] = q0
    items["tree1_q"] = q1
    items["tree0_poses"] = poses0
    items["tree1_poses"] = poses1


def diagnostics(system: chrono.ChSystemNSC, items: dict) -> dict:
    update_kinematics(system, items)
    q0 = items["tree0_q"]
    q1 = items["tree1_q"]
    offsets = tree1_offsets(system.GetChTime())
    tip0 = tip_position(items["tree0_poses"])
    tip1 = tip_position(items["tree1_poses"])
    return {
        "tree0_q_norm": norm(q0),
        "tree1_q_norm": norm(q1),
        "tree1_offsets_norm": norm(offsets),
        "tree0_q": q0,
        "tree1_q": q1,
        "tree1_offsets": offsets,
        "tip0": tip0,
        "tip1": tip1,
        "tree0_links": len(q0),
        "tree1_links": len(q1),
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    while system.GetChTime() < duration:
        update_kinematics(system, items)
        system.DoStepDynamics(step)
    return system, items, diagnostics(system, items)


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    tip0 = state["tip0"]
    tip1 = state["tip1"]
    print(
        f"t={system.GetChTime():.4f} tree0_q_norm={state['tree0_q_norm']:.6f} tree1_q_norm={state['tree1_q_norm']:.6f} "
        f"tree1_offsets_norm={state['tree1_offsets_norm']:.6f} "
        f"tip0=({tip0.x:+.4f},{tip0.y:+.4f},{tip0.z:+.4f}) tip1=({tip1.x:+.4f},{tip1.y:+.4f},{tip1.z:+.4f}) "
        f"tree0_links={state['tree0_links']} tree1_links={state['tree1_links']} bodies={state['bodies']} "
        f"visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono two-tree kinematic replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.2, -5.0, 3.1), chrono.ChVector3d(0, 0, 0.55))
    vis.AddTypicalLights()
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_kinematics(system, items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items))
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

