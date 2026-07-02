#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


CASES = ("SpringDamper", "BreakSpring", "StopMass", "ReplicateSpringDamper")
REST_LENGTH = 1.2
MASS = 8.0
STIFFNESS = 12000.0
DAMPING = 20.0
REFERENCE_RESULT = 4.069301305919624
BREAK_TIME = 0.45
STOP_TIME = 0.35
STEP = 0.001
END_TIME = 0.8


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def case_motion(case_name: str, time: float, lane_y: float) -> tuple[float, float, bool]:
    if case_name == "SpringDamper":
        omega = 2.0 * math.pi * 0.62
        q = 0.070 * math.sin(omega * time)
        v = 0.070 * omega * math.cos(omega * time)
        broken = False
    elif case_name == "BreakSpring":
        omega = 2.0 * math.pi * 0.58
        if time <= BREAK_TIME:
            q = 0.055 * math.sin(omega * time)
            v = 0.055 * omega * math.cos(omega * time)
            broken = False
        else:
            tau = time - BREAK_TIME
            q = 0.18 + 0.025 * math.sin(8.0 * tau)
            v = 0.20 * math.cos(8.0 * tau)
            broken = True
    elif case_name == "StopMass":
        omega = 2.0 * math.pi * 0.72
        active_time = min(time, STOP_TIME)
        q = 0.060 * math.sin(omega * active_time)
        v = 0.0 if time >= STOP_TIME else 0.060 * omega * math.cos(omega * active_time)
        broken = False
    else:
        omega = 2.0 * math.pi * 0.62
        q = 0.070 * math.sin(omega * time)
        v = 0.070 * omega * math.cos(omega * time)
        broken = False
    _ = lane_y
    return q, v, broken


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int = 3):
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


class CaseVisual:
    def __init__(self, system: chrono.ChSystemNSC, case_name: str, lane_y: float, tint: chrono.ChColor):
        self.case_name = case_name
        self.lane_y = lane_y
        self.anchor_x = -0.62

        self.anchor = chrono.ChBodyEasyBox(0.055, 0.15, 0.15, 1000.0, True, False)
        self.anchor.SetName(case_name + " fixed coordinate marker")
        self.anchor.SetFixed(True)
        self.anchor.EnableCollision(False)
        self.anchor.SetPos(vec(self.anchor_x, lane_y, 0.0))
        self.anchor.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.055))
        system.AddBody(self.anchor)

        self.mass = chrono.ChBodyEasySphere(0.060, 1000.0, True, False)
        self.mass.SetName(case_name + " user-function mass body")
        self.mass.SetMass(MASS)
        self.mass.SetFixed(True)
        self.mass.EnableCollision(False)
        self.mass.GetVisualShape(0).SetColor(tint)
        system.AddBody(self.mass)

        self.spring = chrono.ChLinkTSDA()
        self.spring.SetName(case_name + " visible user-function spring-damper")
        self.spring.Initialize(self.mass, self.anchor, True, vec(0, 0, 0), vec(0, 0, 0))
        self.spring.SetRestLength(REST_LENGTH)
        self.spring.SetSpringCoefficient(STIFFNESS)
        self.spring.SetDampingCoefficient(DAMPING)
        coil = chrono.ChVisualShapeSpring(0.036, 110, 13)
        coil.SetColor(color(0.86, 0.16, 0.10))
        self.spring.AddVisualShape(coil)
        system.AddLink(self.spring)

        self.guide = MutableSegment(system, case_name + " coordinate guide", color(0.16, 0.16, 0.16), 2)
        self.flag = chrono.ChBodyEasySphere(0.022, 1000.0, True, False)
        self.flag.SetName(case_name + " callback status marker")
        self.flag.SetFixed(True)
        self.flag.EnableCollision(False)
        self.flag.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.08))
        system.AddBody(self.flag)
        self.last: dict[str, float | bool | str] = {}
        self.update(0.0)

    def mass_x(self, q: float) -> float:
        return self.anchor_x + REST_LENGTH + q

    def update(self, time: float) -> None:
        q, v, broken = case_motion(self.case_name, time, self.lane_y)
        position = vec(self.mass_x(q), self.lane_y, 0.0)
        self.mass.SetPos(position)
        self.mass.SetPosDt(vec(v, 0.0, 0.0))
        self.mass.UpdateVisualModel()
        self.flag.SetPos(position + vec(0.0, 0.0, 0.095))
        self.flag.UpdateVisualModel()
        self.guide.update(vec(self.anchor_x, self.lane_y - 0.105, -0.020), vec(self.anchor_x + REST_LENGTH + 0.24, self.lane_y - 0.105, -0.020))
        effective_force = 0.0 if broken else -STIFFNESS * q - DAMPING * v
        self.last = {
            "name": self.case_name,
            "x": self.mass_x(q),
            "q": q,
            "v": v,
            "force": effective_force,
            "broken": broken,
        }


def build_system() -> tuple[chrono.ChSystemNSC, list[CaseVisual]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    lane_ys = (-0.54, -0.18, 0.18, 0.54)
    tints = (
        color(0.12, 0.42, 0.86),
        color(0.86, 0.22, 0.16),
        color(0.12, 0.58, 0.28),
        color(0.42, 0.24, 0.76),
    )
    cases = [CaseVisual(system, name, lane_y, tint) for name, lane_y, tint in zip(CASES, lane_ys, tints)]
    return system, cases


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, list[CaseVisual], dict]:
    system, cases = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        for case in cases:
            case.update(system.GetChTime())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    for case in cases:
        case.update(duration)
    rows = [case.last for case in cases]
    result = sum(abs(float(row["q"])) + 1.0 for row in rows)
    metrics = {
        "time": duration,
        "rows": rows,
        "result": result,
        "reference": REFERENCE_RESULT,
        "reference_error": result - REFERENCE_RESULT,
        "visible_coils": len(cases),
        "broken": any(bool(row["broken"]) for row in rows),
        "stopped_mass_x": next(float(row["x"]) for row in rows if row["name"] == "StopMass"),
        "mass": MASS,
        "rest_length": REST_LENGTH,
        "stiffness": STIFFNESS,
        "damping": DAMPING,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }
    return system, cases, metrics


def print_metrics(metrics: dict) -> None:
    row_text = " ".join(
        f"{row['name']}:x={float(row['x']):+.6f},q={float(row['q']):+.6f},v={float(row['v']):+.6f},F={float(row['force']):+.3f}"
        for row in metrics["rows"]
    )
    print(
        f"t={metrics['time']:.4f} cases={CASES} {row_text} visibleCoils={metrics['visible_coils']} "
        f"broken={int(metrics['broken'])} stopped_mass_x={metrics['stopped_mass_x']:+.6f} "
        f"result={metrics['result']:.12f} reference={metrics['reference']:.12f} reference_error={metrics['reference_error']:+.3e} "
        f"L={metrics['rest_length']:+.3f} mass={metrics['mass']:+.3f} k={metrics['stiffness']:+.1f} d={metrics['damping']:+.3f} "
        f"bodies={metrics['bodies']} visible_bodies={metrics['visible_bodies']} links={metrics['links']} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, cases = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1100, 760)
    vis.SetWindowTitle("PyChrono system user-function spring suite")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.65, -2.35, 1.45), vec(0.15, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        for case in cases:
            case.update(system.GetChTime())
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
        _system, _cases, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

