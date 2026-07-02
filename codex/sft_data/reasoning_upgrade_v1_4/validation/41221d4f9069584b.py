#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


SHEAVE_WIDTH = 0.10
SHEAVE_DENSITY = 1000.0
STEP = 5.0e-3
END_TIME = 1.0
SUPPORT_STIFFNESS = 5.0e4
SUPPORT_DAMPING = 2.0e3
ROPE_STIFFNESS_PER_LENGTH = 1.0e5
ROPE_DAMPING_PER_LENGTH = 5.0e4
SHEAVE_POSITIONS = [(0.0, 0.0, 0.0), (7.0, -20.0, 1.0), (12.0, 0.0, 2.0)]
SHEAVE_RADII = [0.5, 2.0, 0.5]
SHEAVE_AXIS_SIGNS = [-1, 1, -1]
SPRING_LOCAL_OFFSET = chrono.ChVector3d(0.0, 0.0, 0.34)
ROPE_FRONT_OFFSET = 0.12
ROPE_ARC_STEPS = 36


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def vector_distance(a: chrono.ChVector3d, b: chrono.ChVector3d) -> float:
    return math.sqrt((b.x - a.x) ** 2 + (b.y - a.y) ** 2 + (b.z - a.z) ** 2)


def tuple_distance(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2)


def reference_rope_length() -> float:
    total = 0.0
    last = SHEAVE_POSITIONS[0]
    for index, point in enumerate(SHEAVE_POSITIONS):
        if index:
            total += tuple_distance(last, point)
        if 0 < index < len(SHEAVE_POSITIONS) - 1:
            total += math.pi * SHEAVE_RADII[index]
        last = point
    return total


def add_local_cylinder(body: chrono.ChBody, a: chrono.ChVector3d, b: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> None:
    segment = chrono.ChLineSegment(a, b)
    shape = chrono.ChVisualShapeCylinder(radius, segment.GetLength())
    shape.SetColor(tint)
    body.AddVisualShape(shape, segment.GetFrame())


def add_sheave_details(body: chrono.ChBody, radius: float, width: float, axis_sign: int) -> None:
    face = axis_sign * (0.5 * width + 0.012)
    add_local_cylinder(body, chrono.ChVector3d(-0.78 * radius, 0, face), chrono.ChVector3d(0.78 * radius, 0, face), max(0.012, 0.025 * radius), color(0.92, 0.12, 0.08))
    add_local_cylinder(body, chrono.ChVector3d(0, -0.78 * radius, face), chrono.ChVector3d(0, 0.78 * radius, face), max(0.012, 0.025 * radius), color(0.08, 0.68, 0.18))
    hub = chrono.ChVisualShapeSphere(max(0.055, 0.09 * radius))
    hub.SetColor(color(0.04, 0.04, 0.045))
    body.AddVisualShape(hub, chrono.ChFramed(chrono.ChVector3d(0, 0, face)))
    rim = chrono.ChVisualShapeCylinder(0.98 * radius, 0.012)
    rim.SetColor(color(0.04, 0.04, 0.05))
    body.AddVisualShape(rim, chrono.ChFramed(chrono.ChVector3d(0, 0, face)))
    marker = chrono.ChVisualShapeSphere(max(0.040, 0.060 * radius))
    marker.SetColor(color(0.98, 0.76, 0.12))
    body.AddVisualShape(marker, chrono.ChFramed(chrono.ChVector3d(0, -radius, face)))


def make_sheave(system: chrono.ChSystemNSC, index: int, position: tuple[float, float, float], radius: float, axis_sign: int, fixed: bool) -> chrono.ChBody:
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, radius, SHEAVE_WIDTH, SHEAVE_DENSITY, True, False)
    body.SetName(f"reeving sheave {index + 1} {'fixed' if fixed else 'free'}")
    body.SetFixed(fixed)
    body.EnableCollision(False)
    body.SetPos(chrono.ChVector3d(*position))
    body.GetVisualShape(0).SetColor(color(0.10, 0.42, 0.90))
    add_sheave_details(body, radius, SHEAVE_WIDTH, axis_sign)
    system.AddBody(body)
    return body


def make_anchor_marker(system: chrono.ChSystemNSC, name: str, position: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    marker = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(position)
    marker.GetVisualShape(0).SetColor(tint)
    system.AddBody(marker)
    return marker


class MutableLine:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int):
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


def add_support_spring(system: chrono.ChSystemNSC, fixed_sheave: chrono.ChBody, free_sheave: chrono.ChBody, name: str) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(free_sheave, fixed_sheave, True, SPRING_LOCAL_OFFSET, SPRING_LOCAL_OFFSET)
    spring.SetRestLength(spring.GetLength())
    spring.SetSpringCoefficient(SUPPORT_STIFFNESS)
    spring.SetDampingCoefficient(SUPPORT_DAMPING)
    system.AddLink(spring)
    spring_shape = chrono.ChVisualShapeSpring(0.18, 96, 14)
    spring_shape.SetColor(color(0.88, 0.14, 0.08))
    spring.AddVisualShape(spring_shape)
    return spring


def rim_point(center: chrono.ChVector3d, radius: float, angle: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(center.x + radius * math.cos(angle), center.y + radius * math.sin(angle), center.z + ROPE_FRONT_OFFSET)


def angle_xy(a: chrono.ChVector3d, b: chrono.ChVector3d) -> float:
    return math.atan2(b.y - a.y, b.x - a.x)


def arc_points(center: chrono.ChVector3d, radius: float, angle0: float, angle1: float, steps: int) -> list[chrono.ChVector3d]:
    pts: list[chrono.ChVector3d] = []
    for i in range(max(2, steps) + 1):
        u = i / max(2, steps)
        pts.append(rim_point(center, radius, angle0 + u * (angle1 - angle0)))
    return pts


def reeving_points(sheaves: list[chrono.ChBody]) -> list[chrono.ChVector3d]:
    centers = [body.GetPos() for body in sheaves]
    mid = centers[1]
    arc_start = math.atan2(centers[0].y - mid.y, centers[0].x - mid.x)
    arc_end = arc_start + SHEAVE_AXIS_SIGNS[1] * math.pi
    points = [
        rim_point(centers[0], SHEAVE_RADII[0], angle_xy(centers[0], centers[1])),
        rim_point(mid, SHEAVE_RADII[1], arc_start),
    ]
    points.extend(arc_points(mid, SHEAVE_RADII[1], arc_start, arc_end, ROPE_ARC_STEPS)[1:])
    points.extend([
        rim_point(mid, SHEAVE_RADII[1], arc_end),
        rim_point(centers[2], SHEAVE_RADII[2], angle_xy(centers[2], centers[1])),
    ])
    return points


def current_rope_length(sheaves: list[chrono.ChBody]) -> float:
    centers = [body.GetPos() for body in sheaves]
    return vector_distance(centers[0], centers[1]) + vector_distance(centers[1], centers[2]) + math.pi * SHEAVE_RADII[1]


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))

    plate = chrono.ChBodyEasyBox(14.5, 24.0, 0.035, 1000.0, True, False)
    plate.SetName("three-sheave reeving reference plate")
    plate.SetFixed(True)
    plate.EnableCollision(False)
    plate.SetPos(chrono.ChVector3d(6.0, -10.0, -0.42))
    plate.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.74))
    plate.GetVisualShape(0).SetOpacity(0.30)
    system.AddBody(plate)

    sheaves = [
        make_sheave(system, i, position, radius, axis_sign, fixed=(i != 1))
        for i, (position, radius, axis_sign) in enumerate(zip(SHEAVE_POSITIONS, SHEAVE_RADII, SHEAVE_AXIS_SIGNS))
    ]
    for i, sheave in enumerate(sheaves):
        make_anchor_marker(
            system,
            f"visible reeving joint marker {i + 1}",
            sheave.GetPos() + chrono.ChVector3d(0, 0, SHEAVE_AXIS_SIGNS[i] * (0.5 * SHEAVE_WIDTH + 0.22)),
            0.10 if i != 1 else 0.14,
            color(0.04, 0.04, 0.05),
        )

    rope_shadow = MutableLine(system, "reeving rope dark silhouette", color(0.02, 0.025, 0.03), 11)
    rope = MutableLine(system, "reeving rope blue path", color(0.05, 0.32, 0.92), 7)
    springs = [
        add_support_spring(system, sheaves[0], sheaves[1], "left support spring-damper"),
        add_support_spring(system, sheaves[2], sheaves[1], "right support spring-damper"),
    ]
    items = {"sheaves": sheaves, "springs": springs, "rope_lines": [rope_shadow, rope], "reference_length": reference_rope_length()}
    update_visuals(items)
    return system, items


def update_visuals(items: dict) -> None:
    points = reeving_points(items["sheaves"])
    for line in items["rope_lines"]:
        line.update(points)


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_force: float, max_drop: float) -> dict:
    center = items["sheaves"][1].GetPos()
    velocity = items["sheaves"][1].GetPosDt()
    forces = [spring.GetForce() for spring in items["springs"]]
    lengths = [spring.GetLength() for spring in items["springs"]]
    rope_length = current_rope_length(items["sheaves"])
    return {
        "center": center,
        "velocity": velocity,
        "rope_length": rope_length,
        "length_error": rope_length - items["reference_length"],
        "spring_lengths": lengths,
        "spring_forces": forces,
        "max_abs_force": max(max_force, max(abs(f) for f in forces)),
        "max_drop": max(max_drop, abs(center.y - SHEAVE_POSITIONS[1][1])),
        "reference_length": items["reference_length"],
        "k": SUPPORT_STIFFNESS,
        "c": SUPPORT_DAMPING,
        "rope_k_per_length": ROPE_STIFFNESS_PER_LENGTH,
        "rope_d_per_length": ROPE_DAMPING_PER_LENGTH,
        "sheaves": len(items["sheaves"]),
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_force = 0.0
    max_drop = 0.0
    while system.GetChTime() < duration:
        update_visuals(items)
        state = diagnostics(system, items, max_force, max_drop)
        max_force = state["max_abs_force"]
        max_drop = state["max_drop"]
        system.DoStepDynamics(step)
    update_visuals(items)
    return system, items, diagnostics(system, items, max_force, max_drop)


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    c = state["center"]
    v = state["velocity"]
    lengths = state["spring_lengths"]
    forces = state["spring_forces"]
    print(
        f"t={system.GetChTime():.4f} center=({c.x:+.5f},{c.y:+.5f},{c.z:+.5f}) "
        f"vel=({v.x:+.5f},{v.y:+.5f},{v.z:+.5f}) "
        f"rope_length={state['rope_length']:.5f} reference_length={state['reference_length']:.5f} "
        f"length_error={state['length_error']:+.5f} "
        f"L1={lengths[0]:.5f} F1={forces[0]:+.3f} L2={lengths[1]:.5f} F2={forces[1]:+.3f} "
        f"max_abs_force={state['max_abs_force']:+.3f} max_drop={state['max_drop']:+.5f} "
        f"k={state['k']:.1f} c={state['c']:.1f} rope_k_per_length={state['rope_k_per_length']:.1e} "
        f"rope_d_per_length={state['rope_d_per_length']:.1e} sheaves={state['sheaves']} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} "
        f"links={state['links']} all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono three-sheave reeving spring system")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(6.0, -34.0, 12.0), chrono.ChVector3d(6.0, -9.5, 0.9))
    vis.AddTypicalLights()

    max_force = 0.0
    max_drop = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(items)
        state = diagnostics(system, items, max_force, max_drop)
        max_force = state["max_abs_force"]
        max_drop = state["max_drop"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_force, max_drop))
            next_log += 0.25


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, _items, state = simulate(args.duration, args.step)
        print_state(system, state)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

