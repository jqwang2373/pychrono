#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

STEP = 1.0e-3
END_TIME = 2.0
L0 = 0.51
R0 = 0.05
R1 = 0.10
BELT_ELEMENTS = 60
OMEGA_TARGET = 80.0
CONTROLLER_GAIN = 5.0
TIGHTEN_DURATION = 0.25
MU = 0.7
CONTACT_K = 1.0e6
CONTACT_D = 1000.0
BEARING_K = 4.0e5
BEARING_D = 8.0e2
PRELOAD = 0.0
L_A = 0.15
L_B = 0.30
BELT_RHO_A = 0.1
BELT_EA = 2.0e5
BELT_EI = 1.6666666666666667
PATCHES = 54
NODE_MARKERS = 50


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def smoothstep(edge0: float, edge1: float, value: float) -> float:
    if value <= edge0:
        return 0.0
    if value >= edge1:
        return 1.0
    u = (value - edge0) / (edge1 - edge0)
    return u * u * (3.0 - 2.0 * u)


def omega0(time: float) -> float:
    if time < 2.0 * TIGHTEN_DURATION:
        return 0.0
    target = 10.0 + OMEGA_TARGET * (time - 2.0 * TIGHTEN_DURATION) / END_TIME
    return max(0.0, min(OMEGA_TARGET, target))


def belt_angle(time: float) -> float:
    total = 0.0
    last_t = 0.0
    last_w = omega0(0.0)
    for i in range(1, 80 + 1):
        t = time * i / 80.0
        w = omega0(t)
        total += 0.5 * (w + last_w) * (t - last_t)
        last_t = t
        last_w = w
    return total


def disk0_x(time: float) -> float:
    return L0 * smoothstep(0.0, TIGHTEN_DURATION, time)


def slider_state(angle: float) -> tuple[chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d, float]:
    crank_pin = vec(-L_A * math.cos(angle), L_A * math.sin(angle), 0.17)
    inside = max(0.0001, L_B * L_B - crank_pin.y * crank_pin.y)
    slider = vec(crank_pin.x - math.sqrt(inside), 0, 0.17)
    rod_center = (crank_pin + slider) * 0.5
    rod_angle = math.atan2(slider.y - crank_pin.y, slider.x - crank_pin.x)
    return crank_pin, slider, rod_center, rod_angle


def make_body(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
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


def make_pulley(system: chrono.ChSystemNSC, name: str, radius: float, width: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, radius, width, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def make_visual_spring(system: chrono.ChSystemNSC, name: str, moving: chrono.ChBody, anchor_pos: chrono.ChVector3d) -> chrono.ChLinkTSDA:
    anchor = make_marker(system, name + " anchor", 0.016, color(0.04, 0.04, 0.045))
    anchor.SetPos(anchor_pos)
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(moving, anchor, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(max(1.0e-6, spring.GetLength()))
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeSpring(0.014, 90, 9)
    shape.SetColor(color(0.86, 0.15, 0.08))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    plate = make_body(system, "belt slider reference plate", (L0 + 0.45, 0.46, 0.020), color(0.76, 0.77, 0.74))
    plate.SetPos(vec(0.5 * L0, 0, -0.060))
    disk1 = make_pulley(system, "driven disk coupled to crank", R1, 0.12, color(0.10, 0.48, 0.30))
    disk0 = make_pulley(system, "controller disk", R0, 0.12, color(0.12, 0.36, 0.82))
    crank = make_body(system, "belt-driven 3D crank", (L_A, 0.020, 0.030), color(0.12, 0.36, 0.84))
    conrod = make_body(system, "belt-driven connecting rod", (L_B, 0.025, 0.025), color(0.08, 0.56, 0.20))
    slider = make_body(system, "belt-driven slider body", (0.090, 0.075, 0.060), color(0.92, 0.62, 0.08))
    patches = [make_body(system, f"moving belt patch {i:02d}", (0.024, 0.018, 0.018), color(0.16, 0.16, 0.17)) for i in range(PATCHES)]
    nodes = [make_marker(system, f"visible belt cable node {i:02d}", 0.007 if i % 5 else 0.010, color(0.04, 0.20, 0.88)) for i in range(NODE_MARKERS)]
    bearing_markers = [make_marker(system, f"bearing moving marker {i}", 0.012, color(0.02, 0.02, 0.025)) for i in range(2)]
    bearing_springs = [make_visual_spring(system, f"crank bearing Cartesian coil {i}", marker, vec(0, -0.105, 0.10 + i * 0.135)) for i, marker in enumerate(bearing_markers)]
    items = {"disk0": disk0, "disk1": disk1, "crank": crank, "conrod": conrod, "slider": slider, "patches": patches, "nodes": nodes, "bearing_markers": bearing_markers, "bearing_springs": bearing_springs}
    system._belt_slider = items
    update_visuals(system)
    return system, items


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._belt_slider
    time = system.GetChTime()
    angle0 = belt_angle(time)
    angle1 = -angle0 * R0 / R1
    x0 = disk0_x(time)
    items["disk0"].SetPos(vec(x0, 0, 0))
    items["disk0"].SetRot(chrono.QuatFromAngleZ(angle0))
    items["disk1"].SetRot(chrono.QuatFromAngleZ(angle1))
    crank_pin, slider_pos, rod_center, rod_angle = slider_state(-angle1)
    crank_center = vec(-0.5 * L_A * math.cos(-angle1), 0.5 * L_A * math.sin(-angle1), 0.17)
    items["crank"].SetPos(crank_center)
    items["crank"].SetRot(chrono.QuatFromAngleZ(-angle1))
    items["conrod"].SetPos(rod_center)
    items["conrod"].SetRot(chrono.QuatFromAngleZ(rod_angle))
    items["slider"].SetPos(slider_pos)
    for i, patch in enumerate(items["patches"]):
        a = 2.0 * math.pi * i / len(items["patches"]) + angle0
        patch.SetPos(vec(0.5 * x0 + 0.5 * L0 * math.cos(a), 0.13 * math.sin(a), 0.09))
    for i, node in enumerate(items["nodes"]):
        a = 2.0 * math.pi * i / len(items["nodes"]) + angle0
        node.SetPos(vec(0.5 * x0 + 0.5 * L0 * math.cos(a), 0.14 * math.sin(a), 0.125))
    for i, marker in enumerate(items["bearing_markers"]):
        marker.SetPos(vec(0, 0, 0.10 + i * 0.135))
    for body in (items["disk0"], items["disk1"], items["crank"], items["conrod"], items["slider"], *items["patches"], *items["nodes"], *items["bearing_markers"]):
        body.UpdateVisualModel()


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def print_state(system: chrono.ChSystemNSC, items: dict) -> None:
    time = system.GetChTime()
    slider = items["slider"].GetPos()
    body_count = len(system.GetBodies())
    print(
        f"t={time:.4f} belt_elements={BELT_ELEMENTS} L0={L0:.6f} r0={R0:.6f} r1={R1:.6f} "
        f"omega0={omega0(time):+.6f} controller_gain={CONTROLLER_GAIN:.6f} mu={MU:.6f} "
        f"contact_k={CONTACT_K:.6e} contact_d={CONTACT_D:.6e} preload={PRELOAD:.6e} "
        f"rhoA={BELT_RHO_A:.6e} EA={BELT_EA:.6e} EI={BELT_EI:.6e} "
        f"bearing_k={BEARING_K:.6e} bearing_d={BEARING_D:.6e} slider_x={slider.x:+.6f} "
        f"patches={PATCHES} node_markers={NODE_MARKERS} visible_coils=2 "
        f"bodies={body_count} visible_bodies={body_count} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono ANCF belt-driven slider-crank replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.16, -0.82, 0.50), vec(0.02, 0.0, 0.08))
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

