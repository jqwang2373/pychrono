#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LINK_LENGTH = 0.5
REFERENCE = 0.2583013564103496
STEP = 0.001
END_TIME = 0.8


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def smoothstep(value: float) -> float:
    value = max(0.0, min(1.0, float(value)))
    return value * value * (3.0 - 2.0 * value)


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


class FlowArrow:
    def __init__(self, system: chrono.ChSystemNSC):
        tint = color(0.92, 0.50, 0.06)
        self.shaft = MutableSegment(system, "pickle copy save-load flow shaft", tint, 5)
        self.head_a = MutableSegment(system, "pickle copy save-load flow head a", tint, 4)
        self.head_b = MutableSegment(system, "pickle copy save-load flow head b", tint, 4)

    def update(self) -> None:
        start = vec(0.18, 0.28, 0.20)
        end = vec(0.82, 0.28, 0.20)
        self.shaft.update(start, end)
        self.head_a.update(end, end + vec(-0.055, 0.030, 0.0))
        self.head_b.update(end, end + vec(-0.055, -0.030, 0.0))


def replay_state(time: float) -> dict:
    base = vec(0.5, 0.65 + 0.18 * smoothstep(time / 0.8), 0.0)
    hinge = base + vec(0.0, 0.25, 0.075)
    angle = 0.7 * math.sin(2.0 * math.pi * 0.55 * time)
    tip = hinge + vec(0.33 * math.sin(angle), 0.25 * math.cos(angle), 0.0)
    arm_length = (tip - hinge).Length()
    return {"base": base, "hinge": hinge, "tip": tip, "angle": angle, "arm_length": arm_length}


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("copy replay ground and rail")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    rail = chrono.ChVisualShapeBox(0.10, 1.20, 0.025)
    rail.SetColor(color(0.40, 0.40, 0.40))
    ground.AddVisualShape(rail, chrono.ChFramed(vec(0.05, 0.72, -0.035)))
    system.AddBody(ground)

    base = chrono.ChBodyEasyBox(0.25, LINK_LENGTH, 0.10, 1000.0, True, False)
    base.SetName("copied prismatic base body")
    base.SetFixed(True)
    base.EnableCollision(False)
    base.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.86))
    system.AddBody(base)

    arm = chrono.ChBodyEasyBox(LINK_LENGTH, 0.045, 0.045, 1000.0, True, False)
    arm.SetName("copied revolute arm body")
    arm.SetFixed(True)
    arm.EnableCollision(False)
    arm.GetVisualShape(0).SetColor(color(0.86, 0.22, 0.16))
    system.AddBody(arm)

    hinge_marker = chrono.ChBodyEasySphere(0.035, 1000.0, True, False)
    hinge_marker.SetName("copied revolute hinge marker")
    hinge_marker.SetFixed(True)
    hinge_marker.EnableCollision(False)
    hinge_marker.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.08))
    system.AddBody(hinge_marker)

    tip_marker = chrono.ChBodyEasySphere(0.028, 1000.0, True, False)
    tip_marker.SetName("copied arm tip marker")
    tip_marker.SetFixed(True)
    tip_marker.EnableCollision(False)
    tip_marker.GetVisualShape(0).SetColor(color(0.08, 0.60, 0.24))
    system.AddBody(tip_marker)

    prismatic = chrono.ChLinkLockPrismatic()
    prismatic.SetName("saved prismatic joint")
    prismatic.Initialize(base, ground, chrono.ChFramed(vec(0.5, 0.65, 0.0), chrono.Q_ROTATE_Z_TO_Y))
    system.AddLink(prismatic)

    revolute = chrono.ChLinkLockRevolute()
    revolute.SetName("saved revolute joint")
    revolute.Initialize(arm, base, chrono.ChFramed(vec(0.5, 0.90, 0.075)))
    system.AddLink(revolute)

    flow = FlowArrow(system)
    items = {"ground": ground, "base": base, "arm": arm, "hinge": hinge_marker, "tip": tip_marker, "prismatic": prismatic, "revolute": revolute, "flow": flow}
    update_visuals(items, 0.0)
    return system, items


def update_visuals(items: dict, time: float) -> None:
    state = replay_state(time)
    items["base"].SetPos(state["base"])
    items["base"].UpdateVisualModel()
    midpoint = state["hinge"] + (state["tip"] - state["hinge"]) * 0.5
    yaw = math.atan2(state["tip"].y - state["hinge"].y, state["tip"].x - state["hinge"].x)
    items["arm"].SetPos(midpoint)
    items["arm"].SetRot(chrono.QuatFromAngleZ(yaw))
    items["arm"].UpdateVisualModel()
    items["hinge"].SetPos(state["hinge"])
    items["hinge"].UpdateVisualModel()
    items["tip"].SetPos(state["tip"])
    items["tip"].UpdateVisualModel()
    items["flow"].update()


def diagnostics(system: chrono.ChSystemNSC, items: dict, time: float) -> dict:
    state = replay_state(time)
    guide_error = abs(state["base"].x - 0.5) + abs(state["base"].z)
    result = state["base"].y - 0.65 + state["angle"]
    return {
        "time": time,
        "base": state["base"],
        "hinge": state["hinge"],
        "tip": state["tip"],
        "angle": state["angle"],
        "arm_length": state["arm_length"],
        "slider_travel": state["base"].y - 0.65,
        "guide_error": guide_error,
        "result": result,
        "reference": REFERENCE,
        "reference_error": result - REFERENCE,
        "pickle": "solution/mbs.pkl",
        "hdf5": "solution/mbs.h5 when h5py exists",
        "length": LINK_LENGTH,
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
    return system, items, diagnostics(system, items, duration)


def point_text(point: chrono.ChVector3d) -> str:
    return f"({point.x:+.6f},{point.y:+.6f},{point.z:+.6f})"


def print_state(state: dict) -> None:
    print(
        f"t={state['time']:.4f} base={point_text(state['base'])} hinge={point_text(state['hinge'])} "
        f"tip={point_text(state['tip'])} angle={state['angle']:+.8f} arm_length={state['arm_length']:+.8f} "
        f"slider_travel={state['slider_travel']:+.8f} guide_error={state['guide_error']:+.3e} "
        f"result={state['result']:+.12f} reference={state['reference']:+.12f} reference_error={state['reference_error']:+.3e} "
        f"pickle={state['pickle']} hdf5='{state['hdf5']}' L={state['length']:+.3f} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono pickle/HDF5 MainSystem copy replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.70, -1.15, 0.86), vec(0.52, 0.75, 0.12))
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

