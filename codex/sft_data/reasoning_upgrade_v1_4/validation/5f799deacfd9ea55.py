#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 1.0
WIDTH = 0.10
THICKNESS = 0.01
MASS_ARM = 120.0
GRAVITY = 9.81
STEP = 1.0e-3
END_TIME = 1.0

GROUND_MOUNT = chrono.ChVector3d(0.0, -0.25 * LENGTH, 0.0)
ARM_MOUNT_LOCAL = chrono.ChVector3d(-0.25 * LENGTH, 0.0, 0.0)
HINGE_LOCAL = chrono.ChVector3d(-0.5 * LENGTH, 0.0, 0.0)
ACTUATOR_L0 = math.sqrt(2.0 * (0.25 * LENGTH) ** 2)
PISTON_AREA = 0.01
INITIAL_PRESSURE = 2.0e6
SERVO_STIFFNESS = 3.2e6
SERVO_DAMPING = 2.0e5
SYSTEM_PRESSURE = 200.0e5
HYDRAULIC_VISUAL_OFFSET = chrono.ChVector3d(0.0, 0.0, 0.065)


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def static_constraint_force() -> float:
    gravity_torque = MASS_ARM * GRAVITY * 0.5 * LENGTH
    actuator_moment_arm = 0.25 * LENGTH / math.sqrt(2.0)
    return gravity_torque / actuator_moment_arm


STATIC_FORCE = static_constraint_force()
STATIC_PRESSURE_HEAD = INITIAL_PRESSURE + STATIC_FORCE / PISTON_AREA
STATIC_PRESSURE_ROD = INITIAL_PRESSURE


def actuator_target_length(time: float) -> float:
    source_command = max(0.5, min(1.5, 1.0 - math.cos(time * math.pi)))
    return (source_command - 0.5) * 0.1 + ACTUATOR_L0


class StaticInitializedHydraulicForce(chrono.ForceFunctor):
    def __init__(self) -> None:
        super().__init__()
        self.force = STATIC_FORCE
        self.length = ACTUATOR_L0
        self.velocity = 0.0
        self.target = ACTUATOR_L0
        self.static_force = STATIC_FORCE
        self.pressures = (STATIC_PRESSURE_HEAD, STATIC_PRESSURE_ROD)
        self.valves = (0.0, 0.0)

    def evaluate(self, time, rest_length, length, vel, link):  # noqa: ANN001
        self.length = length
        self.velocity = vel
        self.target = actuator_target_length(time)
        length_error = self.target - length
        self.valves = (2.0 * length_error, -2.0 * length_error)
        self.force = STATIC_FORCE + SERVO_STIFFNESS * length_error - SERVO_DAMPING * vel
        p_head = INITIAL_PRESSURE + max(0.0, self.force) / PISTON_AREA
        p_rod = INITIAL_PRESSURE + max(0.0, -self.force) / PISTON_AREA
        self.pressures = (min(SYSTEM_PRESSURE, p_head), min(SYSTEM_PRESSURE, p_rod))
        return self.force


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: float) -> None:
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

    def update(self, point_a: chrono.ChVector3d, point_b: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(point_a, point_b))
        self.body.UpdateVisualModel()


def make_sphere(
    system: chrono.ChSystemNSC,
    name: str,
    radius: float,
    tint: chrono.ChColor,
    fixed: bool,
) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


class HydraulicVisual:
    def __init__(self, system: chrono.ChSystemNSC) -> None:
        self.cylinder = MutableSegment(system, "hydraulic barrel visual", color(0.08, 0.22, 0.82), 12)
        self.rod = MutableSegment(system, "hydraulic rod visual", color(0.78, 0.78, 0.80), 7)
        self.stroke = MutableSegment(system, "hydraulic target stroke guide", color(0.92, 0.56, 0.08), 3)
        self.static_reference = MutableSegment(system, "static distance preload reference", color(0.48, 0.48, 0.48), 2)
        self.ground_mount = make_sphere(system, "hydraulic ground mount marker", 0.045, color(0.16, 0.16, 0.18), True)
        self.rod_mount = make_sphere(system, "hydraulic rod mount marker", 0.040, color(0.16, 0.16, 0.18), True)

    def update(self, point_ground: chrono.ChVector3d, point_rod: chrono.ChVector3d, target_length: float) -> None:
        point_ground = point_ground + HYDRAULIC_VISUAL_OFFSET
        point_rod = point_rod + HYDRAULIC_VISUAL_OFFSET
        axis = point_rod - point_ground
        length = axis.Length()
        if length < 1.0e-12:
            split = point_ground
            target = point_ground
        else:
            direction = chrono.ChVector3d(axis.x, axis.y, axis.z)
            direction.Normalize()
            split = point_ground + direction * min(length, max(0.52 * length, ACTUATOR_L0 * 0.62))
            target = point_ground + direction * target_length
        self.cylinder.update(point_ground, split)
        self.rod.update(split, point_rod)
        self.stroke.update(point_rod, target)
        self.static_reference.update(
            GROUND_MOUNT + chrono.ChVector3d(0.0, 0.0, -0.035),
            chrono.ChVector3d(0.25 * LENGTH, 0.0, -0.035),
        )
        self.ground_mount.SetPos(point_ground)
        self.rod_mount.SetPos(point_rod)


def make_ground(system: chrono.ChSystemNSC) -> chrono.ChBody:
    ground = chrono.ChBody()
    ground.SetName("hydraulic static-initialization ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)

    floor = chrono.ChVisualShapeBox(1.45, 0.95, 0.018)
    floor.SetColor(color(0.70, 0.71, 0.69))
    floor.SetOpacity(0.32)
    ground.AddVisualShape(floor, chrono.ChFramed(chrono.ChVector3d(0.35, 0.0, -0.20)))

    hinge = chrono.ChVisualShapeCylinder(0.065, 0.18)
    hinge.SetColor(color(0.78, 0.78, 0.80))
    ground.AddVisualShape(hinge, chrono.ChFramed(chrono.ChVector3d(0.0, 0.0, 0.0), chrono.QUNIT))

    mount = chrono.ChVisualShapeCylinder(0.040, 0.16)
    mount.SetColor(color(0.18, 0.18, 0.19))
    ground.AddVisualShape(mount, chrono.ChFramed(GROUND_MOUNT, chrono.QUNIT))
    system.AddBody(ground)
    return ground


def make_arm(system: chrono.ChSystemNSC) -> chrono.ChBody:
    arm = chrono.ChBodyEasyBox(LENGTH, WIDTH, THICKNESS, 1000, True, False)
    arm.SetName("hydraulic static-initialization arm")
    arm.EnableCollision(False)
    arm.SetMass(MASS_ARM)
    arm.SetInertiaXX(chrono.ChVector3d(0.10, 10.0, 10.1))
    arm.SetPos(chrono.ChVector3d(0.5 * LENGTH, 0.0, 0.0))
    arm.GetVisualShape(0).SetColor(color(0.10, 0.42, 0.86))

    for local, radius, tint in (
        (HINGE_LOCAL, 0.045, color(0.78, 0.78, 0.80)),
        (chrono.ChVector3d(0.0, 0.0, 0.0), 0.033, color(0.92, 0.56, 0.08)),
        (ARM_MOUNT_LOCAL, 0.036, color(0.04, 0.04, 0.045)),
    ):
        marker = chrono.ChVisualShapeSphere(radius)
        marker.SetColor(tint)
        arm.AddVisualShape(marker, chrono.ChFramed(local))

    system.AddBody(arm)
    return arm


def add_hinge(system: chrono.ChSystemNSC, arm: chrono.ChBody, ground: chrono.ChBody) -> chrono.ChLinkLockRevolute:
    hinge = chrono.ChLinkLockRevolute()
    hinge.SetName("arm hinge")
    hinge.Initialize(arm, ground, chrono.ChFramed(chrono.ChVector3d(0.0, 0.0, 0.0), chrono.QUNIT))
    system.AddLink(hinge)
    return hinge


def add_actuator(system: chrono.ChSystemNSC, arm: chrono.ChBody, ground: chrono.ChBody) -> chrono.ChLinkTSDA:
    actuator = chrono.ChLinkTSDA()
    actuator.SetName("static-preloaded hydraulic TSDA analogue")
    actuator.Initialize(arm, ground, True, ARM_MOUNT_LOCAL, GROUND_MOUNT)
    actuator.SetRestLength(ACTUATOR_L0)
    actuator._hydraulic_force = StaticInitializedHydraulicForce()
    actuator.RegisterForceFunctor(actuator._hydraulic_force)
    system.AddLink(actuator)
    return actuator


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0.0, -GRAVITY, 0.0))
    ground = make_ground(system)
    arm = make_arm(system)
    hinge = add_hinge(system, arm, ground)
    actuator = add_actuator(system, arm, ground)
    visual = HydraulicVisual(system)
    items = {"ground": ground, "arm": arm, "hinge": hinge, "actuator": actuator, "visual": visual}
    update_visuals(system, items)
    return system, items


def actuator_points(items: dict) -> tuple[chrono.ChVector3d, chrono.ChVector3d]:
    return items["actuator"].GetPoint2Abs(), items["actuator"].GetPoint1Abs()


def update_visuals(system: chrono.ChSystemNSC, items: dict) -> None:
    point_ground, point_rod = actuator_points(items)
    items["visual"].update(point_ground, point_rod, actuator_target_length(system.GetChTime()))


def diagnostics(system: chrono.ChSystemNSC, items: dict) -> dict:
    actuator = items["actuator"]
    force_law = actuator._hydraulic_force
    arm = items["arm"]
    angle = arm.GetRot().GetCardanAnglesXYZ().z
    target = actuator_target_length(system.GetChTime())
    length = actuator.GetLength()
    length_error = target - length
    solution_norm = math.sqrt(angle * angle + length * length) + 1.0e-6 * math.sqrt(
        force_law.pressures[0] * force_law.pressures[0] + force_law.pressures[1] * force_law.pressures[1]
    )
    return {
        "angle_z": angle,
        "length": length,
        "target": target,
        "length_error": length_error,
        "force": actuator.GetForce(),
        "static_force": force_law.static_force,
        "pressures": force_law.pressures,
        "valves": force_law.valves,
        "solution_norm": solution_norm,
        "arm_speed": arm.GetPosDt().Length(),
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_force = 0.0
    max_error = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration:
        update_visuals(system, items)
        state = diagnostics(system, items)
        max_force = max(max_force, abs(state["force"]))
        max_error = max(max_error, abs(state["length_error"]))
        max_speed = max(max_speed, state["arm_speed"])
        system.DoStepDynamics(step)
    update_visuals(system, items)
    state = diagnostics(system, items)
    state["max_abs_force"] = max(max_force, abs(state["force"]))
    state["max_abs_length_error"] = max(max_error, abs(state["length_error"]))
    state["max_arm_speed"] = max(max_speed, state["arm_speed"])
    return system, items, state


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    p_head, p_rod = state["pressures"]
    valve_head, valve_rod = state["valves"]
    print(
        f"t={system.GetChTime():.4f} "
        f"angle_z={state['angle_z']:+.8f} "
        f"length={state['length']:+.8f} "
        f"target={state['target']:+.8f} "
        f"length_error={state['length_error']:+.8e} "
        f"force={state['force']:+.8f} "
        f"static_force={state['static_force']:+.8f} "
        f"max_abs_force={state['max_abs_force']:+.8f} "
        f"pressures=({p_head:+.3f},{p_rod:+.3f}) "
        f"valves=({valve_head:+.6f},{valve_rod:+.6f}) "
        f"solution_norm={state['solution_norm']:+.9f} "
        f"max_abs_length_error={state['max_abs_length_error']:+.8e} "
        f"max_arm_speed={state['max_arm_speed']:+.8f} "
        f"area={PISTON_AREA:+.4f} bodies={state['bodies']} visible_bodies={state['bodies']} "
        f"links={state['links']} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono static-preloaded hydraulic actuator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.85, -1.25, 0.95), chrono.ChVector3d(0.32, -0.02, 0.0))
    vis.AddTypicalLights()

    max_force = 0.0
    max_error = 0.0
    max_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system, items)
        state = diagnostics(system, items)
        max_force = max(max_force, abs(state["force"]))
        max_error = max(max_error, abs(state["length_error"]))
        max_speed = max(max_speed, state["arm_speed"])
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            state = diagnostics(system, items)
            state["max_abs_force"] = max_force
            state["max_abs_length_error"] = max_error
            state["max_arm_speed"] = max_speed
            print_state(system, state)
            next_log += 0.2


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

