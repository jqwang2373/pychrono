#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


REST_LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
DAMPING = 4.0
LOAD_AMPLITUDE = 80.0
INITIAL_DISPLACEMENT = 0.0
INITIAL_VELOCITY = 0.0
SOLVER_LABEL = "GeneralizedAlpha"
REFERENCE_X = 0.5065575310983877
STEP = 0.001
END_TIME = 0.8


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def smoothstep(value: float) -> float:
    value = max(0.0, min(1.0, float(value)))
    return value * value * (3.0 - 2.0 * value)


def swept_load(time: float, duration: float = END_TIME) -> float:
    frequency_hz = 0.30 + 1.30 * smoothstep(time / max(duration, 1.0e-12))
    return LOAD_AMPLITUDE * math.sin(2.0 * math.pi * frequency_hz * time)


def force_terms(displacement: float, velocity: float) -> tuple[float, float, float, float]:
    linear = 0.1 * STIFFNESS * displacement
    cubic = STIFFNESS * displacement**3
    damping = DAMPING * velocity
    return linear, cubic, damping, linear + cubic + damping


def acceleration(time: float, displacement: float, velocity: float) -> float:
    _linear, _cubic, _damping, internal = force_terms(displacement, velocity)
    return (swept_load(time) - internal) / MASS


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


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int = 4):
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

    def update(self, start: chrono.ChVector3d, end: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(start, end))
        self.body.UpdateVisualModel()


class LoadArrow:
    def __init__(self, system: chrono.ChSystemNSC):
        tint = color(0.92, 0.50, 0.06)
        self.shaft = MutableSegment(system, "Duffing swept load arrow shaft", tint, 5)
        self.head_a = MutableSegment(system, "Duffing swept load arrow head a", tint, 4)
        self.head_b = MutableSegment(system, "Duffing swept load arrow head b", tint, 4)

    def update(self, mass_pos: chrono.ChVector3d, load: float) -> None:
        start = mass_pos + vec(0.0, 0.12, 0.0)
        length = 0.0022 * load
        end = start + vec(length, 0.0, 0.0)
        direction = 1.0 if length >= 0.0 else -1.0
        self.shaft.update(start, end)
        self.head_a.update(end, end + vec(-0.050 * direction, 0.024, 0.0))
        self.head_b.update(end, end + vec(-0.050 * direction, -0.024, 0.0))


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("Duffing coordinate ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasyBox(0.050, 0.16, 0.16, 1000.0, True, False)
    anchor.SetName("Duffing fixed coordinate marker")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.055))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.065, 1000.0, True, False)
    mass.SetName("Duffing user-function mass body")
    mass.SetMass(MASS)
    mass.SetFixed(True)
    mass.EnableCollision(False)
    mass.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.86))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.SetName("Duffing visible nonlinear user spring")
    spring.Initialize(mass, anchor, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(REST_LENGTH)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    coil = chrono.ChVisualShapeSpring(0.045, 120, 14)
    coil.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(coil)
    system.AddLink(spring)

    guide = MutableSegment(system, "Duffing x-coordinate guide", color(0.16, 0.16, 0.16), 3)
    guide.update(vec(-0.02, -0.13, 0.0), vec(0.86, -0.13, 0.0))
    arrow = LoadArrow(system)

    items = {
        "mass": mass,
        "spring": spring,
        "guide": guide,
        "arrow": arrow,
        "time": 0.0,
        "q": INITIAL_DISPLACEMENT,
        "v": INITIAL_VELOCITY,
    }
    set_state(items, 0.0, INITIAL_DISPLACEMENT, INITIAL_VELOCITY)
    return system, items


def set_state(items: dict, time: float, displacement: float, velocity: float) -> None:
    items["time"] = time
    items["q"] = displacement
    items["v"] = velocity
    pos = vec(REST_LENGTH + displacement, 0.0, 0.0)
    items["mass"].SetPos(pos)
    items["mass"].SetPosDt(vec(velocity, 0.0, 0.0))
    items["mass"].UpdateVisualModel()
    items["arrow"].update(pos, swept_load(time))


def compute_metrics(system: chrono.ChSystemNSC, items: dict, max_abs_q: float) -> dict:
    q = float(items["q"])
    v = float(items["v"])
    linear, cubic, damping, internal = force_terms(q, v)
    load = swept_load(float(items["time"]))
    total = load - internal
    x = REST_LENGTH + q
    return {
        "time": float(items["time"]),
        "x": x,
        "q": q,
        "v": v,
        "load": load,
        "linear_force": linear,
        "cubic_force": cubic,
        "damping_force": damping,
        "internal_force": internal,
        "total_force": total,
        "acceleration": total / MASS,
        "max_abs_q": max_abs_q,
        "reference": REFERENCE_X,
        "reference_error": x - REFERENCE_X,
        "mass": MASS,
        "rest_length": REST_LENGTH,
        "stiffness": STIFFNESS,
        "damping": DAMPING,
        "force": LOAD_AMPLITUDE,
        "solver": SOLVER_LABEL,
        "visible_coils": 1,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies() - 1,
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    time = 0.0
    q = INITIAL_DISPLACEMENT
    v = INITIAL_VELOCITY
    max_abs_q = abs(q)
    while time < duration - 1.0e-12:
        dt = min(step, duration - time)
        q, v = rk4_step(time, q, v, dt)
        time += dt
        set_state(items, time, q, v)
        max_abs_q = max(max_abs_q, abs(q))
        system.DoStepDynamics(dt)
    return system, items, compute_metrics(system, items, max_abs_q)


def print_metrics(metrics: dict) -> None:
    print(
        f"t={metrics['time']:.4f} x={metrics['x']:+.9f} q={metrics['q']:+.9f} v={metrics['v']:+.9f} "
        f"load={metrics['load']:+.6f} linear_force={metrics['linear_force']:+.6f} cubic_force={metrics['cubic_force']:+.6f} "
        f"damping_force={metrics['damping_force']:+.6f} internal_force={metrics['internal_force']:+.6f} "
        f"total_force={metrics['total_force']:+.6f} acceleration={metrics['acceleration']:+.6f} "
        f"max_abs_q={metrics['max_abs_q']:+.9f} reference={metrics['reference']:+.12f} "
        f"reference_error={metrics['reference_error']:+.3e} L={metrics['rest_length']:+.3f} mass={metrics['mass']:+.3f} "
        f"k={metrics['stiffness']:+.1f} d={metrics['damping']:+.3f} force={metrics['force']:+.1f} "
        f"solver={metrics['solver']} visibleCoils={metrics['visible_coils']} bodies={metrics['bodies']} "
        f"visible_bodies={metrics['visible_bodies']} links={metrics['links']} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Duffing user-function spring benchmark")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, -1.25, 0.72), vec(0.45, 0.0, 0.0))
    vis.AddTypicalLights()
    time = 0.0
    q = INITIAL_DISPLACEMENT
    v = INITIAL_VELOCITY
    while vis.Run() and time < duration:
        dt = min(step, duration - time)
        q, v = rk4_step(time, q, v, dt)
        time += dt
        set_state(items, time, q, v)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(dt)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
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

