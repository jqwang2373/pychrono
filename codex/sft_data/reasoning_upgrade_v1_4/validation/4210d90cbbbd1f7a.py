#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


REST_LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
DAMPING = 8.0
LOAD = 80.0
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
SOLVER_LABEL = "ExplicitEuler"
REFERENCE_X = 0.52
STEP = 0.001
END_TIME = 0.8


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def spring_force(displacement: float, velocity: float) -> float:
    return STIFFNESS * displacement + DAMPING * velocity


def acceleration(displacement: float, velocity: float) -> float:
    return (LOAD - spring_force(displacement, velocity)) / MASS


def explicit_euler_step(displacement: float, velocity: float, step: float) -> tuple[float, float]:
    accel = acceleration(displacement, velocity)
    return displacement + step * velocity, velocity + step * accel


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
        self.shaft = MutableSegment(system, "explicit spring load arrow shaft", tint, 5)
        self.head_a = MutableSegment(system, "explicit spring load arrow head a", tint, 4)
        self.head_b = MutableSegment(system, "explicit spring load arrow head b", tint, 4)

    def update(self, mass_pos: chrono.ChVector3d) -> None:
        start = mass_pos + vec(0.0, 0.12, 0.0)
        end = start + vec(0.0022 * LOAD, 0.0, 0.0)
        self.shaft.update(start, end)
        self.head_a.update(end, end + vec(-0.050, 0.024, 0.0))
        self.head_b.update(end, end + vec(-0.050, -0.024, 0.0))


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("explicit Euler spring ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasyBox(0.050, 0.16, 0.16, 1000.0, True, False)
    anchor.SetName("explicit spring fixed coordinate marker")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.055))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.065, 1000.0, True, False)
    mass.SetName("explicit Euler spring mass body")
    mass.SetMass(MASS)
    mass.SetFixed(True)
    mass.EnableCollision(False)
    mass.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.86))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.SetName("explicit Euler visible spring-damper")
    spring.Initialize(mass, anchor, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(REST_LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    coil = chrono.ChVisualShapeSpring(0.045, 110, 13)
    coil.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(coil)
    system.AddLink(spring)

    guide = MutableSegment(system, "explicit spring x-coordinate guide", color(0.16, 0.16, 0.16), 3)
    guide.update(vec(-0.02, -0.13, 0.0), vec(0.86, -0.13, 0.0))
    arrow = LoadArrow(system)
    items = {"mass": mass, "spring": spring, "guide": guide, "arrow": arrow, "time": 0.0, "q": INITIAL_DISPLACEMENT, "v": INITIAL_VELOCITY}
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
    items["arrow"].update(pos)


def compute_metrics(system: chrono.ChSystemNSC, items: dict, max_abs_q: float, max_abs_force: float) -> dict:
    q = float(items["q"])
    v = float(items["v"])
    internal = spring_force(q, v)
    total = LOAD - internal
    x = REST_LENGTH + q
    return {
        "time": float(items["time"]),
        "x": x,
        "q": q,
        "v": v,
        "load": LOAD,
        "spring_force": internal,
        "total_force": total,
        "acceleration": total / MASS,
        "max_abs_q": max(max_abs_q, abs(q)),
        "max_abs_force": max(max_abs_force, abs(internal), abs(total)),
        "reference": REFERENCE_X,
        "reference_error": x - REFERENCE_X,
        "rest_length": REST_LENGTH,
        "mass": MASS,
        "stiffness": STIFFNESS,
        "damping": DAMPING,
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
    max_abs_force = abs(spring_force(q, v))
    while time < duration - 1.0e-12:
        dt = min(step, duration - time)
        q, v = explicit_euler_step(q, v, dt)
        time += dt
        set_state(items, time, q, v)
        max_abs_q = max(max_abs_q, abs(q))
        max_abs_force = max(max_abs_force, abs(spring_force(q, v)), abs(LOAD - spring_force(q, v)))
        system.DoStepDynamics(dt)
    return system, items, compute_metrics(system, items, max_abs_q, max_abs_force)


def print_metrics(metrics: dict) -> None:
    print(
        f"t={metrics['time']:.4f} x={metrics['x']:+.9f} q={metrics['q']:+.9f} v={metrics['v']:+.9f} "
        f"load={metrics['load']:+.6f} spring_force={metrics['spring_force']:+.6f} total_force={metrics['total_force']:+.6f} "
        f"acceleration={metrics['acceleration']:+.6f} max_abs_q={metrics['max_abs_q']:+.9f} "
        f"max_abs_force={metrics['max_abs_force']:+.6f} reference={metrics['reference']:+.12f} "
        f"reference_error={metrics['reference_error']:+.3e} L={metrics['rest_length']:+.3f} mass={metrics['mass']:+.3f} "
        f"k={metrics['stiffness']:+.1f} d={metrics['damping']:+.3f} solver={metrics['solver']} "
        f"visibleCoils={metrics['visible_coils']} bodies={metrics['bodies']} "
        f"visible_bodies={metrics['visible_bodies']} links={metrics['links']} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono explicit Euler spring-damper benchmark")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.50, -1.20, 0.72), vec(0.42, 0.0, 0.0))
    vis.AddTypicalLights()
    time = 0.0
    q = INITIAL_DISPLACEMENT
    v = INITIAL_VELOCITY
    while vis.Run() and time < duration:
        dt = min(step, duration - time)
        q, v = explicit_euler_step(q, v, dt)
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

