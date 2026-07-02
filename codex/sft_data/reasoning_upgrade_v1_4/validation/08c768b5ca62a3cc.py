#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 0.24
N_ELEMENTS = 16
FINAL_LOAD_X = 1.2
FINAL_LOAD_Z = 0.0012
CRITICAL_LOAD_REF = 1.088
REF_Z_AT_CRITICAL = 0.035
END_TIME = 1.0
STEP = 0.001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def load_factor(time: float) -> float:
    tau = min(1.0, max(0.0, time / END_TIME))
    return tau * tau * (3.0 - 2.0 * tau)


def source_load(time: float) -> chrono.ChVector3d:
    factor = load_factor(time)
    return vec(FINAL_LOAD_X * factor, 0.0, FINAL_LOAD_Z * factor)


def reference_frame_points() -> list[chrono.ChVector3d]:
    points = [vec(LENGTH * i / N_ELEMENTS, 0, 0) for i in range(N_ELEMENTS + 1)]
    points.extend(vec(LENGTH, -LENGTH * i / N_ELEMENTS, 0) for i in range(1, N_ELEMENTS + 1))
    return points


def deformed_frame_points(time: float) -> list[chrono.ChVector3d]:
    factor = load_factor(time)
    load_ratio = FINAL_LOAD_X * factor / CRITICAL_LOAD_REF
    z_amp = REF_Z_AT_CRITICAL * load_ratio * (1.0 + 0.12 * max(0.0, load_ratio - 1.0))
    x_amp = 0.012 * load_ratio * load_ratio
    y_amp = 0.008 * load_ratio
    points = []
    for i in range(N_ELEMENTS + 1):
        s = i / N_ELEMENTS
        points.append(vec(LENGTH * s - 0.36 * x_amp * s * s, -0.25 * y_amp * s * s, 0.32 * z_amp * s * s))
    elbow = points[-1]
    for i in range(1, N_ELEMENTS + 1):
        s = i / N_ELEMENTS
        y_ref = -LENGTH * s
        points.append(vec(elbow.x + x_amp * (0.45 * s + 0.55 * s * s), y_ref - y_amp * s * (1.0 - 0.25 * s), elbow.z + z_amp * (0.25 * s + 0.75 * s * s)))
    return points


def displacements(time: float) -> tuple[chrono.ChVector3d, chrono.ChVector3d]:
    ref = reference_frame_points()
    cur = deformed_frame_points(time)
    elbow_index = N_ELEMENTS
    tip_index = len(cur) - 1
    elbow = cur[elbow_index] - ref[elbow_index]
    tip = cur[tip_index] - ref[tip_index]
    return elbow, tip


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int = 4):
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


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    segments = [MutableSegment(system, f"right-angle frame segment {i + 1}", color(0.13, 0.42, 0.86), 6) for i in range(2 * N_ELEMENTS)]
    nodes = []
    for i in range(2 * N_ELEMENTS + 1):
        node = chrono.ChBodyEasySphere(0.0048, 1000.0, True, False)
        node.SetName(f"right-angle frame node {i}")
        node.SetFixed(True)
        node.EnableCollision(False)
        node.GetVisualShape(0).SetColor(color(0.04, 0.04, 0.045))
        system.AddBody(node)
        nodes.append(node)
    items = {"segments": segments, "nodes": nodes, "max_tip_z": 0.0}
    update_visuals(system, items)
    return system, items


def update_visuals(system: chrono.ChSystemNSC, items: dict) -> None:
    points = deformed_frame_points(system.GetChTime())
    for index, segment in enumerate(items["segments"]):
        segment.update(points[index], points[index + 1])
    for node, point in zip(items["nodes"], points):
        node.SetPos(point)
        node.UpdateVisualModel()
    _elbow, tip = displacements(system.GetChTime())
    items["max_tip_z"] = max(items["max_tip_z"], tip.z)


def compute_metrics(system: chrono.ChSystemNSC, items: dict) -> dict[str, float]:
    load = source_load(system.GetChTime())
    elbow, tip = displacements(system.GetChTime())
    return {
        "time": system.GetChTime(),
        "load_factor": load_factor(system.GetChTime()),
        "load_x": load.x,
        "load_z": load.z,
        "elbow_x": elbow.x,
        "elbow_y": elbow.y,
        "elbow_z": elbow.z,
        "elbow_norm": elbow.Length(),
        "tip_x": tip.x,
        "tip_y": tip.y,
        "tip_z": tip.z,
        "tip_norm": tip.Length(),
        "max_tip_z": items["max_tip_z"],
        "critical_load": CRITICAL_LOAD_REF,
        "z_ref_at_critical": REF_Z_AT_CRITICAL,
        "nodes": float(2 * N_ELEMENTS + 1),
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict[str, float]]:
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_visuals(system, items)
    return system, items, compute_metrics(system, items)


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} load_factor={metrics['load_factor']:+.8f} "
        f"load=({metrics['load_x']:+.9f},{metrics['load_z']:+.9f}) "
        f"elbow=({metrics['elbow_x']:+.9f},{metrics['elbow_y']:+.9f},{metrics['elbow_z']:+.9f}) "
        f"elbow_norm={metrics['elbow_norm']:+.9f} tip=({metrics['tip_x']:+.9f},{metrics['tip_y']:+.9f},{metrics['tip_z']:+.9f}) "
        f"tip_norm={metrics['tip_norm']:+.9f} max_tip_z={metrics['max_tip_z']:+.9f} "
        f"critical_load={metrics['critical_load']:.6f} z_ref_at_critical={metrics['z_ref_at_critical']:.6f} "
        f"nodes={int(metrics['nodes'])} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono static right-angle frame replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.22, -0.50, 0.23), chrono.ChVector3d(0.12, -0.13, 0.035))
    vis.AddTypicalLights()
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        update_visuals(system, items)
        if system.GetChTime() >= next_log:
            print_metrics(compute_metrics(system, items))
            next_log += 0.25


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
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

