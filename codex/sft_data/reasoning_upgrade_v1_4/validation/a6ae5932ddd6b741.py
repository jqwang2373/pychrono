#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


OUTSIDE_DIAMETER = 0.080
BORE_DIAMETER = 0.050
WIDTH = 0.016
N_BALLS = 14
RADIUS_CAGE = 0.0325
RADIUS_BALL = 0.00873 / 2.0
INNER_RING_RADIUS = 0.5 * BORE_DIAMETER
OUTER_RING_RADIUS = 0.5 * OUTSIDE_DIAMETER
SHAFT_RADIUS = 0.5 * BORE_DIAMETER
SHAFT_LENGTH = 0.120
OMEGA_SHAFT = 2.0 * math.pi * 2.0
CAGE_SPEED_RATIO = 0.42
STEP = 1.0e-3


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def force_z(time: float) -> float:
    return min(0.0, -200.0 + 200.0 * max(time, 0.0))


def torque_x(time: float) -> float:
    max_torque = 8.0
    if time < 1.0:
        return max_torque * time
    if time < 2.0:
        return max_torque * (2.0 - time)
    return 0.0


def marker(radius: float, tint: chrono.ChColor) -> chrono.ChVisualShapeSphere:
    shape = chrono.ChVisualShapeSphere(radius)
    shape.SetColor(tint)
    return shape


def add_ring_beads(body: chrono.ChBody, ring_radius: float, bead_radius: float, z_offset: float, tint: chrono.ChColor, count: int) -> None:
    for i in range(count):
        angle = 2.0 * math.pi * i / count
        body.AddVisualShape(marker(bead_radius, tint), chrono.ChFramed(vec(ring_radius * math.cos(angle), ring_radius * math.sin(angle), z_offset)))


def add_ring_visuals(body: chrono.ChBody, inner: bool) -> None:
    if inner:
        tint = color(0.12, 0.42, 0.85)
        add_ring_beads(body, INNER_RING_RADIUS, 0.0015, -0.5 * WIDTH, tint, 44)
        add_ring_beads(body, INNER_RING_RADIUS, 0.0015, 0.5 * WIDTH, tint, 44)
        add_ring_beads(body, INNER_RING_RADIUS + 0.004, 0.0012, 0, tint, 44)
    else:
        tint = color(0.40, 0.40, 0.42)
        add_ring_beads(body, OUTER_RING_RADIUS, 0.0018, -0.5 * WIDTH, tint, 60)
        add_ring_beads(body, OUTER_RING_RADIUS, 0.0018, 0.5 * WIDTH, tint, 60)
        add_ring_beads(body, OUTER_RING_RADIUS - 0.004, 0.0014, 0, tint, 60)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    background = chrono.ChBodyEasyBox(0.13, 0.006, 0.16, 1000.0, True, False)
    background.SetName("single ball bearing background plate")
    background.SetFixed(True)
    background.SetPos(vec(0, -0.055, -0.012))
    background.GetVisualShape(0).SetColor(color(0.82, 0.82, 0.78))
    background.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(background)

    outer_ring = chrono.ChBody()
    outer_ring.SetName("fixed outer bearing ring")
    outer_ring.SetFixed(True)
    outer_ring.EnableCollision(False)
    add_ring_visuals(outer_ring, inner=False)
    for x in (-0.6 * OUTSIDE_DIAMETER, 0.6 * OUTSIDE_DIAMETER):
        outer_ring.AddVisualShape(marker(0.006, color(0.58, 0.34, 0.16)), chrono.ChFramed(vec(x, 0, 0)))
    system.AddBody(outer_ring)

    shaft = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, SHAFT_RADIUS, SHAFT_LENGTH, 7800.0, True, False)
    shaft.SetName("rotating inner bearing shaft")
    shaft.SetFixed(True)
    shaft.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    add_ring_visuals(shaft, inner=True)
    system.AddBody(shaft)

    cage = chrono.ChBody()
    cage.SetName("bearing cage")
    cage.SetFixed(True)
    cage.EnableCollision(False)
    add_ring_beads(cage, RADIUS_CAGE, 0.0012, 0, color(0.95, 0.64, 0.16), N_BALLS)
    system.AddBody(cage)

    balls = []
    for i in range(N_BALLS):
        ball = chrono.ChBodyEasySphere(RADIUS_BALL * 1.01, 7800.0, True, False)
        ball.SetName(f"bearing ball {i + 1:02d}")
        ball.SetFixed(True)
        ball.GetVisualShape(0).SetColor(color(0.88, 0.88, 0.86))
        ball.AddVisualShape(marker(0.0013, color(0.12, 0.12, 0.12)), chrono.ChFramed(vec(RADIUS_BALL, 0, 0)))
        system.AddBody(ball)
        balls.append(ball)

    force_marker = chrono.ChBodyEasyBox(0.010, 0.010, 0.050, 1000.0, True, False)
    force_marker.SetName("bearing axial force marker")
    force_marker.SetFixed(True)
    force_marker.SetPos(vec(0.058, 0, 0.035))
    force_marker.GetVisualShape(0).SetColor(color(0.90, 0.18, 0.12))
    system.AddBody(force_marker)

    system._bearing_items = {"shaft": shaft, "cage": cage, "balls": balls}
    update_bearing_kinematics(system)
    return system, shaft, outer_ring, cage, balls


def update_bearing_kinematics(system: chrono.ChSystemNSC) -> None:
    items = system._bearing_items
    time = system.GetChTime()
    shaft_angle = OMEGA_SHAFT * time
    cage_angle = CAGE_SPEED_RATIO * shaft_angle
    ball_spin = -OMEGA_SHAFT * SHAFT_RADIUS / RADIUS_BALL
    items["shaft"].SetRot(chrono.QuatFromAngleZ(shaft_angle))
    items["shaft"].SetAngVelParent(vec(0, 0, OMEGA_SHAFT))
    items["cage"].SetRot(chrono.QuatFromAngleZ(cage_angle))
    items["cage"].SetAngVelParent(vec(0, 0, CAGE_SPEED_RATIO * OMEGA_SHAFT))
    for i, ball in enumerate(items["balls"]):
        angle = cage_angle + 2.0 * math.pi * i / N_BALLS
        tangent = vec(-math.sin(angle), math.cos(angle), 0)
        ball.SetPos(vec(RADIUS_CAGE * math.cos(angle), RADIUS_CAGE * math.sin(angle), 0))
        ball.SetRot(chrono.QuatFromAngleAxis(ball_spin * time, tangent) * chrono.QuatFromAngleZ(angle))
        ball.SetPosDt(vec(-CAGE_SPEED_RATIO * OMEGA_SHAFT * RADIUS_CAGE * math.sin(angle), CAGE_SPEED_RATIO * OMEGA_SHAFT * RADIUS_CAGE * math.cos(angle), 0))
        ball.SetAngVelParent(vec(tangent.x * ball_spin, tangent.y * ball_spin, 0))


def simulate(duration: float, step: float):
    system, shaft, outer_ring, cage, balls = build_system()
    max_sample_speed = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_bearing_kinematics(system)
        max_sample_speed = max(max_sample_speed, balls[0].GetPosDt().Length())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_bearing_kinematics(system)
    max_sample_speed = max(max_sample_speed, balls[0].GetPosDt().Length())
    return system, shaft, outer_ring, cage, balls, max_sample_speed


def print_state(system: chrono.ChSystemNSC, shaft, outer_ring, cage, balls, max_sample_speed: float) -> None:
    sample = balls[0]
    pos = sample.GetPos()
    speed = sample.GetPosDt().Length()
    time = system.GetChTime()
    shaft_angle = OMEGA_SHAFT * time
    cage_angle = CAGE_SPEED_RATIO * shaft_angle
    ball_spin = -OMEGA_SHAFT * SHAFT_RADIUS / RADIUS_BALL
    body_count = system.GetNumBodies()
    print(
        f"t={time:.4f} shaft_angle={shaft_angle:+.8f} cage_angle={cage_angle:+.8f} "
        f"shaft_wz={OMEGA_SHAFT:+.8f} ball_spin={ball_spin:+.8f} "
        f"sample_ball=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) sample_speed={speed:+.8f} "
        f"max_sample_speed={max_sample_speed:+.8f} force_z={force_z(time):+.8f} torque_x={torque_x(time):+.8f} "
        f"balls={len(balls)} outer_radius={OUTER_RING_RADIUS:.6f} inner_radius={INNER_RING_RADIUS:.6f} "
        f"cage_radius={RADIUS_CAGE:.6f} ball_radius={RADIUS_BALL:.6f} bodies={body_count} "
        f"visible_bodies={body_count} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, shaft, outer_ring, cage, balls = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono single ball bearing test")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.13, -0.18, 0.13), vec(0, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_bearing_kinematics(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.5)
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

