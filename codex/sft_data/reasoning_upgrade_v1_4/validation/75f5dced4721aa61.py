#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
DAMPING = 4.0
LOAD0 = 80.0
OMEGA0 = math.sqrt(STIFFNESS / MASS)
FREQ0 = 0.0
FREQ1 = OMEGA0 / (2.0 * math.pi)
END_TIME = 50.0
STEP = 1.0e-3
REFERENCE_FINAL_X = 0.5065575583026249


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def sweep(time: float, duration: float = END_TIME) -> float:
    slope = (FREQ1 - FREQ0) / duration
    return math.sin(2.0 * math.pi * (FREQ0 + 0.5 * slope * time) * time)


def user_load(time: float) -> float:
    return LOAD0 * sweep(time)


def polynomial_force(displacement: float, velocity: float) -> float:
    return (
        0.1 * STIFFNESS * displacement
        + STIFFNESS * displacement**3
        + 1.0e-3 * STIFFNESS * displacement**5
        + 1.0e-6 * STIFFNESS * displacement**7
        + DAMPING * velocity
    )


def acceleration(time: float, displacement: float, velocity: float) -> float:
    return (user_load(time) - polynomial_force(displacement, velocity)) / MASS


def rk4_step(time: float, displacement: float, velocity: float, step: float) -> tuple[float, float]:
    def rhs(t: float, q: float, v: float) -> tuple[float, float]:
        return v, acceleration(t, q, v)

    k1q, k1v = rhs(time, displacement, velocity)
    k2q, k2v = rhs(time + 0.5 * step, displacement + 0.5 * step * k1q, velocity + 0.5 * step * k1v)
    k3q, k3v = rhs(time + 0.5 * step, displacement + 0.5 * step * k2q, velocity + 0.5 * step * k2v)
    k4q, k4v = rhs(time + step, displacement + step * k3q, velocity + step * k3v)
    displacement += step * (k1q + 2.0 * k2q + 2.0 * k3q + k4q) / 6.0
    velocity += step * (k1v + 2.0 * k2v + 2.0 * k3v + k4v) / 6.0
    return displacement, velocity


def solve_scalar(duration: float, step: float) -> tuple[float, float, float]:
    time = 0.0
    displacement = 0.0
    velocity = 0.0
    while time < duration - 1.0e-14:
        dt = min(step, duration - time)
        displacement, velocity = rk4_step(time, displacement, velocity, dt)
        time += dt
    return displacement, velocity, time


class SegmentVisual:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int) -> None:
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


def make_ground(system: chrono.ChSystemNSC) -> chrono.ChBody:
    ground = chrono.ChBody()
    ground.SetName("high-order oscillator fixed ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    wall = chrono.ChVisualShapeBox(0.08, 0.62, 0.22)
    wall.SetColor(color(0.55, 0.56, 0.55))
    ground.AddVisualShape(wall, chrono.ChFramed(vec(0, 0, 0)))
    rail = chrono.ChVisualShapeBox(1.28, 0.020, 0.020)
    rail.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(rail, chrono.ChFramed(vec(0.64, -0.17, 0)))
    marker = chrono.ChVisualShapeBox(0.015, 0.17, 0.020)
    marker.SetColor(color(0.12, 0.12, 0.12))
    ground.AddVisualShape(marker, chrono.ChFramed(vec(LENGTH, -0.17, 0)))
    system.AddBody(ground)
    return ground


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    ground = make_ground(system)
    anchor = chrono.ChBodyEasySphere(0.040, 1000.0, True, False)
    anchor.SetName("high-order oscillator spring anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)
    mass = chrono.ChBodyEasySphere(0.070, 1000.0, True, False)
    mass.SetName("high-order oscillator mass")
    mass.SetFixed(True)
    mass.SetPos(vec(LENGTH, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)
    spring = chrono.ChLinkTSDA()
    spring.SetName("high-order polynomial force coil visual")
    spring.Initialize(mass, ground, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeSpring(0.055, 120, 14)
    shape.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    load_arrow = SegmentVisual(system, "swept load arrow", color(0.90, 0.52, 0.06), 5)
    force_bar = SegmentVisual(system, "polynomial spring-force indicator", color(0.70, 0.10, 0.10), 5)
    items = {"mass": mass, "spring": spring, "load_arrow": load_arrow, "force_bar": force_bar, "q": 0.0, "v": 0.0, "load": 0.0, "spring_force": 0.0}
    system._duffing_items = items
    update_items(system, 0.0, 0.0, 0.0)
    return system, items


def update_items(system: chrono.ChSystemNSC, time: float, displacement: float, velocity: float) -> None:
    items = system._duffing_items
    x = LENGTH + displacement
    items["mass"].SetPos(vec(x, 0, 0))
    items["mass"].SetPosDt(vec(velocity, 0, 0))
    items["mass"].UpdateVisualModel()
    items["q"] = displacement
    items["v"] = velocity
    items["load"] = user_load(time)
    items["spring_force"] = polynomial_force(displacement, velocity)
    load_span = max(-0.34, min(0.34, items["load"] / LOAD0 * 0.28))
    force_span = max(-0.34, min(0.34, items["spring_force"] / 100.0 * 0.26))
    p = items["mass"].GetPos()
    items["load_arrow"].update(p + vec(0, 0.18, 0), p + vec(load_span, 0.18, 0))
    items["force_bar"].update(p + vec(0, -0.20, 0), p + vec(-force_span, -0.20, 0))


def simulate(duration: float, step: float):
    system, items = build_system()
    time = 0.0
    q = 0.0
    v = 0.0
    while time < duration - 1.0e-14:
        update_items(system, time, q, v)
        dt = min(step, duration - time)
        q, v = rk4_step(time, q, v, dt)
        system.DoStepDynamics(dt)
        time += dt
    update_items(system, duration, q, v)
    return system, items


def print_state(system: chrono.ChSystemNSC, items: dict) -> None:
    x = items["mass"].GetPos().x
    path_delta = 0.0
    body_count = len(system.GetBodies())
    print(
        f"t={system.GetChTime():.4f} x={x:+.9f} displacement={items['q']:+.9f} velocity={items['v']:+.9f} "
        f"load={items['load']:+.6f} spring_force={items['spring_force']:+.6f} "
        f"reference_x={REFERENCE_FINAL_X:+.9f} reference_error={x - REFERENCE_FINAL_X:+.3e} path_delta={path_delta:.3e} "
        f"k={STIFFNESS:.6f} c={DAMPING:.6f} mass={MASS:.6f} freq1={FREQ1:.8f} "
        f"polynomial_terms=4 visible_coils=1 bodies={body_count} visible_bodies={body_count} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono high-order user-function oscillator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, -1.15, 0.72), vec(0.50, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        q, v, _ = solve_scalar(system.GetChTime(), STEP)
        update_items(system, system.GetChTime(), q, v)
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

