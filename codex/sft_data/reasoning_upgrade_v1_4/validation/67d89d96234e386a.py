#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


TORQUE_Z = 1.0
INERTIA_Z = 1.0
MASS = 1.0
STEP = 1.0e-3
END_TIME = 1.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("revolute torque ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    hub = chrono.ChVisualShapeCylinder(0.11, 0.08)
    hub.SetColor(color(0.10, 0.10, 0.10))
    ground.AddVisualShape(hub, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Y_TO_Z))
    system.AddBody(ground)

    body = chrono.ChBody()
    body.SetName("unit inertia revolute arm")
    body.SetMass(MASS)
    body.SetInertiaXX(chrono.ChVector3d(1, 1, INERTIA_Z))
    body.EnableCollision(False)
    arm = chrono.ChVisualShapeBox(0.72, 0.08, 0.08)
    arm.SetColor(color(0.15, 0.42, 0.90))
    body.AddVisualShape(arm, chrono.ChFramed(chrono.ChVector3d(0.36, 0, 0)))
    tip = chrono.ChVisualShapeSphere(0.055)
    tip.SetColor(color(0.92, 0.22, 0.12))
    body.AddVisualShape(tip, chrono.ChFramed(chrono.ChVector3d(0.74, 0, 0)))
    system.AddBody(body)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("constant-torque revolute Z")
    joint.Initialize(body, ground, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.QUNIT))
    joint.ForceRz().SetActive(True)
    joint.ForceRz().SetActuatorForceTorque(TORQUE_Z)
    system.AddLink(joint)
    return system, {"ground": ground, "body": body, "joint": joint}


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_angle_error: float, max_tip_speed: float) -> dict:
    body = items["body"]
    time = system.GetChTime()
    angle = body.GetRot().GetCardanAnglesXYZ().z
    omega = body.GetAngVelLocal().z
    alpha = TORQUE_Z / INERTIA_Z
    expected_angle = 0.5 * alpha * time * time
    expected_omega = alpha * time
    tip = body.TransformPointLocalToParent(chrono.ChVector3d(0.74, 0, 0))
    tip_velocity = body.GetPosDt() + body.GetAngVelParent().Cross(tip - body.GetPos())
    angle_error = angle - expected_angle
    omega_error = omega - expected_omega
    return {
        "angle": angle,
        "omega": omega,
        "alpha": alpha,
        "expected_angle": expected_angle,
        "expected_omega": expected_omega,
        "angle_error": angle_error,
        "omega_error": omega_error,
        "max_abs_angle_error": max(max_angle_error, abs(angle_error)),
        "tip": tip,
        "tip_speed": tip_velocity.Length(),
        "max_tip_speed": max(max_tip_speed, tip_velocity.Length()),
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_angle_error = 0.0
    max_tip_speed = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_angle_error, max_tip_speed)
        max_angle_error = state["max_abs_angle_error"]
        max_tip_speed = state["max_tip_speed"]
        system.DoStepDynamics(step)
    return system, items, diagnostics(system, items, max_angle_error, max_tip_speed)


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"angle={state['angle']:+.8f} omega={state['omega']:+.8f} alpha={state['alpha']:+.8f} "
        f"expected_angle={state['expected_angle']:+.8f} expected_omega={state['expected_omega']:+.8f} "
        f"angle_error={state['angle_error']:+.8e} omega_error={state['omega_error']:+.8e} "
        f"max_abs_angle_error={state['max_abs_angle_error']:+.8e} "
        f"tip={vector_text(state['tip'])} tip_speed={state['tip_speed']:+.8f} "
        f"max_tip_speed={state['max_tip_speed']:+.8f} "
        f"torque={TORQUE_Z:+.3f} inertia_z={INERTIA_Z:+.3f} "
        f"bodies={state['bodies']} visible_bodies={state['bodies']} "
        f"links={state['links']} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono revolute-Z torque arm")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.6, 0.55, 1.75), chrono.ChVector3d(0.25, 0, 0))
    vis.AddTypicalLights()

    max_angle_error = 0.0
    max_tip_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_angle_error, max_tip_speed)
        max_angle_error = state["max_abs_angle_error"]
        max_tip_speed = state["max_tip_speed"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_angle_error, max_tip_speed))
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

