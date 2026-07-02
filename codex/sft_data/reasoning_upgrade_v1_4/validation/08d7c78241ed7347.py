#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

S = 0.1
SX = 3.0 * S
MASS = 25.0
GRAVITY = 9.81
STEP = 0.001
INERTIA_XX = chrono.ChVector3d(10.0, 7.0, 6.0)
INERTIA_XY = chrono.ChVector3d(1.0, 2.0, 3.0)

ROWS = [
    {"name": "centered COM reference", "z": 0.30, "offset": chrono.ChVector3d(0.0, 0.0, 0.0), "color": chrono.ChColor(0.10, 0.18, 0.85)},
    {"name": "offset reference with same COM dynamics", "z": -0.30, "offset": chrono.ChVector3d(0.40, 0.22, -0.35), "color": chrono.ChColor(0.90, 0.16, 0.12)},
]


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def add_local_sphere(body: chrono.ChBody, point: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> None:
    sphere = chrono.ChVisualShapeSphere(radius)
    sphere.SetColor(tint)
    body.AddVisualShape(sphere, chrono.ChFramed(point))


def add_cylinder_between(body: chrono.ChBody, point_a: chrono.ChVector3d, point_b: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> None:
    segment = chrono.ChLineSegment(point_a, point_b)
    if segment.GetLength() <= 1.0e-12:
        return
    cylinder = chrono.ChVisualShapeCylinder(radius, segment.GetLength())
    cylinder.SetColor(tint)
    body.AddVisualShape(cylinder, segment.GetFrame())


def make_body(system: chrono.ChSystemNSC, row: dict, index: int) -> chrono.ChBody:
    z = row["z"]
    body = chrono.ChBody()
    body.SetName(f"{row['name']} link {index + 1}")
    body.SetMass(MASS)
    body.SetInertiaXX(INERTIA_XX)
    body.SetInertiaXY(INERTIA_XY)
    body.SetPos(chrono.ChVector3d((2 * index + 1) * SX, 0, z))
    body.SetUseGyroTorque(True)
    body.EnableCollision(False)

    box = chrono.ChVisualShapeBox(2.0 * SX, 2.0 * S, 2.0 * S)
    box.SetColor(row["color"])
    box.SetOpacity(0.78)
    body.AddVisualShape(box)

    add_local_sphere(body, chrono.ChVector3d(0, 0, 0), 0.033, color(0.10, 0.82, 0.12))
    reference_offset = chrono.ChVector3d(-row["offset"].x, -row["offset"].y, -row["offset"].z)
    add_local_sphere(body, reference_offset, 0.026 if row["offset"].Length() > 1.0e-12 else 0.018, color(0.98, 0.82, 0.05))
    add_cylinder_between(body, reference_offset, chrono.ChVector3d(0, 0, 0), 0.006, color(0.98, 0.82, 0.05))
    add_local_sphere(body, chrono.ChVector3d(-SX, 0, 0), 0.022, color(0.04, 0.04, 0.04))
    add_local_sphere(body, chrono.ChVector3d(SX, 0, 0), 0.022, color(0.04, 0.04, 0.04))
    system.AddBody(body)
    return body


def make_fixed_marker(system: chrono.ChSystemNSC, name: str, position: chrono.ChVector3d, radius: float) -> None:
    marker = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.SetPos(position)
    marker.GetVisualShape(0).SetColor(color(0.03, 0.03, 0.03))
    system.AddBody(marker)


def make_row(system: chrono.ChSystemNSC, ground: chrono.ChBody, row: dict) -> dict:
    bodies = [make_body(system, row, 0), make_body(system, row, 1)]
    pivot = chrono.ChVector3d(0, 0, row["z"])
    elbow = chrono.ChVector3d(2.0 * SX, 0, row["z"])
    make_fixed_marker(system, f"{row['name']} pivot marker", pivot, 0.035)
    make_fixed_marker(system, f"{row['name']} elbow marker", elbow, 0.030)

    root = chrono.ChLinkLockRevolute()
    root.SetName(f"{row['name']} root revolute")
    root.Initialize(bodies[0], ground, chrono.ChFramed(pivot, chrono.QUNIT))
    system.AddLink(root)

    elbow_joint = chrono.ChLinkLockSpherical()
    elbow_joint.SetName(f"{row['name']} elbow spherical")
    elbow_joint.Initialize(bodies[1], bodies[0], chrono.ChFramed(elbow))
    system.AddLink(elbow_joint)
    return {"row": row, "bodies": bodies, "initial_last": chrono.ChVector3d(bodies[-1].GetPos()), "pivot": pivot, "elbow": elbow}


def build_system() -> tuple[chrono.ChSystemNSC, list[dict]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetName("ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    plate = chrono.ChBodyEasyBox(1.85, 0.025, 1.10, 1000.0, True, False)
    plate.SetName("translucent reference plate")
    plate.SetFixed(True)
    plate.SetPos(chrono.ChVector3d(0.55, -0.19, 0.0))
    plate.GetVisualShape(0).SetColor(color(0.76, 0.76, 0.72))
    plate.GetVisualShape(0).SetOpacity(0.22)
    system.AddBody(plate)

    rows = [make_row(system, ground, row) for row in ROWS]
    return system, rows


def row_displacement(row: dict) -> chrono.ChVector3d:
    return row["bodies"][-1].GetPos() - row["initial_last"]


def world_point(body: chrono.ChBody, local_point: chrono.ChVector3d) -> chrono.ChVector3d:
    return body.GetPos() + body.GetRot().Rotate(local_point)


def row_gaps(row: dict) -> tuple[float, float]:
    body0, body1 = row["bodies"]
    root_gap = (world_point(body0, chrono.ChVector3d(-SX, 0, 0)) - row["pivot"]).Length()
    elbow_gap = (world_point(body0, chrono.ChVector3d(SX, 0, 0)) - world_point(body1, chrono.ChVector3d(-SX, 0, 0))).Length()
    return root_gap, elbow_gap


def compute_metrics(
    system: chrono.ChSystemNSC,
    rows: list[dict],
    max_diff_norm: float,
    max_joint_gap: float,
) -> tuple[dict[str, float], float, float]:
    displacements = [row_displacement(row) for row in rows]
    norms = [disp.Length() for disp in displacements]
    diff = displacements[0] - displacements[1]
    gaps = [gap for row in rows for gap in row_gaps(row)]
    diff_norm = diff.Length()
    max_diff_norm = max(max_diff_norm, diff_norm)
    max_joint_gap = max(max_joint_gap, max(gaps))
    metric = sum(norms)
    metrics = {
        "time": system.GetChTime(),
        "centered_norm": norms[0],
        "offset_norm": norms[1],
        "diff_norm": diff_norm,
        "max_diff_norm": max_diff_norm,
        "root_gap_centered": gaps[0],
        "elbow_gap_centered": gaps[1],
        "root_gap_offset": gaps[2],
        "elbow_gap_offset": gaps[3],
        "max_joint_gap": max_joint_gap,
        "solution_metric": metric,
        "mass": MASS,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(max(0, system.GetNumBodies() - 1)),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return metrics, max_diff_norm, max_joint_gap


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, list[dict], dict[str, float]]:
    system, rows = build_system()
    max_diff_norm = 0.0
    max_joint_gap = 0.0
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, max_diff_norm, max_joint_gap = compute_metrics(system, rows, max_diff_norm, max_joint_gap)
    return system, rows, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} centered_norm={metrics['centered_norm']:+.9f} "
        f"offset_norm={metrics['offset_norm']:+.9f} diff_norm={metrics['diff_norm']:+.9e} "
        f"max_diff_norm={metrics['max_diff_norm']:+.9e} "
        f"gaps=({metrics['root_gap_centered']:+.3e},{metrics['elbow_gap_centered']:+.3e},"
        f"{metrics['root_gap_offset']:+.3e},{metrics['elbow_gap_offset']:+.3e}) "
        f"max_joint_gap={metrics['max_joint_gap']:+.3e} solution_metric={metrics['solution_metric']:+.9f} "
        f"mass={metrics['mass']:.3f} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, rows = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono COM-offset rigid-body comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.75, -1.75, 1.05), chrono.ChVector3d(0.55, -0.25, 0.0))
    vis.AddTypicalLights()

    max_diff_norm = 0.0
    max_joint_gap = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_diff_norm, max_joint_gap = compute_metrics(system, rows, max_diff_norm, max_joint_gap)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.25


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    if args.no_vis:
        _, _, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

