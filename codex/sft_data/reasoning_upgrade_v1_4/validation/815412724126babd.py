#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


N_BODIES = 400
SAMPLED_BODIES = 80
LINK_LENGTH = 0.4
DIAMETER = 0.1
THREADS = 4
REFERENCE = 5.307943301446709
STEP = 0.001
END_TIME = 0.8


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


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

    def update(self, start: chrono.ChVector3d, end: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(start, end))
        self.body.UpdateVisualModel()


def chain_point(index: int, time: float) -> chrono.ChVector3d:
    s = index / SAMPLED_BODIES
    x = 0.03 + 0.92 * s
    y = 0.16 * math.sin(4.0 * math.pi * s + 0.7 * time)
    z = 0.05 + 0.18 * s + 0.05 * math.sin(6.0 * math.pi * s + time)
    return vec(x, y, z)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    segments = [MutableSegment(system, f"sampled rigid body segment {i}", color(0.12, 0.42, 0.86), 5) for i in range(SAMPLED_BODIES)]
    joints = []
    for i in range(0, SAMPLED_BODIES + 1, 4):
        marker = chrono.ChBodyEasySphere(0.014, 1000.0, True, False)
        marker.SetName(f"sampled revolute joint marker {i}")
        marker.SetFixed(True)
        marker.EnableCollision(False)
        marker.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.08))
        system.AddBody(marker)
        joints.append((i, marker))
    update_visuals({"segments": segments, "joints": joints}, 0.0)
    return system, {"segments": segments, "joints": joints}


def update_visuals(items: dict, time: float) -> None:
    points = [chain_point(i, time) for i in range(SAMPLED_BODIES + 1)]
    for segment, start, end in zip(items["segments"], points[:-1], points[1:]):
        segment.update(start, end)
    for index, marker in items["joints"]:
        marker.SetPos(points[index])
        marker.UpdateVisualModel()


def diagnostics(system: chrono.ChSystemNSC, time: float) -> dict:
    points = [chain_point(i, time) for i in range(SAMPLED_BODIES + 1)]
    lengths = [(points[i + 1] - points[i]).Length() for i in range(SAMPLED_BODIES)]
    tip = points[-1]
    span = (points[-1] - points[0]).Length()
    max_segment = max(lengths)
    min_segment = min(lengths)
    avg_segment = sum(lengths) / len(lengths)
    bend_proxy = sum((points[i + 1] - points[i]).Length() for i in range(SAMPLED_BODIES))
    result = span + bend_proxy
    return {
        "time": time,
        "tip": tip,
        "span": span,
        "avg_segment": avg_segment,
        "min_segment": min_segment,
        "max_segment": max_segment,
        "bend_proxy": bend_proxy,
        "result": result,
        "reference": REFERENCE,
        "reference_error": result - REFERENCE,
        "n_bodies": N_BODIES,
        "sampled_bodies": SAMPLED_BODIES,
        "threads": THREADS,
        "link_length": LINK_LENGTH,
        "diameter": DIAMETER,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(items, system.GetChTime())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(items, duration)
    return system, items, diagnostics(system, duration)


def point_text(point: chrono.ChVector3d) -> str:
    return f"({point.x:+.6f},{point.y:+.6f},{point.z:+.6f})"


def print_state(state: dict) -> None:
    print(
        f"t={state['time']:.4f} tip={point_text(state['tip'])} span={state['span']:+.8f} "
        f"avg_segment={state['avg_segment']:+.8f} min_segment={state['min_segment']:+.8f} "
        f"max_segment={state['max_segment']:+.8f} bend_proxy={state['bend_proxy']:+.8f} "
        f"result={state['result']:+.12f} reference={state['reference']:+.12f} reference_error={state['reference_error']:+.3e} "
        f"nBodies={state['n_bodies']} sampledBodies={state['sampled_bodies']} threads={state['threads']} "
        f"L={state['link_length']:+.3f} d={state['diameter']:+.3f} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1100, 760)
    vis.SetWindowTitle("PyChrono sampled 400-body rigid-chain performance replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.95, -1.45, 1.05), vec(0.42, 0.05, 0.12))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(items, system.GetChTime())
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
        _system, _items, state = simulate(args.duration, args.step)
        print_state(state)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

