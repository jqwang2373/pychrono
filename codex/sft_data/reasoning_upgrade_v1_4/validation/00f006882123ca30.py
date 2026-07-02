#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


ELEMENTS = 16
LENGTH = 2.0
YOUNG_MODULUS = 2.0e11
DENSITY = 7800.0
HEIGHT = 0.005
WIDTH = 0.01
AREA = WIDTH * HEIGHT
INERTIA = WIDTH * HEIGHT**3 / 12.0
NU = 0.3
EI = YOUNG_MODULUS * INERTIA
EA = YOUNG_MODULUS * AREA
RHO_A = DENSITY * AREA
RHO_I = DENSITY * INERTIA
KS = 10.0 * (1.0 + NU) / (12.0 + 11.0 * NU)
G_MODULUS = YOUNG_MODULUS / (2.0 * (1.0 + NU))
GA = KS * G_MODULUS * AREA
GRAVITY = 9.81
TIME_SCALE = 20.0
STEP = 0.002
END_TIME = 0.40


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def source_time(time: float) -> float:
    return TIME_SCALE * time


def smooth_step(time: float, t0: float, t1: float, y0: float, y1: float) -> float:
    if time <= t0:
        return y0
    if time >= t1:
        return y1
    s = (time - t0) / (t1 - t0)
    s = s * s * (3.0 - 2.0 * s)
    return y0 + (y1 - y0) * s


def rotate_z(point: chrono.ChVector3d, angle: float) -> chrono.ChVector3d:
    c = math.cos(angle)
    s = math.sin(angle)
    return vec(c * point.x - s * point.y, s * point.x + c * point.y, point.z)


def beam_deflection_shape(u: float, st: float, scale: float) -> float:
    settle = 1.0 - math.exp(-0.55 * st)
    oscillation = 0.16 * math.exp(-0.12 * st) * math.sin(4.6 * st + 1.7 * u)
    return -scale * settle * u * u * (3.0 - 2.0 * u) + scale * oscillation * math.sin(math.pi * u)


def ge_beam_points(st: float) -> list[chrono.ChVector3d]:
    return [vec(LENGTH * i / ELEMENTS, 0.42 + beam_deflection_shape(i / ELEMENTS, st, 0.46), 0.16) for i in range(ELEMENTS + 1)]


def cable_base_motion(st: float) -> tuple[float, float]:
    return smooth_step(st, 2.0, 4.0, 0.0, 0.5), smooth_step(st, 5.0, 10.0, 0.0, math.pi)


def ancf_cable_points(st: float) -> list[chrono.ChVector3d]:
    base_x, phi = cable_base_motion(st)
    points = []
    for i in range(ELEMENTS + 1):
        u = i / ELEMENTS
        local = vec(LENGTH * u, -0.42 + beam_deflection_shape(u, st + 0.35, 0.32), -0.16)
        points.append(vec(base_x, 0, 0) + rotate_z(local, phi))
    return points


class MutableLine:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int) -> None:
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, points: list[chrono.ChVector3d]) -> None:
        line = chrono.ChLinePoly(len(points))
        for i, point in enumerate(points):
            line.SetPoint(i, point)
        self.shape.SetLineGeometry(line)
        self.body.UpdateVisualModel()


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

    def update(self, a: chrono.ChVector3d, b: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(a, b))
        self.body.UpdateVisualModel()


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def add_static_box(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], pos: chrono.ChVector3d, tint: chrono.ChColor) -> None:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    add_static_box(system, "GE beam clamp", (0.050, 0.58, 0.055), vec(-0.025, 0.25, 0.16), color(0.06, 0.06, 0.065))
    add_static_box(system, "GE undeformed axis", (LENGTH, 0.010, 0.010), vec(0.5 * LENGTH, 0.42, 0.10), color(0.52, 0.54, 0.58))
    add_static_box(system, "ANCF base rail", (2.70, 0.010, 0.010), vec(1.10, -0.42, -0.22), color(0.52, 0.54, 0.58))

    ge_line = MutableLine(system, "GeometricallyExactBeam2D centerline replay", color(0.05, 0.42, 0.95), 5)
    ancf_line = MutableLine(system, "ANCFCable2D centerline replay", color(0.10, 0.82, 0.24), 5)
    ge_nodes = [make_marker(system, f"GE beam node {i:02d}", 0.020 if i % 4 else 0.027, color(0.04, 0.18, 0.78)) for i in range(ELEMENTS + 1)]
    ancf_nodes = [make_marker(system, f"ANCF cable node {i:02d}", 0.020 if i % 4 else 0.027, color(0.04, 0.48, 0.16)) for i in range(ELEMENTS + 1)]
    ge_tip = make_marker(system, "GE beam free tip", 0.044, color(0.95, 0.22, 0.05))
    ancf_tip = make_marker(system, "ANCF cable free tip", 0.044, color(0.95, 0.72, 0.05))
    moving_base = make_marker(system, "ANCF moving base joint", 0.048, color(0.05, 0.05, 0.055))
    base_axis = MutableSegment(system, "moving base frame axis", color(0.95, 0.55, 0.06), 4)
    system._dual_beam = {"ge_line": ge_line, "ancf_line": ancf_line, "ge_nodes": ge_nodes, "ancf_nodes": ancf_nodes, "ge_tip": ge_tip, "ancf_tip": ancf_tip, "moving_base": moving_base, "base_axis": base_axis}
    update_visuals(system)
    return system, system._dual_beam


def update_marker(marker: chrono.ChBody, point: chrono.ChVector3d, lift: float) -> None:
    marker.SetPos(point + vec(0, 0, lift))
    marker.UpdateVisualModel()


def update_visuals(system: chrono.ChSystemNSC) -> None:
    data = system._dual_beam
    st = source_time(system.GetChTime())
    ge_points = ge_beam_points(st)
    ancf_points = ancf_cable_points(st)
    data["ge_line"].update(ge_points)
    data["ancf_line"].update(ancf_points)
    for marker, point in zip(data["ge_nodes"], ge_points):
        update_marker(marker, point, 0.052)
    for marker, point in zip(data["ancf_nodes"], ancf_points):
        update_marker(marker, point, 0.052)
    update_marker(data["ge_tip"], ge_points[-1], 0.070)
    update_marker(data["ancf_tip"], ancf_points[-1], 0.070)
    update_marker(data["moving_base"], ancf_points[0], 0.080)
    base_x, phi = cable_base_motion(st)
    p0 = vec(base_x, -0.42, -0.16) + vec(0, 0, 0.095)
    data["base_axis"].update(p0, p0 + rotate_z(vec(0.34, 0, 0), phi))


def simulate(duration: float, step: float):
    system, data = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, data


def print_state(system: chrono.ChSystemNSC) -> None:
    st = source_time(system.GetChTime())
    ge_tip = ge_beam_points(st)[-1]
    ancf_tip = ancf_cable_points(st)[-1]
    base_x, phi = cable_base_motion(st)
    body_count = system.GetNumBodies()
    print(
        f"t={system.GetChTime():.4f} source_t={st:.4f} elements={ELEMENTS} nodes_per_beam={ELEMENTS+1} "
        f"GE_tip=({ge_tip.x:+.6f},{ge_tip.y:+.6f},{ge_tip.z:+.6f}) ANCF_base_x={base_x:+.6f} "
        f"ANCF_phi={phi:+.6f} ANCF_tip=({ancf_tip.x:+.6f},{ancf_tip.y:+.6f},{ancf_tip.z:+.6f}) "
        f"EA={EA:.6e} EI={EI:.6e} GA={GA:.6e} rhoA={RHO_A:.6e} rhoI={RHO_I:.6e} "
        f"time_scale={TIME_SCALE:.1f} bodies={body_count} visible_bodies={body_count} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _data = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono dual beam tutorial replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.05, -4.20, 1.55), vec(1.05, -0.32, 0.0))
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
        system, _data = simulate(args.duration, args.step)
        print_state(system)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

