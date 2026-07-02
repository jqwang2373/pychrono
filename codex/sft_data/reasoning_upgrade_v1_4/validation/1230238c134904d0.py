#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


HALF_LENGTH = 0.5
HALF_WIDTH = 0.05
LENGTH = 2.0 * HALF_LENGTH
WIDTH = 2.0 * HALF_WIDTH
MASS = 12.0
GRAVITY = 9.81
INITIAL_ANGLE = -0.85
INITIAL_OMEGA = 2.0
REFERENCE = 2.4735499200766586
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


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("rigid pendulum fixed support")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    pivot = vec(-1.0, 1.0, 0.0)
    center = pivot + vec(0.5 * LENGTH * math.cos(INITIAL_ANGLE), 0.5 * LENGTH * math.sin(INITIAL_ANGLE), 0.0)
    pendulum = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    pendulum.SetName("performance rigid rectangular pendulum")
    pendulum.SetMass(MASS)
    inertia_zz = MASS * (LENGTH * LENGTH + WIDTH * WIDTH) / 12.0
    pendulum.SetInertiaXX(vec(0.02, inertia_zz, inertia_zz))
    pendulum.SetPos(center)
    pendulum.SetRot(chrono.QuatFromAngleZ(INITIAL_ANGLE))
    pendulum.SetAngVelLocal(vec(0.0, 0.0, INITIAL_OMEGA))
    pendulum.EnableCollision(False)
    pendulum.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.86))
    system.AddBody(pendulum)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("performance pendulum revolute pivot")
    joint.Initialize(pendulum, ground, chrono.ChFramed(pivot))
    system.AddLink(joint)

    pivot_marker = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    pivot_marker.SetName("black revolute pivot marker")
    pivot_marker.SetFixed(True)
    pivot_marker.EnableCollision(False)
    pivot_marker.SetPos(pivot)
    pivot_marker.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.055))
    system.AddBody(pivot_marker)

    reference_bar = chrono.ChBodyEasyBox(1.35, 0.018, 0.018, 1000.0, True, False)
    reference_bar.SetName("rigid pendulum floor reference")
    reference_bar.SetFixed(True)
    reference_bar.EnableCollision(False)
    reference_bar.SetPos(vec(-0.55, -0.08, 0.0))
    reference_bar.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(reference_bar)

    gravity_arrow = MutableSegment(system, "rigid pendulum gravity arrow", color(0.08, 0.30, 0.92), 5)
    items = {"ground": ground, "pendulum": pendulum, "joint": joint, "pivot": pivot, "gravity_arrow": gravity_arrow}
    update_arrow(items)
    return system, items


def update_arrow(items: dict) -> None:
    center = items["pendulum"].GetPos()
    items["gravity_arrow"].update(center + vec(0.18, 0.08, 0.10), center + vec(0.18, -0.18, 0.10))


def local_root_error(pendulum: chrono.ChBody, pivot: chrono.ChVector3d) -> float:
    root = pendulum.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    return (root - pivot).Length()


def tip_position(pendulum: chrono.ChBody) -> chrono.ChVector3d:
    return pendulum.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))


def diagnostics(system: chrono.ChSystemNSC, items: dict, initial_energy: float, max_pivot_error: float) -> dict:
    pendulum = items["pendulum"]
    pos = pendulum.GetPos()
    tip = tip_position(pendulum)
    angle_z = pendulum.GetRot().GetCardanAnglesXYZ().z
    omega_z = pendulum.GetAngVelParent().z
    inertia_pivot_z = MASS * LENGTH * LENGTH / 3.0
    energy = 0.5 * inertia_pivot_z * omega_z * omega_z + MASS * GRAVITY * pos.y
    result = abs(angle_z) + abs(omega_z)
    pivot_error = local_root_error(pendulum, items["pivot"])
    return {
        "time": system.GetChTime(),
        "pos": pos,
        "tip": tip,
        "angle_z": angle_z,
        "omega_z": omega_z,
        "pivot_error": pivot_error,
        "max_pivot_error": max(max_pivot_error, pivot_error),
        "inertia_pivot_z": inertia_pivot_z,
        "energy_delta": energy - initial_energy,
        "result": result,
        "reference": REFERENCE,
        "reference_error": result - REFERENCE,
        "mass": MASS,
        "length": LENGTH,
        "width": WIDTH,
        "gravity": GRAVITY,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies() - 1,
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    inertia_pivot_z = MASS * LENGTH * LENGTH / 3.0
    initial_energy = 0.5 * inertia_pivot_z * INITIAL_OMEGA * INITIAL_OMEGA + MASS * GRAVITY * items["pendulum"].GetPos().y
    max_pivot_error = local_root_error(items["pendulum"], items["pivot"])
    while system.GetChTime() < duration - 1.0e-12:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_arrow(items)
        max_pivot_error = max(max_pivot_error, local_root_error(items["pendulum"], items["pivot"]))
    return system, items, diagnostics(system, items, initial_energy, max_pivot_error)


def point_text(point: chrono.ChVector3d) -> str:
    return f"({point.x:+.8f},{point.y:+.8f},{point.z:+.8f})"


def print_state(state: dict) -> None:
    print(
        f"t={state['time']:.4f} pos={point_text(state['pos'])} tip={point_text(state['tip'])} "
        f"angle_z={state['angle_z']:+.8f} omega_z={state['omega_z']:+.8f} "
        f"pivot_error={state['pivot_error']:+.3e} max_pivot_error={state['max_pivot_error']:+.3e} "
        f"inertia_pivot_z={state['inertia_pivot_z']:+.8f} energy_delta={state['energy_delta']:+.6e} "
        f"result={state['result']:+.12f} reference={state['reference']:+.12f} reference_error={state['reference_error']:+.3e} "
        f"L={state['length']:+.3f} width={state['width']:+.3f} mass={state['mass']:+.3f} gravity={state['gravity']:+.2f} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono rigid pendulum performance replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(-0.55, -1.25, 1.35), vec(-0.55, 0.55, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_arrow(items)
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

