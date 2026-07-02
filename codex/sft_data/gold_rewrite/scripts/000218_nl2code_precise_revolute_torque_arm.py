#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono


TORQUE_Z = 1.0
INERTIA_Z = 1.0
STEP = 1.0e-3


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed revolute support")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    arm = chrono.ChBody()
    arm.SetName("torque-driven revolute arm")
    arm.SetMass(1.0)
    arm.SetInertiaXX(vec(1.0, 1.0, INERTIA_Z))
    arm.SetPos(vec(0, 0, 0))
    arm.EnableCollision(False)

    arm_shape = chrono.ChVisualShapeBox(0.72, 0.08, 0.08)
    arm_shape.SetColor(color(0.14, 0.38, 0.90))
    arm.AddVisualShape(arm_shape, chrono.ChFramed(vec(0.36, 0, 0)))

    hub = chrono.ChVisualShapeCylinder(0.10, 0.08)
    hub.SetColor(color(0.08, 0.08, 0.08))
    arm.AddVisualShape(hub, chrono.ChFramed(vec(0, 0, 0), chrono.Q_ROTATE_Y_TO_Z))

    tip = chrono.ChVisualShapeSphere(0.055)
    tip.SetColor(color(0.92, 0.22, 0.10))
    arm.AddVisualShape(tip, chrono.ChFramed(vec(0.74, 0, 0)))
    system.AddBody(arm)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("revolute z joint with constant torque")
    joint.Initialize(arm, ground, chrono.ChFramed(vec(0, 0, 0), chrono.QUNIT))
    joint.ForceRz().SetActive(True)
    joint.ForceRz().SetActuatorForceTorque(TORQUE_Z)
    system.AddLink(joint)
    return system, arm, joint


def simulate(duration: float, step: float):
    system, arm, joint = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, arm, joint


def print_diagnostics(system, arm, joint) -> None:
    angle_z = arm.GetRot().GetCardanAnglesXYZ().z
    omega_z = arm.GetAngVelLocal().z
    expected_omega = TORQUE_Z / INERTIA_Z * system.GetChTime()
    print(
        f"t={system.GetChTime():.4f} rz={angle_z:+.8f} wz={omega_z:+.8f} "
        f"expected_wz={expected_omega:+.8f} torque_z={TORQUE_Z:.3f} inertia_z={INERTIA_Z:.3f} "
        f"bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _arm, _joint = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono revolute-Z torque arm")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.65, 0.55, 1.75), vec(0.25, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        print_diagnostics(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
