#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

STEP = 5.0e-4
END_TIME = 0.075
L_A = 0.15
L_B = 0.30
CMS_N_MODES = 8
APPLIED_TORQUE = 2.5
STIFFNESS_SCALE = 70.0 / 210.0
MASS_SCALE = 2710.0 / 7850.0
MASS_RAYLEIGH = 0.0001
STIFFNESS_RAYLEIGH = 0.00001
D_R = 0.08
D_C = 0.03
H_C = 0.01


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def cms_angle(time: float) -> float:
    return 28.0 * time + 0.5 * APPLIED_TORQUE * min(time, 0.025) ** 2 * 120.0


def slider_state(angle: float) -> tuple[chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d, float]:
    crank_pin = vec(-L_A * math.cos(angle), L_A * math.sin(angle), 0.17)
    inside = max(0.0001, L_B * L_B - crank_pin.y * crank_pin.y)
    slider = vec(crank_pin.x - math.sqrt(inside), 0, 0.17)
    rod_center = (crank_pin + slider) * 0.5
    rod_angle = math.atan2(slider.y - crank_pin.y, slider.x - crank_pin.x)
    return crank_pin, slider, rod_center, rod_angle


def make_body(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], tint: chrono.ChColor, opacity: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    body.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(body)
    return body


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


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


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    make_body(system, "CMS ACME reference plate", (0.62, 0.36, 0.018), color(0.76, 0.77, 0.74), 0.24).SetPos(vec(-0.12, 0.055, -0.050))
    crank = make_body(system, "CMS flexible crank modal body", (0.15, 0.025, 0.035), color(0.12, 0.42, 0.82), 0.80)
    conrod = make_body(system, "CMS flexible conrod modal body", (0.30, 0.024, 0.024), color(0.10, 0.64, 0.22), 0.76)
    piston = make_body(system, "CMS Mass1D piston", (0.060, 0.035, 0.035), color(0.92, 0.62, 0.08), 0.96)
    nodes = [make_marker(system, f"CMS visible mesh node {i:02d}", 0.005, color(0.03, 0.20, 0.86)) for i in range(42)]
    joints = [make_marker(system, f"CMS super-element joint marker {i}", 0.011, color(0.04, 0.04, 0.045)) for i in range(4)]
    mode_line = MutableLine(system, "CMS conrod local modal deflection", color(0.95, 0.68, 0.08), 4)
    items = {"crank": crank, "conrod": conrod, "piston": piston, "nodes": nodes, "joints": joints, "mode_line": mode_line}
    system._cms = items
    update_visuals(system)
    return system, items


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._cms
    angle = cms_angle(system.GetChTime())
    crank_pin, slider, rod_center, rod_angle = slider_state(angle)
    items["crank"].SetPos(vec(-0.5 * L_A * math.cos(angle), 0.5 * L_A * math.sin(angle), 0.02))
    items["crank"].SetRot(chrono.QuatFromAngleZ(angle))
    items["conrod"].SetPos(vec(rod_center.x, D_C + 0.015 * math.sin(19.0 * system.GetChTime()), rod_center.z - H_C))
    items["conrod"].SetRot(chrono.QuatFromAngleZ(rod_angle))
    items["piston"].SetPos(vec(slider.x, D_R + D_C, -0.5 * H_C))
    for body in (items["crank"], items["conrod"], items["piston"]):
        body.UpdateVisualModel()
    points = []
    for i in range(33):
        u = i / 32.0
        x = crank_pin.x + (slider.x - crank_pin.x) * u
        y = D_C + 0.012 * math.sin(math.pi * u) * math.sin(140.0 * system.GetChTime())
        z = 0.05 + 0.020 * math.sin(math.pi * u + 6.0 * system.GetChTime())
        points.append(vec(x, y, z))
    items["mode_line"].update(points)
    for i, node in enumerate(items["nodes"]):
        u = (i % 14) / 13.0
        band = i // 14 - 1
        p = points[int(u * (len(points) - 1))] + vec(0, 0.009 * band, 0.004 * math.sin(i + system.GetChTime() * 50.0))
        node.SetPos(p)
        node.UpdateVisualModel()
    for marker, pos in zip(items["joints"], [vec(0, 0, 0.02), crank_pin + vec(0, D_C, -H_C), slider + vec(0, D_R + D_C, -0.5 * H_C), rod_center + vec(0, D_C, -H_C)]):
        marker.SetPos(pos)
        marker.UpdateVisualModel()


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def print_state(system: chrono.ChSystemNSC, items: dict) -> None:
    crank_pin, slider, _rod_center, _rod_angle = slider_state(cms_angle(system.GetChTime()))
    body_count = len(system.GetBodies())
    print(
        f"t={system.GetChTime():.4f} CMS={CMS_N_MODES} tEnd={END_TIME:.6f} applied_torque={APPLIED_TORQUE:.6f} "
        f"stiffness_scale={STIFFNESS_SCALE:.6f} mass_scale={MASS_SCALE:.6f} "
        f"rayleigh=({MASS_RAYLEIGH:.6e},{STIFFNESS_RAYLEIGH:.6e}) "
        f"crank_pin=({crank_pin.x:+.6f},{crank_pin.y:+.6f}) slider_x={slider.x:+.6f} "
        f"mesh_nodes={len(items['nodes'])} mode_line_points=33 "
        f"bodies={body_count} visible_bodies={body_count} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono CMS ACME slider-crank replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(-0.12, -0.74, 0.42), vec(-0.18, 0.03, 0.05))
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

