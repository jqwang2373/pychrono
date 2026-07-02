#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


STIFFNESS = 2000.0
DAMPING = STIFFNESS * 0.01
ACTUATOR_TORQUE = 1.0
STEP = 1.0e-3
END_TIME = 1.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def add_flat_torsion_coil(system: chrono.ChSystemNSC) -> chrono.ChBody:
    body = chrono.ChBody()
    body.SetName("flat torsional coil visual")
    body.SetFixed(True)
    body.EnableCollision(False)
    line = chrono.ChLinePoly(140)
    for i in range(140):
        s = i / 139.0
        angle = 7.0 * 2.0 * math.pi * s
        radius = 0.07 + 0.12 * s
        line.SetPoint(i, chrono.ChVector3d(radius * math.cos(angle), radius * math.sin(angle), 0.06))
    shape = chrono.ChVisualShapeLine()
    shape.SetLineGeometry(line)
    shape.SetThickness(3)
    shape.SetColor(color(0.02, 0.02, 0.02))
    body.AddVisualShape(shape)
    system.AddBody(body)
    return body


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("torsional spring ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    hub = chrono.ChVisualShapeCylinder(0.055, 0.16)
    hub.SetColor(color(0.16, 0.16, 0.18))
    ground.AddVisualShape(hub, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.QUNIT))
    system.AddBody(ground)

    arm_body = chrono.ChBody()
    arm_body.SetName("torsional spring arm")
    arm_body.SetMass(1.0)
    arm_body.SetInertiaXX(chrono.ChVector3d(1, 1, 1))
    arm_body.EnableCollision(False)
    arm = chrono.ChVisualShapeBox(0.70, 0.08, 0.08)
    arm.SetColor(color(0.12, 0.38, 0.88))
    arm_body.AddVisualShape(arm, chrono.ChFramed(chrono.ChVector3d(0.35, 0, 0)))
    tip = chrono.ChVisualShapeSphere(0.055)
    tip.SetColor(color(0.92, 0.22, 0.12))
    arm_body.AddVisualShape(tip, chrono.ChFramed(chrono.ChVector3d(0.72, 0, 0)))
    system.AddBody(arm_body)

    frame = chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.QUNIT)
    revolute = chrono.ChLinkLockRevolute()
    revolute.SetName("unit-torque revolute Z")
    revolute.Initialize(arm_body, ground, frame)
    revolute.ForceRz().SetActive(True)
    revolute.ForceRz().SetActuatorForceTorque(ACTUATOR_TORQUE)
    system.AddLink(revolute)

    spring = chrono.ChLinkRSDA()
    spring.SetName("torsional spring-damper RSDA")
    spring.Initialize(arm_body, ground, frame)
    spring.SetRestAngle(0.0)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    rot_shape = chrono.ChVisualShapeRotSpring(0.22, 40)
    rot_shape.SetColor(color(0.02, 0.02, 0.02))
    spring.AddVisualShape(rot_shape)
    system.AddLink(spring)
    add_flat_torsion_coil(system)
    return system, {"ground": ground, "body": arm_body, "revolute": revolute, "spring": spring}


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_angle: float, max_abs_torque: float, max_tip_speed: float) -> dict:
    body = items["body"]
    spring = items["spring"]
    angle = body.GetRot().GetCardanAnglesXYZ().z
    angle_rate = body.GetAngVelParent().z
    model_torque = -STIFFNESS * angle - DAMPING * angle_rate
    spring_torque = spring.GetTorque()
    tip = body.TransformPointLocalToParent(chrono.ChVector3d(0.72, 0, 0))
    tip_velocity = body.GetPosDt() + body.GetAngVelParent().Cross(tip - body.GetPos())
    return {
        "angle": angle,
        "angle_rate": angle_rate,
        "spring_torque": spring_torque,
        "model_torque": model_torque,
        "actuator_torque": ACTUATOR_TORQUE,
        "max_abs_angle": max(max_angle, abs(angle)),
        "max_abs_torque": max(max_abs_torque, abs(spring_torque), abs(model_torque)),
        "tip": tip,
        "tip_speed": tip_velocity.Length(),
        "max_tip_speed": max(max_tip_speed, tip_velocity.Length()),
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_angle = 0.0
    max_abs_torque = 0.0
    max_tip_speed = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_angle, max_abs_torque, max_tip_speed)
        max_angle = state["max_abs_angle"]
        max_abs_torque = state["max_abs_torque"]
        max_tip_speed = state["max_tip_speed"]
        system.DoStepDynamics(step)
    state = diagnostics(system, items, max_angle, max_abs_torque, max_tip_speed)
    return system, items, state


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"angle={state['angle']:+.8f} angle_rate={state['angle_rate']:+.8f} "
        f"spring_torque={state['spring_torque']:+.8f} model_torque={state['model_torque']:+.8f} "
        f"actuator_torque={state['actuator_torque']:+.8f} "
        f"max_abs_angle={state['max_abs_angle']:+.8f} max_abs_torque={state['max_abs_torque']:+.8f} "
        f"tip={vector_text(state['tip'])} tip_speed={state['tip_speed']:+.8f} "
        f"max_tip_speed={state['max_tip_speed']:+.8f} "
        f"k={STIFFNESS:+.1f} c={DAMPING:+.1f} "
        f"bodies={state['bodies']} visible_bodies={state['bodies']} "
        f"links={state['links']} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono torsional spring-damper arm")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.6, 0.6, 1.7), chrono.ChVector3d(0.25, 0, 0))
    vis.AddTypicalLights()

    max_angle = 0.0
    max_abs_torque = 0.0
    max_tip_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_angle, max_abs_torque, max_tip_speed)
        max_angle = state["max_abs_angle"]
        max_abs_torque = state["max_abs_torque"]
        max_tip_speed = state["max_tip_speed"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_angle, max_abs_torque, max_tip_speed))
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

