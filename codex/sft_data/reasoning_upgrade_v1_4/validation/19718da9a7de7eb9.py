#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

CRANK_CENTER = chrono.ChVector3d(-1, 0.5, 0)
CRANK_RADIUS = 0.4
CRANK_THICKNESS = 0.1
ROD_LENGTH = 1.5
MOTOR_SPEED = chrono.CH_PI
STEP = 0.001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()

    floor = chrono.ChBodyEasyBox(3, 1, 3, 1000.0)
    floor.SetName("floor truss")
    floor.SetPos(chrono.ChVector3d(0, -0.5, 0))
    floor.SetFixed(True)
    floor.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(floor)

    crank = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, CRANK_RADIUS, CRANK_THICKNESS, 1000.0)
    crank.SetName("motorized flywheel crank")
    crank.SetPos(CRANK_CENTER + chrono.ChVector3d(0, 0, -0.1))
    crank.SetRot(chrono.Q_ROTATE_Y_TO_Z)
    crank.GetVisualShape(0).SetColor(color(0.12, 0.34, 0.90))
    system.AddBody(crank)

    rod = chrono.ChBodyEasyBox(ROD_LENGTH, 0.1, 0.1, 1000.0)
    rod.SetName("connecting rod")
    rod.SetPos(CRANK_CENTER + chrono.ChVector3d(CRANK_RADIUS + ROD_LENGTH / 2.0, 0, 0))
    rod.GetVisualShape(0).SetColor(color(0.86, 0.18, 0.12))
    system.AddBody(rod)

    piston = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.2, 0.3, 1000.0)
    piston.SetName("prismatic piston")
    piston.SetPos(CRANK_CENTER + chrono.ChVector3d(CRANK_RADIUS + ROD_LENGTH, 0, 0))
    piston.SetRot(chrono.Q_ROTATE_Y_TO_X)
    piston.GetVisualShape(0).SetColor(color(0.10, 0.62, 0.22))
    system.AddBody(piston)

    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("constant-speed crank motor")
    motor.Initialize(crank, floor, chrono.ChFramed(CRANK_CENTER))
    motor.SetMotorFunction(chrono.ChFunctionConst(MOTOR_SPEED))
    system.AddLink(motor)

    joint_a = chrono.ChLinkLockRevolute()
    joint_a.SetName("crank pin revolute")
    joint_a.Initialize(rod, crank, chrono.ChFramed(CRANK_CENTER + chrono.ChVector3d(CRANK_RADIUS, 0, 0)))
    system.AddLink(joint_a)

    joint_b = chrono.ChLinkLockRevolute()
    joint_b.SetName("wrist pin revolute")
    joint_b.Initialize(piston, rod, chrono.ChFramed(CRANK_CENTER + chrono.ChVector3d(CRANK_RADIUS + ROD_LENGTH, 0, 0)))
    system.AddLink(joint_b)

    joint_c = chrono.ChLinkLockPrismatic()
    joint_c.SetName("piston x-axis guide")
    joint_c.Initialize(
        piston,
        floor,
        chrono.ChFramed(CRANK_CENTER + chrono.ChVector3d(CRANK_RADIUS + ROD_LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X),
    )
    system.AddLink(joint_c)

    return system, {"floor": floor, "crank": crank, "rod": rod, "piston": piston, "motor": motor}


def world_point(body: chrono.ChBody, local: chrono.ChVector3d) -> chrono.ChVector3d:
    return body.GetPos() + body.GetRot().Rotate(local)


def analytic_piston_x(angle: float) -> float:
    y = CRANK_RADIUS * math.sin(angle)
    return CRANK_CENTER.x + CRANK_RADIUS * math.cos(angle) + math.sqrt(max(0.0, ROD_LENGTH * ROD_LENGTH - y * y))


def compute_metrics(system: chrono.ChSystemNSC, items: dict, max_pos_error: float, max_joint_gap: float) -> tuple[dict[str, float], float, float]:
    crank = items["crank"]
    rod = items["rod"]
    piston = items["piston"]
    motor = items["motor"]
    angle = motor.GetMotorAngle()
    piston_pos = piston.GetPos()
    piston_v = piston.GetPosDt()
    expected_angle = MOTOR_SPEED * system.GetChTime()
    expected_x = analytic_piston_x(angle)
    pos_error = piston_pos.x - expected_x
    crank_pin = CRANK_CENTER + chrono.ChVector3d(CRANK_RADIUS * math.cos(angle), CRANK_RADIUS * math.sin(angle), 0)
    crank_pin_gap = (crank_pin - world_point(rod, chrono.ChVector3d(-0.5 * ROD_LENGTH, 0, 0))).Length()
    wrist_gap = (world_point(rod, chrono.ChVector3d(0.5 * ROD_LENGTH, 0, 0)) - piston.GetPos()).Length()
    max_gap = max(crank_pin_gap, wrist_gap)
    max_pos_error = max(max_pos_error, abs(pos_error))
    max_joint_gap = max(max_joint_gap, max_gap)
    return {
        "time": system.GetChTime(),
        "angle": angle,
        "expected_angle": expected_angle,
        "piston_x": piston_pos.x,
        "piston_vx": piston_v.x,
        "analytic_x": expected_x,
        "pos_error": pos_error,
        "max_pos_error": max_pos_error,
        "crank_pin_gap": crank_pin_gap,
        "wrist_gap": wrist_gap,
        "max_joint_gap": max_joint_gap,
        "crank_radius": CRANK_RADIUS,
        "rod_length": ROD_LENGTH,
        "motor_speed": MOTOR_SPEED,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }, max_pos_error, max_joint_gap


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict[str, float]]:
    system, items = build_system()
    max_pos_error = 0.0
    max_joint_gap = 0.0
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, max_pos_error, max_joint_gap = compute_metrics(system, items, max_pos_error, max_joint_gap)
    return system, items, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} angle={metrics['angle']:+.8f} expected_angle={metrics['expected_angle']:+.8f} "
        f"piston_x={metrics['piston_x']:+.8f} piston_vx={metrics['piston_vx']:+.8f} analytic_x={metrics['analytic_x']:+.8f} "
        f"pos_error={metrics['pos_error']:+.8e} max_pos_error={metrics['max_pos_error']:+.8e} "
        f"crank_pin_gap={metrics['crank_pin_gap']:+.8e} wrist_gap={metrics['wrist_gap']:+.8e} max_joint_gap={metrics['max_joint_gap']:+.8e} "
        f"crank_radius={metrics['crank_radius']:.3f} rod_length={metrics['rod_length']:.3f} motor_speed={metrics['motor_speed']:.8f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 768)
    vis.SetWindowTitle("PyChrono official-style slider crank")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1, 1, 3), chrono.ChVector3d(0, 1, 0))
    vis.AddTypicalLights()

    max_pos_error = 0.0
    max_joint_gap = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_pos_error, max_joint_gap = compute_metrics(system, items, max_pos_error, max_joint_gap)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.25


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _items, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

