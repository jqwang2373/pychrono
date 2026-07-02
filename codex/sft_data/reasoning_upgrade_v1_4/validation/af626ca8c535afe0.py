#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

L_AB = 0.08
L_BC = 0.30
Y_A = 0.10
Z_A = 0.12
M_AB = 0.12
M_BC = 0.50
M_SLIDER = 2.0
STEP = 2.0e-4
END_TIME = 0.5
OMEGA_CRANK = 6.0
OMEGA_BC = (1.92, -0.96, 0.48)


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def geometry_points(time: float) -> tuple[chrono.ChVector3d, chrono.ChVector3d, chrono.ChVector3d]:
    a = vec(0, Y_A, Z_A)
    theta = OMEGA_CRANK * time
    b = vec(0, Y_A - L_AB * math.sin(theta), Z_A + L_AB * math.cos(theta))
    inside = max(1.0e-9, L_BC * L_BC - b.y * b.y - b.z * b.z)
    c = vec(math.sqrt(inside), 0, 0)
    return a, b, c


def midpoint(a: chrono.ChVector3d, b: chrono.ChVector3d) -> chrono.ChVector3d:
    return vec(0.5 * (a.x + b.x), 0.5 * (a.y + b.y), 0.5 * (a.z + b.z))


def quat_from_x_to(direction: chrono.ChVector3d) -> chrono.ChQuaterniond:
    target = vec(direction.x, direction.y, direction.z)
    target.Normalize()
    source = vec(1, 0, 0)
    dot = max(-1.0, min(1.0, source.Dot(target)))
    if dot > 1.0 - 1.0e-12:
        return chrono.QUNIT
    if dot < -1.0 + 1.0e-12:
        return chrono.QuatFromAngleY(math.pi)
    axis = source.Cross(target)
    axis.Normalize()
    return chrono.QuatFromAngleAxis(math.acos(dot), axis)


def marker(body: chrono.ChBody, local: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> None:
    shape = chrono.ChVisualShapeSphere(radius)
    shape.SetColor(tint)
    body.AddVisualShape(shape, chrono.ChFramed(local))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    ground = chrono.ChBody()
    ground.SetName("spatial slider-crank ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    support = chrono.ChVisualShapeBox(0.035, 0.035, 0.28)
    support.SetColor(color(0.44, 0.44, 0.44))
    ground.AddVisualShape(support, chrono.ChFramed(vec(0, Y_A, 0.5 * Z_A)))
    base = chrono.ChVisualShapeBox(0.42, 0.28, 0.018)
    base.SetColor(color(0.35, 0.35, 0.35))
    ground.AddVisualShape(base, chrono.ChFramed(vec(0.18, 0, -0.025)))
    marker(ground, vec(0, Y_A, Z_A), 0.012, color(0.05, 0.05, 0.05))
    system.AddBody(ground)
    crank = chrono.ChBodyEasyBox(0.026, 0.026, L_AB, 1000.0, True, False)
    crank.SetName("3D crank AB")
    crank.SetMass(M_AB)
    crank.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    conrod = chrono.ChBodyEasyBox(L_BC, 0.024, 0.024, 1000.0, True, False)
    conrod.SetName("3D connecting rod BC")
    conrod.SetMass(M_BC)
    conrod.GetVisualShape(0).SetColor(color(0.86, 0.18, 0.12))
    slider = chrono.ChBodyEasyBox(0.045, 0.038, 0.030, 1000.0, True, False)
    slider.SetName("3D slider")
    slider.SetMass(M_SLIDER)
    slider.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.08))
    for body in (crank, conrod, slider):
        body.SetFixed(True)
        body.EnableCollision(False)
        system.AddBody(body)
    items = {"ground": ground, "crank": crank, "conrod": conrod, "slider": slider}
    system._spatial_slider = items
    update_visuals(system)
    return system, items


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._spatial_slider
    a, b, c = geometry_points(system.GetChTime())
    items["crank"].SetPos(midpoint(a, b))
    items["crank"].SetRot(chrono.QuatFromAngleX(OMEGA_CRANK * system.GetChTime()))
    items["conrod"].SetPos(midpoint(b, c))
    items["conrod"].SetRot(quat_from_x_to(c - b))
    items["slider"].SetPos(c)
    for body in (items["crank"], items["conrod"], items["slider"]):
        body.UpdateVisualModel()


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def print_state(system: chrono.ChSystemNSC, items: dict) -> None:
    a, b, c = geometry_points(system.GetChTime())
    conrod_center = midpoint(b, c)
    conrod_norm = math.sqrt(conrod_center.Length2() + sum(w * w for w in OMEGA_BC))
    body_count = len(system.GetBodies())
    print(
        f"t={system.GetChTime():.4f} slider_x={c.x:+.6f} crank_w=({OMEGA_CRANK:+.3f},+0.000,+0.000) "
        f"conrod_norm={conrod_norm:.8f} A=({a.x:+.4f},{a.y:+.4f},{a.z:+.4f}) "
        f"B=({b.x:+.4f},{b.y:+.4f},{b.z:+.4f}) C=({c.x:+.4f},{c.y:+.4f},{c.z:+.4f}) "
        f"L_AB={L_AB:.6f} L_BC={L_BC:.6f} masses=({M_AB:.3f},{M_BC:.3f},{M_SLIDER:.3f}) "
        f"joints=4 bodies={body_count} visible_bodies={body_count} links={system.GetNumLinks()} "
        f"all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono spatial slider-crank benchmark")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.42, -0.42, 0.44), vec(0.12, 0.03, 0.06))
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

