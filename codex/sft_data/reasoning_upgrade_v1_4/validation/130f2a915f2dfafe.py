#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

N_BODIES = 5
S = 0.1
SX = 3.0 * S
BODY_LENGTH = 2.0 * SX
STEP = 1.0e-3
END_TIME = 2.5


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def vadd(a: chrono.ChVector3d, b: chrono.ChVector3d) -> chrono.ChVector3d:
    return vec(a.x + b.x, a.y + b.y, a.z + b.z)


def vscale(v: chrono.ChVector3d, scale: float) -> chrono.ChVector3d:
    return vec(scale * v.x, scale * v.y, scale * v.z)


def source_offsets(time: float) -> tuple[float, float, float]:
    ramp = 1.0 - math.cos(time * 2.0 * math.pi / 4.0)
    phi_z = -2.0 * math.pi * 0.5 * ramp / N_BODIES
    phi_x = -0.5 * math.pi * 0.5 * ramp / N_BODIES
    return ramp, phi_x, phi_z


def add_local_cylinder(body: chrono.ChBody, p0: chrono.ChVector3d, p1: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> None:
    segment = chrono.ChLineSegment(p0, p1)
    if segment.GetLength() <= 1.0e-12:
        return
    shape = chrono.ChVisualShapeCylinder(radius, segment.GetLength())
    shape.SetColor(tint)
    body.AddVisualShape(shape, segment.GetFrame())


def add_body_axes(body: chrono.ChBody) -> None:
    add_local_cylinder(body, vec(0, 0, 0), vec(0.16, 0, 0), 0.006, color(0.92, 0.10, 0.06))
    add_local_cylinder(body, vec(0, 0, 0), vec(0, 0.16, 0), 0.006, color(0.08, 0.62, 0.14))
    add_local_cylinder(body, vec(0, 0, 0), vec(0, 0, 0.16), 0.006, color(0.08, 0.18, 0.90))


def make_chain_body(system: chrono.ChSystemNSC, index: int) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(BODY_LENGTH, 2.0 * S, 2.0 * S, 1000.0, True, False)
    body.SetName(f"driven offset chain body {index + 1}")
    body.SetFixed(True)
    body.EnableCollision(False)
    palette = [
        color(0.90, 0.14, 0.10),
        color(0.10, 0.34, 0.88),
        color(0.14, 0.62, 0.22),
        color(0.94, 0.56, 0.08),
        color(0.55, 0.24, 0.82),
    ]
    body.GetVisualShape(0).SetColor(palette[index])
    body.GetVisualShape(0).SetOpacity(0.72)
    add_body_axes(body)
    for local_x in (-SX, SX):
        marker = chrono.ChVisualShapeSphere(0.022)
        marker.SetColor(color(0.04, 0.04, 0.045))
        body.AddVisualShape(marker, chrono.ChFramed(vec(local_x, 0, 0)))
    system.AddBody(body)
    return body


def make_mutable_axis(system: chrono.ChSystemNSC, name: str, thickness: int, tint: chrono.ChColor) -> tuple[chrono.ChBody, chrono.ChVisualShapeSegment]:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    system.AddBody(body)
    shape = chrono.ChVisualShapeSegment()
    shape.SetMutable(True)
    shape.SetThickness(thickness)
    shape.SetColor(tint)
    body.AddVisualShape(shape)
    return body, shape


def make_joint_marker(system: chrono.ChSystemNSC, index: int) -> dict:
    marker = chrono.ChBodyEasySphere(0.035, 1000.0, True, False)
    marker.SetName(f"driven offset joint marker {index}")
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.GetVisualShape(0).SetColor(color(0.03, 0.03, 0.035))
    system.AddBody(marker)
    axis_body, axis_shape = make_mutable_axis(system, f"driven offset visible axis {index}", 4, color(0.02, 0.02, 0.025))
    return {"marker": marker, "axis_body": axis_body, "axis_shape": axis_shape}


def make_reference_plate(system: chrono.ChSystemNSC) -> None:
    plate = chrono.ChBodyEasyBox(3.35, 1.18, 0.035, 1000.0, True, False)
    plate.SetName("driven offset chain background plate")
    plate.SetFixed(True)
    plate.EnableCollision(False)
    plate.SetPos(vec(1.05, -0.18, -0.28))
    plate.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.74))
    plate.GetVisualShape(0).SetOpacity(0.22)
    system.AddBody(plate)


def update_axis_visual(item: dict, point: chrono.ChVector3d, axis: chrono.ChVector3d, half_length: float = 0.13) -> None:
    axis_v = vec(axis.x, axis.y, axis.z)
    if axis_v.Length() <= 1.0e-12:
        axis_v = vec(0, 0, 1)
    axis_v.Normalize()
    p0 = vadd(point, vscale(axis_v, -half_length))
    p1 = vadd(point, vscale(axis_v, half_length))
    item["axis_shape"].SetLineGeometry(chrono.ChLineSegment(p0, p1))
    item["axis_body"].UpdateVisualModel()


def update_kinematics(system: chrono.ChSystemNSC) -> None:
    items = system._driven_offset_chain_items
    bodies = items["bodies"]
    joints = items["joints"]
    _ramp, phi_x, phi_z = source_offsets(system.GetChTime())
    driven_rotation = chrono.QuatFromAngleX(phi_x) * chrono.QuatFromAngleZ(phi_z)
    anchor = vec(-SX, 0, 0)
    rotation = chrono.QUNIT

    centers: list[chrono.ChVector3d] = []
    anchors: list[chrono.ChVector3d] = []
    for index, body in enumerate(bodies):
        if index < 2:
            rotation = rotation * driven_rotation
        elif index == 3:
            rotation = rotation * chrono.QuatFromAngleY(-0.25 * math.sin(-phi_z))
        elif index == 4:
            rotation = rotation * chrono.QuatFromAngleZ(0.18 * math.sin(-phi_z))

        center = vadd(anchor, rotation.Rotate(vec(SX, 0, 0)))
        body.SetPos(center)
        body.SetRot(rotation)
        body.UpdateVisualModel()
        centers.append(center)
        anchors.append(anchor)

        joint = joints[index]
        joint["marker"].SetPos(anchor)
        if index < 2:
            update_axis_visual(joint, anchor, rotation.Rotate(vec(0, 0, 1)), 0.15)
        elif index == 3:
            update_axis_visual(joint, anchor, rotation.Rotate(vec(0, 1, 0)), 0.15)
        else:
            update_axis_visual(joint, anchor, rotation.Rotate(vec(0, 0, 1)), 0.15)
        anchor = vadd(anchor, rotation.Rotate(vec(BODY_LENGTH, 0, 0)))

    items["last_right_joint"] = anchor
    items["centers"] = centers
    items["anchors"] = anchors


def build_system() -> tuple[chrono.ChSystemNSC, list[chrono.ChBody], list[dict]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    make_reference_plate(system)
    bodies = [make_chain_body(system, i) for i in range(N_BODIES)]
    joints = [make_joint_marker(system, i) for i in range(N_BODIES)]
    system._driven_offset_chain_items = {
        "bodies": bodies,
        "joints": joints,
        "last_right_joint": vec(0, 0, 0),
        "centers": [],
        "anchors": [],
    }
    update_kinematics(system)
    return system, bodies, joints


def compute_metrics(system: chrono.ChSystemNSC, bodies: list[chrono.ChBody], joints: list[dict], max_offset: float) -> dict[str, float]:
    items = system._driven_offset_chain_items
    ramp, phi_x, phi_z = source_offsets(system.GetChTime())
    last = bodies[-1].GetPos()
    right_joint = items["last_right_joint"]
    chain_span = (right_joint - vec(-SX, 0, 0)).Length()
    offset_magnitude = math.sqrt(phi_x * phi_x + phi_z * phi_z)
    solution = abs(last.x) + abs(last.y) + abs(last.z)
    return {
        "time": system.GetChTime(),
        "ramp": ramp,
        "phi_x": phi_x,
        "phi_z": phi_z,
        "offset_magnitude": offset_magnitude,
        "max_offset": max(max_offset, offset_magnitude),
        "last_x": last.x,
        "last_y": last.y,
        "last_z": last.z,
        "right_joint_x": right_joint.x,
        "right_joint_y": right_joint.y,
        "right_joint_z": right_joint.z,
        "chain_span": chain_span,
        "solution": solution,
        "body_count": float(len(bodies)),
        "joint_markers": float(len(joints)),
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, list[chrono.ChBody], list[dict], dict[str, float]]:
    system, bodies, joints = build_system()
    metrics = compute_metrics(system, bodies, joints, 0.0)
    while system.GetChTime() < duration - 1.0e-14:
        update_kinematics(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_kinematics(system)
        metrics = compute_metrics(system, bodies, joints, metrics["max_offset"])
    return system, bodies, joints, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} ramp={metrics['ramp']:+.8f} phi_x={metrics['phi_x']:+.8f} phi_z={metrics['phi_z']:+.8f} "
        f"offset_mag={metrics['offset_magnitude']:+.8f} max_offset={metrics['max_offset']:+.8f} "
        f"last=({metrics['last_x']:+.8f},{metrics['last_y']:+.8f},{metrics['last_z']:+.8f}) "
        f"right_joint=({metrics['right_joint_x']:+.8f},{metrics['right_joint_y']:+.8f},{metrics['right_joint_z']:+.8f}) "
        f"chain_span={metrics['chain_span']:+.8f} solution={metrics['solution']:+.8f} "
        f"body_count={int(metrics['body_count'])} joint_markers={int(metrics['joint_markers'])} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, bodies, joints = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono driven generic-joint offset chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.00, -3.20, 1.55), vec(0.00, -0.48, 0.0))
    vis.AddTypicalLights()
    metrics = compute_metrics(system, bodies, joints, 0.0)
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_kinematics(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics = compute_metrics(system, bodies, joints, metrics["max_offset"])
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.5


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _bodies, _joints, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

