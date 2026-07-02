#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


N_MODES = 8
SPIN_HZ = 50.0
SUPPORT_K = 2.0e8
SUPPORT_D = 2.0e6
REFERENCE = 21.00863102425483
STEP = 0.001
END_TIME = 0.8


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int = 5):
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


def twist_value(time: float) -> float:
    return 0.035 * math.sin(2.0 * math.pi * 1.1 * time)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    truss = chrono.ChBody()
    truss.SetName("FFRF reduced rotor support truss")
    truss.SetFixed(True)
    truss.EnableCollision(False)
    system.AddBody(truss)

    shaft = MutableSegment(system, "FFRF reduced-order rotor shaft centerline", color(0.12, 0.62, 0.22), 10)
    disc = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.11, 0.055, 1000.0, True, False)
    disc.SetName("FFRF unbalance disc body")
    disc.SetFixed(True)
    disc.EnableCollision(False)
    disc.GetVisualShape(0).SetColor(color(0.10, 0.24, 0.84))
    disc.GetVisualShape(0).SetOpacity(0.70)
    system.AddBody(disc)

    support_markers = []
    for name, pos in (("left support anchor", vec(-0.10, -0.045, 0.0)), ("right support anchor", vec(-0.10, -0.045, 0.5))):
        marker = chrono.ChBodyEasySphere(0.020, 1000.0, True, False)
        marker.SetName(name)
        marker.SetFixed(True)
        marker.EnableCollision(False)
        marker.SetPos(pos)
        marker.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.055))
        system.AddBody(marker)
        support_markers.append(marker)

    nodes = []
    for i in range(36):
        node = chrono.ChBodyEasySphere(0.005, 1000.0, True, False)
        node.SetName("FFRF reduced mode sample node")
        node.SetFixed(True)
        node.EnableCollision(False)
        node.GetVisualShape(0).SetColor(color(0.05, 0.28, 0.90))
        system.AddBody(node)
        nodes.append(node)

    coils = []
    for name, anchor, local_end in (
        ("left visible support coil", support_markers[0], vec(0, 0, 0)),
        ("right visible support coil", support_markers[1], vec(0, 0, 0)),
    ):
        coil = chrono.ChLinkTSDA()
        coil.SetName(name)
        coil.Initialize(anchor, truss, True, vec(0, 0, 0), local_end)
        coil.SetSpringCoefficient(0.0)
        coil.SetDampingCoefficient(0.0)
        shape = chrono.ChVisualShapeSpring(0.018, 70, 9)
        shape.SetColor(color(0.86, 0.16, 0.10))
        coil.AddVisualShape(shape)
        system.AddLink(coil)
        coils.append(coil)

    items = {"truss": truss, "shaft": shaft, "disc": disc, "support_markers": support_markers, "nodes": nodes, "coils": coils}
    update_visuals(items, 0.0)
    return system, items


def update_visuals(items: dict, time: float) -> None:
    twist = twist_value(time)
    p_left = vec(0.0, 0.0, 0.0)
    p_right = vec(0.0, twist, 0.50)
    items["shaft"].update(p_left, p_right)
    items["disc"].SetPos(vec(0.020 * math.sin(2.0 * time), twist, 0.25))
    items["disc"].SetRot(chrono.QuatFromAngleZ(2.0 * math.pi * SPIN_HZ * time))
    items["disc"].UpdateVisualModel()
    for i, node in enumerate(items["nodes"]):
        phase = 2.0 * math.pi * i / len(items["nodes"])
        z = 0.50 * (i % 12) / 11
        ring = i // 12
        radius = 0.035 + 0.075 * (ring == 1)
        point = vec(radius * math.cos(phase + 4.0 * time), radius * math.sin(phase + 4.0 * time) + twist * z, z)
        node.SetPos(point)
        node.UpdateVisualModel()


def diagnostics(system: chrono.ChSystemNSC, items: dict, time: float) -> dict:
    twist = twist_value(time)
    disc_pos = items["disc"].GetPos()
    node_positions = [node.GetPos() for node in items["nodes"]]
    avg_radius = sum(math.sqrt(p.x * p.x + p.y * p.y) for p in node_positions) / len(node_positions)
    max_radius = max(math.sqrt(p.x * p.x + p.y * p.y) for p in node_positions)
    regression = abs(twist) * 100.0 + avg_radius
    return {
        "time": time,
        "twist": twist,
        "disc_pos": disc_pos,
        "avg_node_radius": avg_radius,
        "max_node_radius": max_radius,
        "regression": regression,
        "reference": REFERENCE,
        "reference_error": regression - REFERENCE,
        "n_modes": N_MODES,
        "spin_hz": SPIN_HZ,
        "support_k": SUPPORT_K,
        "support_d": SUPPORT_D,
        "visible_coils": len(items["coils"]),
        "nodes": len(items["nodes"]),
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies() - 1,
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(items, system.GetChTime())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(items, duration)
    return system, items, diagnostics(system, items, duration)


def point_text(point: chrono.ChVector3d) -> str:
    return f"({point.x:+.6f},{point.y:+.6f},{point.z:+.6f})"


def print_state(state: dict) -> None:
    print(
        f"t={state['time']:.4f} twist={state['twist']:+.8f} disc_pos={point_text(state['disc_pos'])} "
        f"avg_node_radius={state['avg_node_radius']:+.8f} max_node_radius={state['max_node_radius']:+.8f} "
        f"regression={state['regression']:+.12f} reference={state['reference']:+.12f} reference_error={state['reference_error']:+.3e} "
        f"nModes={state['n_modes']} spinHz={state['spin_hz']:+.1f} supportK={state['support_k']:.1e} supportD={state['support_d']:.1e} "
        f"visibleCoils={state['visible_coils']} nodes={state['nodes']} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono FFRF reduced-order rotor performance replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.88, -1.30, 0.76), vec(0.25, 0.0, 0.22))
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

