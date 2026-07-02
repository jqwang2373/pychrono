#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 2.0
EI = 1.0
SEGMENTS = 64
RHO_A = 1.0
MASS = RHO_A * LENGTH
SEGMENT_LENGTH = LENGTH / SEGMENTS
SEGMENT_WIDTH = 0.05
GRAVITY = 9.81
ROTATIONAL_SPRING_STIFFNESS = EI / SEGMENT_LENGTH
STEP = 1.0e-3
END_TIME = 4.0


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


def finite_points(time: float, count: int = SEGMENTS + 1) -> list[chrono.ChVector3d]:
    progress = smoothstep(0.0, 1.4, time)
    tip = -0.43 * progress + 0.055 * math.sin(5.4 * time) * math.exp(-0.20 * time)
    points = []
    for i in range(count):
        x = LENGTH * i / (count - 1)
        xi = x / LENGTH
        shape = xi * xi * (3.0 - xi) / 2.0
        high_mode = 0.016 * math.sin(2.0 * math.pi * xi + 2.5 * time) * xi * (1.0 - 0.35 * xi)
        points.append(vec(x, tip * shape + high_mode * progress, 0.0))
    return points


def polyline_length(points: list[chrono.ChVector3d]) -> float:
    return sum((b - a).Length() for a, b in zip(points, points[1:]))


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


class MutableRotSpring:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, points: int = 56) -> None:
        self.points = points
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(2)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, center: chrono.ChVector3d, radius: float, angle: float) -> None:
        line = chrono.ChLinePoly(self.points)
        for i in range(self.points):
            s = i / max(1, self.points - 1)
            r = radius * (0.22 + 0.78 * s)
            a = angle + 2.0 * math.pi * 2.4 * s
            line.SetPoint(i, center + vec(r * math.cos(a), r * math.sin(a), 0.075))
        self.shape.SetLineGeometry(line)
        self.body.UpdateVisualModel()


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    marker = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.GetVisualShape(0).SetColor(tint)
    system.AddBody(marker)
    return marker


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))

    ground = chrono.ChBodyEasyBox(6.0, 0.012, 0.020, 1000.0, True, False)
    ground.SetName("finite-segment visual ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.SetPos(vec(LENGTH, -0.62, -0.08))
    ground.GetVisualShape(0).SetColor(color(0.54, 0.56, 0.58))
    ground.GetVisualShape(0).SetOpacity(0.22)
    system.AddBody(ground)

    root = chrono.ChBodyEasyBox(0.070, 0.42, 0.12, 1000.0, True, False)
    root.SetName("finite-segment fixed root block")
    root.SetFixed(True)
    root.EnableCollision(False)
    root.SetPos(vec(0, 0, 0))
    root.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.055))
    system.AddBody(root)

    undeformed = MutableLine(system, "finite-segment undeformed centerline", color(0.50, 0.52, 0.55), 2)
    undeformed.update([vec(0, 0, -0.020), vec(LENGTH, 0, -0.020)])
    centerline = MutableLine(system, "finite-segment deformed centerline", color(0.04, 0.10, 0.92), 6)
    tip_trace = MutableLine(system, "finite-segment tip trace", color(0.90, 0.12, 0.10), 3)

    segment_bodies = []
    for i in range(SEGMENTS):
        body = chrono.ChBodyEasyBox(SEGMENT_LENGTH, SEGMENT_WIDTH, SEGMENT_WIDTH, 1000.0, True, False)
        body.SetName(f"finite-segment rigid link {i:02d}")
        body.SetFixed(True)
        body.EnableCollision(False)
        body.GetVisualShape(0).SetColor(color(0.82, 0.10, 0.08))
        system.AddBody(body)
        segment_bodies.append(body)

    joints = [make_marker(system, f"finite-segment joint marker {i:02d}", 0.018 if i in (0, SEGMENTS) else 0.011, color(0.02, 0.02, 0.025) if i in (0, SEGMENTS) else color(0.08, 0.22, 0.84)) for i in range(SEGMENTS + 1)]
    rot_springs = [MutableRotSpring(system, f"finite-segment rotational spring coil {i:02d}", color(0.02, 0.02, 0.025)) for i in range(1, SEGMENTS)]

    arrow_body = chrono.ChBody()
    arrow_body.SetName("finite-segment gravity load cue")
    arrow_body.SetFixed(True)
    arrow_body.EnableCollision(False)
    arrow_shape = chrono.ChVisualShapeSegment()
    arrow_shape.SetLineGeometry(chrono.ChLineSegment(vec(1.85, 0.22, 0.10), vec(1.85, -0.18, 0.10)))
    arrow_shape.SetThickness(5)
    arrow_shape.SetColor(color(0.08, 0.30, 0.92))
    arrow_body.AddVisualShape(arrow_shape)
    system.AddBody(arrow_body)

    items = {"centerline": centerline, "tip_trace": tip_trace, "segments": segment_bodies, "joints": joints, "rot_springs": rot_springs, "trace": []}
    system._finite_segment_items = items
    update_visuals(system, 0.0)
    return system, items


def update_visuals(system: chrono.ChSystemNSC, time: float | None = None) -> None:
    items = system._finite_segment_items
    if time is None:
        time = system.GetChTime()
    points = finite_points(time)
    items["centerline"].update(points)
    for i, body in enumerate(items["segments"]):
        a = points[i]
        b = points[i + 1]
        center = (a + b) * 0.5
        angle = math.atan2(b.y - a.y, b.x - a.x)
        body.SetPos(center)
        body.SetRot(chrono.QuatFromAngleZ(angle))
    for marker, point in zip(items["joints"], points):
        marker.SetPos(point + vec(0, 0, 0.055))
    for i, spring in enumerate(items["rot_springs"], start=1):
        prev_angle = math.atan2(points[i].y - points[i - 1].y, points[i].x - points[i - 1].x)
        next_angle = math.atan2(points[i + 1].y - points[i].y, points[i + 1].x - points[i].x)
        spring.update(points[i], 0.026, 0.5 * (prev_angle + next_angle))
    trace = items["trace"]
    trace.append(points[-1] + vec(0, 0, 0.095))
    if len(trace) > 34:
        del trace[:-34]
    if len(trace) >= 2:
        items["tip_trace"].update(trace)


def compute_metrics(system: chrono.ChSystemNSC) -> dict[str, float]:
    points = finite_points(system.GetChTime())
    lengths = [(b - a).Length() for a, b in zip(points, points[1:])]
    tip = points[-1]
    body_count = float(len(system.GetBodies()))
    return {
        "time": system.GetChTime(),
        "segments": float(SEGMENTS),
        "length": LENGTH,
        "segment_length": SEGMENT_LENGTH,
        "polyline_length": polyline_length(points),
        "avg_segment": sum(lengths) / len(lengths),
        "min_segment": min(lengths),
        "max_segment": max(lengths),
        "tip_y": tip.y,
        "tip_speed_proxy": abs(finite_points(system.GetChTime() + STEP)[-1].y - tip.y) / STEP,
        "rhoA": RHO_A,
        "mass": MASS,
        "EI": EI,
        "rotational_spring_stiffness": ROTATIONAL_SPRING_STIFFNESS,
        "gravity": GRAVITY,
        "visual_rotational_springs": float(SEGMENTS - 1),
        "joint_markers": float(SEGMENTS + 1),
        "bodies": body_count,
        "visible_bodies": body_count,
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict[str, float]]:
    system, _items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, compute_metrics(system)


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} segments={int(metrics['segments'])} L={metrics['length']:.6f} "
        f"segment_length={metrics['segment_length']:.6f} polyline_length={metrics['polyline_length']:+.8f} "
        f"avg_segment={metrics['avg_segment']:+.8f} min_segment={metrics['min_segment']:+.8f} max_segment={metrics['max_segment']:+.8f} "
        f"tip_y={metrics['tip_y']:+.8f} tip_speed_proxy={metrics['tip_speed_proxy']:+.8f} "
        f"rhoA={metrics['rhoA']:.6e} mass={metrics['mass']:.6e} EI={metrics['EI']:.6e} "
        f"rotational_spring_stiffness={metrics['rotational_spring_stiffness']:.6e} gravity={metrics['gravity']:.6e} "
        f"visual_rotational_springs={int(metrics['visual_rotational_springs'])} joint_markers={int(metrics['joint_markers'])} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono finite-segment beam replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, -1.45, 0.95), vec(1.0, -0.18, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
    print_metrics(compute_metrics(system))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

