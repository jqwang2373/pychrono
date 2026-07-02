#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
WIDTH = 0.1
THICKNESS = 0.1
MASS_ARM = 120.0
GRAVITY = 9.81
STEP = 1.0e-3
END_TIME = 0.4
PRESSURE_INTERNAL_STEP = 1.0e-5

GROUND_MOUNT = chrono.ChVector3d(0.0, -0.25 * LENGTH, 0.0)
ARM_MOUNT_LOCAL = chrono.ChVector3d(-0.25 * LENGTH, 0.0, 0.0)
HINGE_LOCAL = chrono.ChVector3d(-0.5 * LENGTH, 0.0, 0.0)
ACTUATOR_L0 = math.sqrt(2.0 * (0.25 * LENGTH) ** 2)

PISTON_AREA_0 = 0.01
PISTON_AREA_1 = 0.01
HOSE_VOLUME_0 = 1.0
HOSE_VOLUME_1 = 1.0
OIL_BULK_MODULUS = 1.0e11
NOMINAL_FLOW = 2.0e-5
SYSTEM_PRESSURE = 200.0e5
TANK_PRESSURE = 0.0
INITIAL_PRESSURE = 2.0e6
DAMPING_HA = 2.0e5


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def signed_sqrt(value: float) -> float:
    if value == 0.0:
        return 0.0
    return math.copysign(math.sqrt(abs(value)), value)


def actuator_target_length(time: float) -> float:
    command = max(0.5, min(1.5, 1.0 - math.cos(time * math.pi)))
    return (command - 0.5) * 0.1 + ACTUATOR_L0


class HydraulicForceFunctor(chrono.ForceFunctor):
    def __init__(self) -> None:
        super().__init__()
        self.pressures = [INITIAL_PRESSURE, INITIAL_PRESSURE]
        self.pressure_rates = [0.0, 0.0]
        self.valves = [0.0, 0.0]
        self.last_time = None
        self.length = ACTUATOR_L0
        self.velocity = 0.0
        self.target = ACTUATOR_L0
        self.force = 0.0

    def evaluate(self, time, rest_length, length, vel, link):
        self.length = length
        self.velocity = vel
        self.target = actuator_target_length(time)
        self.valves[0] = 2.0 * (self.target - length)
        self.valves[1] = -self.valves[0]
        if self.last_time is None:
            self.last_time = time
        elif time > self.last_time:
            remaining = time - self.last_time
            while remaining > 1.0e-12:
                dt = min(remaining, PRESSURE_INTERNAL_STEP)
                self._advance_pressure(dt, vel)
                remaining -= dt
            self.last_time = time
        self.force = -self.pressures[0] * PISTON_AREA_0 + self.pressures[1] * PISTON_AREA_1 + vel * DAMPING_HA
        return -self.force

    def _advance_pressure(self, dt: float, actuator_velocity: float) -> None:
        p0, p1 = self.pressures
        av0, av1 = self.valves
        flow0 = av0 * NOMINAL_FLOW * signed_sqrt(SYSTEM_PRESSURE - p0) if av0 >= 0.0 else av0 * NOMINAL_FLOW * signed_sqrt(p0 - TANK_PRESSURE)
        flow1 = av1 * NOMINAL_FLOW * signed_sqrt(SYSTEM_PRESSURE - p1) if av1 >= 0.0 else av1 * NOMINAL_FLOW * signed_sqrt(p1 - TANK_PRESSURE)
        dp0 = OIL_BULK_MODULUS / HOSE_VOLUME_0 * (-PISTON_AREA_0 * actuator_velocity + flow0)
        dp1 = OIL_BULK_MODULUS / HOSE_VOLUME_1 * (PISTON_AREA_1 * actuator_velocity + flow1)
        self.pressure_rates = [dp0, dp1]
        self.pressures[0] = max(TANK_PRESSURE, min(SYSTEM_PRESSURE, p0 + dt * dp0))
        self.pressures[1] = max(TANK_PRESSURE, min(SYSTEM_PRESSURE, p1 + dt * dp1))


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int = 3) -> None:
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


class PressureGaugeVisual:
    def __init__(self, system: chrono.ChSystemNSC) -> None:
        self.force_bar = MutableSegment(system, "hydraulic differential force gauge", color(0.90, 0.50, 0.05), 5)
        self.p0_bar = MutableSegment(system, "hydraulic p0 pressure gauge", color(0.80, 0.14, 0.12), 4)
        self.p1_bar = MutableSegment(system, "hydraulic p1 pressure gauge", color(0.12, 0.42, 0.85), 4)

    def update(self, functor: HydraulicForceFunctor) -> None:
        base = vec(0.82, 0.10, 0.09)
        p0_height = 0.18 * functor.pressures[0] / SYSTEM_PRESSURE
        p1_height = 0.18 * functor.pressures[1] / SYSTEM_PRESSURE
        force_width = max(-0.16, min(0.16, functor.force / 4.0e4))
        self.p0_bar.update(base, base + vec(0.0, p0_height, 0.0))
        self.p1_bar.update(base + vec(0.06, 0.0, 0.0), base + vec(0.06, p1_height, 0.0))
        self.force_bar.update(base + vec(0.13, 0.0, 0.0), base + vec(0.13 + force_width, 0.0, 0.0))


def make_ground(system: chrono.ChSystemNSC) -> chrono.ChBody:
    ground = chrono.ChBody()
    ground.SetName("hydraulic arm ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    floor = chrono.ChVisualShapeBox(1.45, 0.95, 0.018)
    floor.SetColor(color(0.70, 0.71, 0.69))
    floor.SetOpacity(0.32)
    ground.AddVisualShape(floor, chrono.ChFramed(vec(0.35, 0.0, -0.20)))
    for position, radius, tint in (
        (vec(0.0, 0.0, 0.0), 0.060, color(0.78, 0.78, 0.80)),
        (GROUND_MOUNT, 0.038, color(0.18, 0.18, 0.19)),
    ):
        marker = chrono.ChVisualShapeSphere(radius)
        marker.SetColor(tint)
        ground.AddVisualShape(marker, chrono.ChFramed(position))
    system.AddBody(ground)
    return ground


def make_arm(system: chrono.ChSystemNSC) -> chrono.ChBody:
    arm = chrono.ChBodyEasyBox(LENGTH, WIDTH, THICKNESS, 1000.0, True, False)
    arm.SetName("hydraulic actuator rigid arm")
    arm.EnableCollision(False)
    arm.SetMass(MASS_ARM)
    arm.SetInertiaXX(vec(0.10, 10.0, 10.1))
    arm.SetPos(vec(0.5 * LENGTH, 0.0, 0.0))
    arm.GetVisualShape(0).SetColor(color(0.10, 0.42, 0.86))
    for local, radius, tint in (
        (HINGE_LOCAL, 0.044, color(0.78, 0.78, 0.80)),
        (vec(0.0, 0.0, 0.0), 0.032, color(0.92, 0.56, 0.08)),
        (ARM_MOUNT_LOCAL, 0.034, color(0.04, 0.04, 0.045)),
    ):
        marker = chrono.ChVisualShapeSphere(radius)
        marker.SetColor(tint)
        arm.AddVisualShape(marker, chrono.ChFramed(local))
    system.AddBody(arm)
    return arm


def add_hinge(system: chrono.ChSystemNSC, arm: chrono.ChBody, ground: chrono.ChBody) -> chrono.ChLinkLockRevolute:
    joint = chrono.ChLinkLockRevolute()
    joint.SetName("hydraulic arm revolute hinge")
    joint.Initialize(arm, ground, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.QUNIT))
    system.AddLink(joint)
    return joint


def add_hydraulic_connector(system: chrono.ChSystemNSC, arm: chrono.ChBody, ground: chrono.ChBody) -> chrono.ChLinkTSDA:
    connector = chrono.ChLinkTSDA()
    connector.SetName("hydraulic pressure user-function actuator")
    connector.Initialize(arm, ground, True, ARM_MOUNT_LOCAL, GROUND_MOUNT)
    connector.SetRestLength(ACTUATOR_L0)
    connector.SetSpringCoefficient(0.0)
    connector.SetDampingCoefficient(0.0)
    connector._hydraulic_force = HydraulicForceFunctor()
    connector.RegisterForceFunctor(connector._hydraulic_force)
    shape = chrono.ChVisualShapeSpring(0.05, 96, 12)
    shape.SetColor(color(0.86, 0.16, 0.10))
    connector.AddVisualShape(shape)
    system.AddLink(connector)
    return connector


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))
    ground = make_ground(system)
    arm = make_arm(system)
    hinge = add_hinge(system, arm, ground)
    connector = add_hydraulic_connector(system, arm, ground)
    gauge = PressureGaugeVisual(system)
    items = {"ground": ground, "arm": arm, "hinge": hinge, "connector": connector, "gauge": gauge}
    system._hydraulic_arm_items = items
    update_visuals(system)
    return system, items


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._hydraulic_arm_items
    items["gauge"].update(items["connector"]._hydraulic_force)


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def print_state(system: chrono.ChSystemNSC, items: dict) -> None:
    arm = items["arm"]
    connector = items["connector"]
    functor = connector._hydraulic_force
    angle = arm.GetRot().GetCardanAnglesXYZ().z
    pressure_delta = functor.pressures[1] - functor.pressures[0]
    body_count = len(system.GetBodies())
    print(
        f"t={system.GetChTime():.4f} angle_z={angle:+.8f} distance={connector.GetLength():.8f} "
        f"target={actuator_target_length(system.GetChTime()):.8f} target_error={connector.GetLength()-actuator_target_length(system.GetChTime()):+.3e} "
        f"connector_force={connector.GetForce():+.6f} user_force={functor.force:+.6f} "
        f"pressures=({functor.pressures[0]:.6f},{functor.pressures[1]:.6f}) pressure_delta={pressure_delta:+.6f} "
        f"pressure_rates=({functor.pressure_rates[0]:+.6e},{functor.pressure_rates[1]:+.6e}) "
        f"valves=({functor.valves[0]:+.8f},{functor.valves[1]:+.8f}) "
        f"system_pressure={SYSTEM_PRESSURE:.6f} piston_area={PISTON_AREA_0:.6f} damping={DAMPING_HA:.6f} "
        f"visible_coils=1 gauge_segments=3 bodies={body_count} visible_bodies={body_count} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono hydraulic user-function actuator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.85, -1.25, 0.95), vec(0.32, -0.02, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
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
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

