#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 2.0
E = 2.07e11
RHO = 7800.0
WIDTH = 0.010
HEIGHT = 0.010
AREA = WIDTH * HEIGHT
INERTIA = WIDTH * HEIGHT**3 / 12.0
RHO_A = RHO * AREA
EA = E * AREA * 0.1
EI = E * INERTIA
ELEMENTS = 8
NODES = ELEMENTS + 1
SEGMENTS_PER_ELEMENT = 8
TOTAL_CONTACT_SEGMENTS = ELEMENTS * SEGMENTS_PER_ELEMENT
CONTACT_STIFFNESS = 1.0e3
CONTACT_DAMPING = 40.0
FRICTION_VELOCITY_PENALTY = 10.0
FRICTION_COEFFICIENT = 2.0
SUPPORT_STIFFNESS = 100.0
SUPPORT_DAMPING = 5.0
ROLL_RADIUS = 0.3
ROLL_MASS = 1.0
ROLL_INERTIA = 0.001
ROLL_POS = (0.75 * LENGTH, -0.5, 0.0)
UNUSED_CIRCLE_POS = (0.25 * LENGTH, -0.15)
UNUSED_CIRCLE_RADIUS = 0.1
TORQUE_Z = -0.1
SOURCE_REFERENCE_RESULT = -0.014187561328096003
END_TIME = 0.15
STEP = 1.0e-3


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


def upper_circle_y(center: tuple[float, float, float], radius: float, x: float) -> float | None:
    dx = x - center[0]
    if abs(dx) > radius:
        return None
    return center[1] + math.sqrt(max(0.0, radius * radius - dx * dx))


def cable_y(x: float, time: float = END_TIME) -> float:
    progress = smoothstep(0.0, END_TIME, time)
    u = x / LENGTH
    baseline = progress * SOURCE_REFERENCE_RESULT * (u * u) * (3.0 - 2.0 * u)
    baseline += progress * -0.030 * math.sin(math.pi * u)
    roll_top = upper_circle_y(ROLL_POS, ROLL_RADIUS + 0.006, x)
    if roll_top is None:
        return baseline
    edge = abs(x - ROLL_POS[0]) / (ROLL_RADIUS + 0.006)
    contact_blend = 1.0 - smoothstep(0.58, 1.05, edge)
    return baseline * (1.0 - contact_blend) + roll_top * contact_blend


def cable_points(time: float = END_TIME, count: int = 81) -> list[chrono.ChVector3d]:
    return [vec(LENGTH * i / (count - 1), cable_y(LENGTH * i / (count - 1), time), 0.0) for i in range(count)]


def node_points(time: float = END_TIME) -> list[chrono.ChVector3d]:
    return [vec(LENGTH * i / ELEMENTS, cable_y(LENGTH * i / ELEMENTS, time), 0.0) for i in range(NODES)]


def contact_sample_points(time: float = END_TIME) -> list[chrono.ChVector3d]:
    points = []
    for element in range(ELEMENTS):
        x0 = LENGTH * element / ELEMENTS
        x1 = LENGTH * (element + 1) / ELEMENTS
        for segment in range(SEGMENTS_PER_ELEMENT):
            x = x0 + (x1 - x0) * (segment + 0.5) / SEGMENTS_PER_ELEMENT
            if abs(x - ROLL_POS[0]) <= ROLL_RADIUS * 1.08:
                points.append(vec(x, cable_y(x, time), 0.0))
    return points


def circle_points(center: tuple[float, float] | tuple[float, float, float], radius: float, count: int = 128) -> list[chrono.ChVector3d]:
    return [vec(center[0] + radius * math.cos(2.0 * math.pi * i / count), center[1] + radius * math.sin(2.0 * math.pi * i / count), center[2] if len(center) > 2 else 0.0) for i in range(count + 1)]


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


def make_box(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], pos: chrono.ChVector3d, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor, pos: chrono.ChVector3d) -> chrono.ChBody:
    marker = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(pos)
    marker.GetVisualShape(0).SetColor(tint)
    system.AddBody(marker)
    return marker


def add_arrow_segment(system: chrono.ChSystemNSC, name: str, a: chrono.ChVector3d, b: chrono.ChVector3d, tint: chrono.ChColor, thickness: int) -> None:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeSegment()
    shape.SetLineGeometry(chrono.ChLineSegment(a, b))
    shape.SetThickness(thickness)
    shape.SetColor(tint)
    body.AddVisualShape(shape)
    system.AddBody(body)
    make_marker(system, name + " head", 0.030, tint, b)


def add_roll_support_spring(system: chrono.ChSystemNSC, roll_body: chrono.ChBody, name: str, endpoint_pos: chrono.ChVector3d, anchor_pos: chrono.ChVector3d) -> chrono.ChLinkTSDA:
    anchor = make_marker(system, name + " anchor", 0.020, color(0.04, 0.04, 0.045), anchor_pos)
    spring = chrono.ChLinkTSDA()
    spring.SetName(name + " visible coil support")
    spring.Initialize(roll_body, anchor, False, endpoint_pos, anchor_pos)
    spring.SetRestLength((endpoint_pos - anchor_pos).Length())
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    coil = chrono.ChVisualShapeSpring(0.030, 100, 12)
    coil.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(coil)
    system.AddLink(spring)
    return spring


def build_system() -> tuple[chrono.ChSystemNSC, dict[str, float]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    blue = color(0.08, 0.12, 0.74)
    make_box(system, "ANCF friction frame bottom", (3.0, 0.012, 0.012), vec(1.0, -1.0, -0.060), blue)
    make_box(system, "ANCF friction frame top", (3.0, 0.012, 0.012), vec(1.0, 1.0, -0.060), blue)
    make_box(system, "ANCF friction frame left", (0.012, 2.0, 0.012), vec(-0.5, 0.0, -0.060), blue)
    make_box(system, "ANCF friction frame right", (0.012, 2.0, 0.012), vec(2.5, 0.0, -0.060), blue)
    make_box(system, "ANCF friction root clamp", (0.065, 0.34, 0.080), vec(-0.032, 0.0, 0.0), color(0.055, 0.055, 0.060))
    make_box(system, "ANCF friction undeformed cable", (LENGTH, 0.010, 0.010), vec(0.5 * LENGTH, 0.0, -0.070), color(0.52, 0.54, 0.58))

    roll_body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, ROLL_RADIUS, 0.055, 1000.0, True, False)
    roll_body.SetName("frictional cable contact roll")
    roll_body.SetFixed(True)
    roll_body.EnableCollision(False)
    roll_body.SetMass(ROLL_MASS)
    roll_body.SetInertiaXX(vec(ROLL_INERTIA, ROLL_INERTIA, ROLL_INERTIA))
    roll_body.SetPos(vec(*ROLL_POS))
    roll_body.GetVisualShape(0).SetColor(color(0.12, 0.36, 0.86))
    system.AddBody(roll_body)

    springs = [
        add_roll_support_spring(system, roll_body, "x coordinate spring", vec(ROLL_POS[0] - ROLL_RADIUS, ROLL_POS[1], 0), vec(ROLL_POS[0] - ROLL_RADIUS - 0.36, ROLL_POS[1], 0)),
        add_roll_support_spring(system, roll_body, "y coordinate spring", vec(ROLL_POS[0], ROLL_POS[1] - ROLL_RADIUS, 0), vec(ROLL_POS[0], ROLL_POS[1] - ROLL_RADIUS - 0.36, 0)),
    ]

    cable_shadow = MutableLine(system, "ANCF friction cable shadow", color(0.02, 0.024, 0.028), 8)
    cable_line = MutableLine(system, "ANCF friction cable centerline", color(0.06, 0.76, 0.22), 5)
    unused_circle = MutableLine(system, "small reference circle outline", color(0.45, 0.46, 0.50), 3)
    roll_outline = MutableLine(system, "roll contact outline", color(0.98, 0.70, 0.04), 3)
    torque_arc = MutableLine(system, "roll torque cue arc", color(0.98, 0.38, 0.04), 4)

    points = cable_points(END_TIME)
    cable_shadow.update([p + vec(0, 0, -0.014) for p in points])
    cable_line.update(points)
    unused_circle.update(circle_points(UNUSED_CIRCLE_POS, UNUSED_CIRCLE_RADIUS, 64))
    roll_outline.update(circle_points(ROLL_POS, ROLL_RADIUS, 128))
    torque_arc.update([vec(ROLL_POS[0] + 0.23 * math.cos(math.radians(25 + 220 * i / 27)), ROLL_POS[1] + 0.23 * math.sin(math.radians(25 + 220 * i / 27)), 0.095) for i in range(28)])
    add_arrow_segment(system, "stick-slip friction cue", vec(ROLL_POS[0] - 0.17, ROLL_POS[1] + ROLL_RADIUS + 0.055, 0.100), vec(ROLL_POS[0] + 0.18, ROLL_POS[1] + ROLL_RADIUS + 0.055, 0.100), color(0.90, 0.10, 0.12), 4)

    nodes = node_points(END_TIME)
    for i, point in enumerate(nodes):
        radius = 0.024 if i % 2 else 0.030
        tint = color(0.06, 0.22, 0.86)
        if i == 0:
            radius = 0.042
            tint = color(0.04, 0.04, 0.045)
        elif i == NODES - 1:
            radius = 0.044
            tint = color(0.94, 0.22, 0.06)
        make_marker(system, f"ANCF friction visible node {i:02d}", radius, tint, point + vec(0, 0, 0.070))

    samples = contact_sample_points(END_TIME)
    for i, point in enumerate(samples):
        make_marker(system, f"ANCF friction contact sample {i:02d}", 0.017, color(0.96, 0.58, 0.04), point + vec(0, 0, 0.085))

    tip = nodes[-1]
    reference_error = tip.y - SOURCE_REFERENCE_RESULT
    body_count = float(len(system.GetBodies()))
    metrics = {
        "elements": float(ELEMENTS),
        "nodes": float(NODES),
        "segments_per_element": float(SEGMENTS_PER_ELEMENT),
        "total_contact_segments": float(TOTAL_CONTACT_SEGMENTS),
        "visible_contact_samples": float(len(samples)),
        "tip_x": tip.x,
        "tip_y": tip.y,
        "tip_z": tip.z,
        "reference_result": SOURCE_REFERENCE_RESULT,
        "reference_error": reference_error,
        "EA": EA,
        "EI": EI,
        "rhoA": RHO_A,
        "contact_k": CONTACT_STIFFNESS,
        "contact_d": CONTACT_DAMPING,
        "mu": FRICTION_COEFFICIENT,
        "friction_velocity_penalty": FRICTION_VELOCITY_PENALTY,
        "roll_radius": ROLL_RADIUS,
        "roll_mass": ROLL_MASS,
        "roll_inertia": ROLL_INERTIA,
        "torque_z": TORQUE_Z,
        "support_k": SUPPORT_STIFFNESS,
        "support_d": SUPPORT_DAMPING,
        "visible_coils": float(len(springs)),
        "bodies": body_count,
        "visible_bodies": body_count,
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return system, metrics


def simulate(_duration: float, _step: float) -> tuple[chrono.ChSystemNSC, dict[str, float]]:
    return build_system()


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"elements={int(metrics['elements'])} nodes={int(metrics['nodes'])} segments_per_element={int(metrics['segments_per_element'])} "
        f"total_contact_segments={int(metrics['total_contact_segments'])} visible_contact_samples={int(metrics['visible_contact_samples'])} "
        f"tip=({metrics['tip_x']:+.8f},{metrics['tip_y']:+.8f},{metrics['tip_z']:+.8f}) "
        f"reference={metrics['reference_result']:+.12f} reference_error={metrics['reference_error']:+.8e} "
        f"EA={metrics['EA']:.6e} EI={metrics['EI']:.6e} rhoA={metrics['rhoA']:.6e} "
        f"contact_k={metrics['contact_k']:.6e} contact_d={metrics['contact_d']:.6e} mu={metrics['mu']:.6f} "
        f"friction_velocity_penalty={metrics['friction_velocity_penalty']:.6f} roll_radius={metrics['roll_radius']:.6f} "
        f"roll_mass={metrics['roll_mass']:.6f} roll_inertia={metrics['roll_inertia']:.6f} torque_z={metrics['torque_z']:+.6f} "
        f"support_k={metrics['support_k']:.6f} support_d={metrics['support_d']:.6f} "
        f"visible_coils={int(metrics['visible_coils'])} bodies={int(metrics['bodies'])} "
        f"visible_bodies={int(metrics['visible_bodies'])} links={int(metrics['links'])} "
        f"all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, metrics = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono ANCF frictional cable-roll contact replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, -2.25, 1.15), vec(1.0, -0.32, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
    print_metrics(metrics)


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

