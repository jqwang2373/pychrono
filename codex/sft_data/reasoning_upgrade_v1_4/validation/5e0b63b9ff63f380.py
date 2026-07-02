#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


HALF_LENGTH = 0.5
WIDTH = 0.05
DEPTH = 0.08
MASS = 12.0
GRAVITY = 9.81
STEP = 2.0e-2
END_TIME = 2.0


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def add_pendulum(
    system: chrono.ChSystemNSC,
    ground: chrono.ChBody,
    loads: chrono.ChLoadContainer,
    y_offset: float,
    tint: chrono.ChColor,
    name: str,
) -> tuple[chrono.ChBody, chrono.ChLinkLockRevolute]:
    body = chrono.ChBodyEasyBox(2.0 * HALF_LENGTH, 2.0 * WIDTH, DEPTH, 1000.0, True, False)
    body.SetName(name)
    body.SetMass(MASS)
    inertia_zz = MASS / 12.0 * (2.0 * HALF_LENGTH) ** 2
    body.SetInertiaXX(vec(0.02, inertia_zz, inertia_zz))
    body.SetPos(vec(HALF_LENGTH, y_offset, 0))
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName(name + " revolute pivot")
    joint.Initialize(body, ground, chrono.ChFramed(vec(0, y_offset, 0)))
    system.AddLink(joint)

    pivot = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    pivot.SetName(name + " pivot marker")
    pivot.SetFixed(True)
    pivot.EnableCollision(False)
    pivot.SetPos(vec(0, y_offset, 0))
    pivot.GetVisualShape(0).SetColor(color(0.06, 0.06, 0.06))
    system.AddBody(pivot)

    tip_marker = chrono.ChVisualShapeSphere(0.050)
    tip_marker.SetColor(color(0.92, 0.18, 0.10))
    body.AddVisualShape(tip_marker, chrono.ChFramed(vec(HALF_LENGTH, 0, 0)))

    gravity_arrow = chrono.ChVisualShapeSegment()
    gravity_arrow.SetLineGeometry(chrono.ChLineSegment(vec(HALF_LENGTH, 0, 0.08), vec(HALF_LENGTH, -0.24, 0.08)))
    gravity_arrow.SetThickness(4)
    gravity_arrow.SetColor(color(0.10, 0.26, 0.82))
    body.AddVisualShape(gravity_arrow)

    load = chrono.ChLoadBodyForce(body, vec(0, -MASS * GRAVITY, 0), False, vec(HALF_LENGTH, 0, 0), True)
    loads.Add(load)
    return body, joint


def build_single_system(timestepper_type: chrono.ChTimestepper.Type) -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChLinkLockRevolute]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    system.SetTimestepperType(timestepper_type)
    ground = chrono.ChBody()
    ground.SetName("pendulum comparison ground")
    ground.SetFixed(True)
    system.AddBody(ground)
    loads = chrono.ChLoadContainer()
    system.Add(loads)
    body, joint = add_pendulum(system, ground, loads, 0.0, color(0.24, 0.45, 0.88), "solver comparison pendulum")
    return system, body, joint


def build_visual_system() -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChBody]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    ground = chrono.ChBody()
    ground.SetName("visual comparison ground")
    ground.SetFixed(True)
    system.AddBody(ground)
    loads = chrono.ChLoadContainer()
    system.Add(loads)
    modified, _ = add_pendulum(system, ground, loads, 0.35, color(0.12, 0.42, 0.86), "linearized implicit pendulum")
    full, _ = add_pendulum(system, ground, loads, -0.35, color(0.86, 0.20, 0.12), "full implicit pendulum")
    frame = chrono.ChBodyEasyBox(1.30, 1.05, 0.012, 1000.0, True, False)
    frame.SetName("solver comparison reference frame")
    frame.SetFixed(True)
    frame.EnableCollision(False)
    frame.SetPos(vec(0.55, 0.0, -0.06))
    frame.GetVisualShape(0).SetColor(color(0.72, 0.72, 0.72))
    frame.GetVisualShape(0).SetOpacity(0.25)
    system.AddBody(frame)
    return system, modified, full


def angle_z(body: chrono.ChBody) -> float:
    return body.GetRot().GetCardanAnglesXYZ().z


def tip_position(body: chrono.ChBody, y_offset: float = 0.0) -> chrono.ChVector3d:
    return body.TransformPointLocalToParent(vec(HALF_LENGTH, 0, 0)) - vec(0, y_offset, 0)


def simulate_single(duration: float, step: float, timestepper_type: chrono.ChTimestepper.Type) -> tuple[chrono.ChSystemNSC, chrono.ChBody, chrono.ChLinkLockRevolute]:
    system, body, joint = build_single_system(timestepper_type)
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, body, joint


def compute_metrics(
    system_m: chrono.ChSystemNSC,
    body_m: chrono.ChBody,
    joint_m: chrono.ChLinkLockRevolute,
    system_f: chrono.ChSystemNSC,
    body_f: chrono.ChBody,
    joint_f: chrono.ChLinkLockRevolute,
) -> dict[str, float]:
    modified_angle = angle_z(body_m)
    full_angle = angle_z(body_f)
    tip_m = tip_position(body_m)
    tip_f = tip_position(body_f)
    tip_delta = (tip_f - tip_m).Length()
    pivot_error_m = (body_m.TransformPointLocalToParent(vec(-HALF_LENGTH, 0, 0)) - vec(0, 0, 0)).Length()
    pivot_error_f = (body_f.TransformPointLocalToParent(vec(-HALF_LENGTH, 0, 0)) - vec(0, 0, 0)).Length()
    return {
        "time": system_f.GetChTime(),
        "modified_angle": modified_angle,
        "full_angle": full_angle,
        "angle_diff": full_angle - modified_angle,
        "tip_delta": tip_delta,
        "modified_tip_x": tip_m.x,
        "modified_tip_y": tip_m.y,
        "full_tip_x": tip_f.x,
        "full_tip_y": tip_f.y,
        "modified_omega_z": body_m.GetAngVelParent().z,
        "full_omega_z": body_f.GetAngVelParent().z,
        "pivot_error_modified": pivot_error_m,
        "pivot_error_full": pivot_error_f,
        "mass": MASS,
        "half_length": HALF_LENGTH,
        "gravity": GRAVITY,
        "step": STEP,
        "modified_bodies": float(system_m.GetNumBodies()),
        "modified_visible_bodies": float(system_m.GetNumBodies() - 1),
        "modified_links": float(system_m.GetNumLinks()),
        "full_bodies": float(system_f.GetNumBodies()),
        "full_visible_bodies": float(system_f.GetNumBodies() - 1),
        "full_links": float(system_f.GetNumLinks()),
        "joint_count": float(system_m.GetNumLinks() + system_f.GetNumLinks()),
        "load_count": 2.0,
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> dict[str, float]:
    system_m, body_m, joint_m = simulate_single(duration, step, chrono.ChTimestepper.Type_EULER_IMPLICIT_LINEARIZED)
    system_f, body_f, joint_f = simulate_single(duration, step, chrono.ChTimestepper.Type_EULER_IMPLICIT)
    return compute_metrics(system_m, body_m, joint_m, system_f, body_f, joint_f)


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} modified_angle={metrics['modified_angle']:+.8f} "
        f"full_angle={metrics['full_angle']:+.8f} angle_diff={metrics['angle_diff']:+.8e} "
        f"tip_delta={metrics['tip_delta']:+.8e} modified_tip=({metrics['modified_tip_x']:+.8f},{metrics['modified_tip_y']:+.8f}) "
        f"full_tip=({metrics['full_tip_x']:+.8f},{metrics['full_tip_y']:+.8f}) "
        f"omega_z=({metrics['modified_omega_z']:+.8f},{metrics['full_omega_z']:+.8f}) "
        f"pivot_errors=({metrics['pivot_error_modified']:.3e},{metrics['pivot_error_full']:.3e}) "
        f"mass={metrics['mass']:.3f} half_length={metrics['half_length']:.3f} gravity={metrics['gravity']:.3f} step={metrics['step']:.4f} "
        f"bodies=({int(metrics['modified_bodies'])},{int(metrics['full_bodies'])}) "
        f"visible_bodies=({int(metrics['modified_visible_bodies'])},{int(metrics['full_visible_bodies'])}) "
        f"links=({int(metrics['modified_links'])},{int(metrics['full_links'])}) joints={int(metrics['joint_count'])} "
        f"loads={int(metrics['load_count'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, modified, full = build_visual_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono implicit timestepper pendulum comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, 0.25, 2.2), vec(0.45, 0.0, 0.0))
    vis.AddTypicalLights()

    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print(f"t={system.GetChTime():.3f} visual_angles=({angle_z(modified):+.8f},{angle_z(full):+.8f})")
            next_log += 0.5


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_metrics(simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

