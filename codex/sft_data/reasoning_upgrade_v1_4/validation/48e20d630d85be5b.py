#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

STEP = 5.0e-4
END_TIME = 10.0
RADIUS = 0.45
N_ANCF_NODES = 50
CONTACT_STIFFNESS = 1.0e5
CONTACT_DAMPING = 2.0e-3 * CONTACT_STIFFNESS
DRY_FRICTION = 1.0
MASS_LOAD = 2.0
E = 1.0e9
RHO_BEAM = 1000.0
WIDTH = 0.002
HEIGHT = 0.002
AREA = WIDTH * HEIGHT
INERTIA = WIDTH * HEIGHT**3 / 12.0
RHO_A = RHO_BEAM * AREA
EI = E * INERTIA
EA = E * AREA
TRACE_COUNT = 56
ROPE_Z = 0.08
FULL_CIRCLES = [((0.0, -3.0), RADIUS, "L"), ((0.0, 0.0), RADIUS, "L"), ((0.5, -0.8), RADIUS, "R"), ((1.0, 0.0), RADIUS, "L"), ((1.0, -3.0), RADIUS, "L")]
CONTACT_CIRCLES = FULL_CIRCLES[1:-1]


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def constant_acceleration_profile(time: float, t_start: float, s_start: float, duration: float, distance: float) -> tuple[float, float, float]:
    acc_max = 4.0 * distance / (duration * duration)
    x = time - t_start
    if x < 0.0:
        return 0.0, 0.0, 0.0
    if x < 0.5 * duration:
        return s_start + 0.5 * acc_max * x * x, acc_max * x, acc_max
    if x < duration:
        dt = duration - x
        return s_start + distance - 0.5 * acc_max * dt * dt, acc_max * dt, -acc_max
    return s_start + distance, 0.0, 0.0


def drive_motion(time: float) -> tuple[float, float, float]:
    q = [0.0, 2.5 / RADIUS, -2.5 / RADIUS, 0.0, 0.0]
    times = [0.0, 2.0, 4.0, 5.0, 1.0e6]
    for i in range(1, len(times)):
        if time < times[i]:
            return constant_acceleration_profile(time, times[i - 1], q[i - 1], times[i] - times[i - 1], q[i] - q[i - 1])
    return 0.0, 0.0, 0.0


def append_line(points: list[tuple[float, float, float]], a, b, steps: int) -> None:
    for i in range(steps + 1):
        if points and i == 0:
            continue
        u = i / steps
        points.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u))


def append_arc(points: list[tuple[float, float, float]], center, radius: float, a0: float, a1: float, steps: int) -> None:
    for i in range(steps + 1):
        if points and i == 0:
            continue
        u = i / steps
        a = a0 + (a1 - a0) * u
        points.append((center[0] + radius * math.cos(a), center[1] + radius * math.sin(a), ROPE_Z))


def side_delta(a0: float, a1: float, side: str) -> float:
    delta = (a1 - a0 + math.pi) % (2.0 * math.pi) - math.pi
    if side == "L" and delta < 0:
        delta += 2.0 * math.pi
    if side == "R" and delta > 0:
        delta -= 2.0 * math.pi
    if abs(delta) < 0.25:
        delta += 2.0 * math.pi if side == "L" else -2.0 * math.pi
    return delta


def make_path_points() -> list[tuple[float, float, float]]:
    points: list[tuple[float, float, float]] = []
    centers = [spec[0] for spec in FULL_CIRCLES]
    start = (centers[0][0] - 0.22, centers[0][1] - 0.70, ROPE_Z)
    append_line(points, start, (centers[0][0], centers[0][1] - RADIUS, ROPE_Z), 14)
    for i, (center, radius, side) in enumerate(FULL_CIRCLES):
        prev = start if i == 0 else centers[i - 1]
        nxt = (centers[-1][0] + 0.22, centers[-1][1] - 0.70) if i == len(FULL_CIRCLES) - 1 else centers[i + 1]
        a0 = math.atan2(prev[1] - center[1], prev[0] - center[0])
        a1 = math.atan2(nxt[1] - center[1], nxt[0] - center[0])
        arc_start = (center[0] + radius * math.cos(a0), center[1] + radius * math.sin(a0), ROPE_Z)
        append_line(points, points[-1], arc_start, 12)
        append_arc(points, center, radius, a0, a0 + side_delta(a0, a1, side), 20)
    end = (centers[-1][0] + 0.22, centers[-1][1] - 0.70, ROPE_Z)
    append_line(points, points[-1], end, 14)
    return points


class PolylinePath:
    def __init__(self, points: list[tuple[float, float, float]]) -> None:
        self.points = points
        self.lengths = [0.0]
        for a, b in zip(points, points[1:]):
            self.lengths.append(self.lengths[-1] + math.dist(a, b))
        self.total_length = self.lengths[-1]

    def sample(self, s: float) -> chrono.ChVector3d:
        target = s % self.total_length
        for i in range(1, len(self.lengths)):
            if self.lengths[i] >= target:
                seg = self.lengths[i] - self.lengths[i - 1]
                u = 0.0 if seg <= 1.0e-12 else (target - self.lengths[i - 1]) / seg
                a, b = self.points[i - 1], self.points[i]
                return vec(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
        return vec(*self.points[-1])


def add_line_body(system: chrono.ChSystemNSC, name: str, points: list[chrono.ChVector3d], tint: chrono.ChColor, thickness: int) -> None:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeLine()
    shape.SetColor(tint)
    shape.SetThickness(thickness)
    line = chrono.ChLinePoly(len(points))
    for i, p in enumerate(points):
        line.SetPoint(i, p)
    shape.SetLineGeometry(line)
    body.AddVisualShape(shape)
    system.AddBody(body)


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def make_pulley(system: chrono.ChSystemNSC, name: str, center, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, radius, 0.12, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.SetPos(vec(center[0], center[1], ROPE_Z))
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    plate = chrono.ChBodyEasyBox(2.4, 4.6, 0.020, 1000.0, True, False)
    plate.SetName("open reeving reference frame")
    plate.SetFixed(True)
    plate.SetPos(vec(0.5, -1.55, -0.10))
    plate.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.74))
    plate.GetVisualShape(0).SetOpacity(0.28)
    system.AddBody(plate)
    pulleys = [make_pulley(system, f"open reeving pulley {i+1}", center, radius, color(0.12, 0.36, 0.82) if i in (1, 2, 3) else color(0.55, 0.56, 0.58)) for i, (center, radius, _side) in enumerate(FULL_CIRCLES)]
    path_points = make_path_points()
    path = PolylinePath(path_points)
    add_line_body(system, "open ANCF cable silhouette", [vec(x, y, z - 0.010) for x, y, z in path_points], color(0.025, 0.026, 0.030), 9)
    add_line_body(system, "open ANCF cable centerline", [vec(x, y, z + 0.006) for x, y, z in path_points], color(0.95, 0.68, 0.08), 4)
    tracers = [make_marker(system, f"moving cable node marker {i:02d}", 0.030, color(0.92, 0.16, 0.08)) for i in range(TRACE_COUNT)]
    loads = [make_marker(system, "left end weight", 0.110, color(0.05, 0.05, 0.055)), make_marker(system, "right end weight", 0.110, color(0.05, 0.05, 0.055))]
    items = {"pulleys": pulleys, "path": path, "path_points": path_points, "tracers": tracers, "loads": loads}
    system._open_reeving = items
    update_visuals(system)
    return system, items


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._open_reeving
    q, _qt, _qtt = drive_motion(system.GetChTime())
    offset = RADIUS * q
    spacing = items["path"].total_length / len(items["tracers"])
    for i, marker in enumerate(items["tracers"]):
        marker.SetPos(items["path"].sample(offset + i * spacing) + vec(0, 0, 0.048))
    start = vec(*items["path_points"][0]) + vec(0, 0, 0.070)
    end = vec(*items["path_points"][-1]) + vec(0, 0, 0.070)
    items["loads"][0].SetPos(start + vec(-0.04, -0.33, 0))
    items["loads"][1].SetPos(end + vec(0.04, -0.33, 0))


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def print_state(system: chrono.ChSystemNSC, items: dict) -> None:
    q, qt, qtt = drive_motion(system.GetChTime())
    sample = items["tracers"][0].GetPos()
    body_count = len(system.GetBodies())
    print(
        f"t={system.GetChTime():.4f} nANCFnodes={N_ANCF_NODES} contact_pulleys={len(CONTACT_CIRCLES)} guide_circles={len(FULL_CIRCLES)} "
        f"path_length={items['path'].total_length:.6f} drive_q={q:+.6f} drive_q_t={qt:+.6f} drive_q_tt={qtt:+.6f} "
        f"mass_load={MASS_LOAD:.6f} rhoA={RHO_A:.6e} EA={EA:.6e} EI={EI:.6e} "
        f"contact_k={CONTACT_STIFFNESS:.6e} contact_d={CONTACT_DAMPING:.6e} mu={DRY_FRICTION:.6f} "
        f"trace_markers={TRACE_COUNT} sample_marker=({sample.x:+.5f},{sample.y:+.5f},{sample.z:+.5f}) "
        f"bodies={body_count} visible_bodies={body_count} links={system.GetNumLinks()} "
        f"all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono open ANCF reeving replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, -6.1, 3.2), vec(0.5, -1.5, 0))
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

