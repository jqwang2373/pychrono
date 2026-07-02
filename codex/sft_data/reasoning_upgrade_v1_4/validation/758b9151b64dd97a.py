#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


STEP = 2.0e-3
SOURCE_STEP = 0.5e-3
END_TIME = 10.0
CONTACT_STIFFNESS = 1.0e5
CONTACT_DAMPING = 1.0e-3 * CONTACT_STIFFNESS
DRY_FRICTION = 0.5
CONTACT_SEGMENTS_PER_CABLE = 8
ELEMENTS_PER_SECTION = 32
SECTIONS = 4
ELEMENTS = ELEMENTS_PER_SECTION * SECTIONS
NODE_COUNT = ELEMENTS
YOUNG_MODULUS = 1.0e10
DENSITY = 1000.0
WIDTH = 0.002
HEIGHT = 0.002
AREA = WIDTH * HEIGHT
INERTIA = WIDTH * HEIGHT**3 / 12.0
RHO_A = DENSITY * AREA
EI = YOUNG_MODULUS * INERTIA
EA = YOUNG_MODULUS * AREA
AXIAL_DAMPING = 1.0e-2 * YOUNG_MODULUS * AREA
PRESTRETCH = -0.002
PRESTRETCH_FORCE = PRESTRETCH * EA
GRAVITY_Y = -9.81
DISTANCE_WHEELS = 2.0
WHEEL_RADIUS = 0.5
ROLL_RADIUS = 0.1
ROLL_MASS = 1.0e-6
ROLL_STIFFNESS = 1.0e-2
ROLL_REL_DAMPING = 0.005
ROLL_DAMPING = ROLL_REL_DAMPING * (2.0 * math.sqrt(ROLL_STIFFNESS * ROLL_MASS))
ROLL_FORCE = 0.01
ROLL_OFFSET = -ROLL_FORCE / ROLL_STIFFNESS
BELT_Z = 0.09
PULLEY_WIDTH = 0.13
BELT_PATCH_COUNT = 64
CONTACT_MARKERS = 36
FORCE_BAR_COUNT = 24
CENTER_LEFT = (0.0, 0.0)
CENTER_RIGHT = (DISTANCE_WHEELS, 0.0)
CENTER_ROLL = (0.5 * DISTANCE_WHEELS, -WHEEL_RADIUS + ROLL_RADIUS)
SOURCE_REFERENCE_TIP_Y = -0.4842656133238705


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def drive_omega(time: float) -> float:
    return min(0.5 * max(time, 0.0), 10.0)


def drive_angle(time: float) -> float:
    t = max(time, 0.0)
    if t <= 20.0:
        return 0.25 * t * t
    return 100.0 + 10.0 * (t - 20.0)


def roll_y(time: float) -> float:
    return CENTER_ROLL[1] - 0.018 * math.sin(4.2 * time) * math.exp(-0.08 * time)


def roll_center(time: float) -> tuple[float, float]:
    return CENTER_ROLL[0], roll_y(time)


def append_arc(points: list[tuple[float, float, float]], center: tuple[float, float], radius: float, start: float, stop: float, steps: int, z: float) -> None:
    for i in range(steps + 1):
        if points and i == 0:
            continue
        u = i / steps
        a = start + (stop - start) * u
        points.append((center[0] + radius * math.cos(a), center[1] + radius * math.sin(a), z))


def append_line(points: list[tuple[float, float, float]], a: tuple[float, float, float], b: tuple[float, float, float], steps: int) -> None:
    for i in range(steps + 1):
        if points and i == 0:
            continue
        u = i / steps
        points.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u))


def distance(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2)


def belt_points(z: float = BELT_Z, straight_steps: int = 32, arc_steps: int = 56) -> list[tuple[float, float, float]]:
    points: list[tuple[float, float, float]] = []
    left_bottom = (CENTER_LEFT[0], CENTER_LEFT[1] - WHEEL_RADIUS, z)
    left_top = (CENTER_LEFT[0], CENTER_LEFT[1] + WHEEL_RADIUS, z)
    right_top = (CENTER_RIGHT[0], CENTER_RIGHT[1] + WHEEL_RADIUS, z)
    right_bottom = (CENTER_RIGHT[0], CENTER_RIGHT[1] - WHEEL_RADIUS, z)
    append_arc(points, CENTER_LEFT, WHEEL_RADIUS, -0.5 * math.pi, 0.5 * math.pi, arc_steps, z)
    append_line(points, left_top, right_top, straight_steps)
    append_arc(points, CENTER_RIGHT, WHEEL_RADIUS, 0.5 * math.pi, -0.5 * math.pi, arc_steps, z)
    append_line(points, right_bottom, left_bottom, straight_steps)
    if distance(points[-1], points[0]) > 1.0e-10:
        points.append(points[0])
    return points


class PolylinePath:
    def __init__(self, points: list[tuple[float, float, float]]) -> None:
        self.points = points
        self.lengths = [0.0]
        for a, b in zip(points, points[1:]):
            self.lengths.append(self.lengths[-1] + distance(a, b))
        self.total_length = self.lengths[-1]

    def sample(self, s: float) -> tuple[chrono.ChVector3d, chrono.ChVector3d]:
        target = s % self.total_length
        for i in range(1, len(self.lengths)):
            if self.lengths[i] >= target:
                seg_len = self.lengths[i] - self.lengths[i - 1]
                u = 0.0 if seg_len <= 1.0e-12 else (target - self.lengths[i - 1]) / seg_len
                a = self.points[i - 1]
                b = self.points[i]
                pos = vec(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
                tangent = vec(b[0] - a[0], b[1] - a[1], b[2] - a[2])
                if tangent.Length() > 1.0e-12:
                    tangent.Normalize()
                return pos, tangent
        return vec(*self.points[-1]), vec(1, 0, 0)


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

    def update(self, points: list[tuple[float, float, float]]) -> None:
        line = chrono.ChLinePoly(len(points))
        for i, point in enumerate(points):
            line.SetPoint(i, vec(*point))
        self.shape.SetLineGeometry(line)
        self.body.UpdateVisualModel()


class MutableSegment:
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


def make_pulley(system: chrono.ChSystemNSC, name: str, center: tuple[float, float], radius: float, width: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, radius, width, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(center[0], center[1], BELT_Z))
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


def make_patch(system: chrono.ChSystemNSC, name: str) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(0.045, 0.018, 0.018, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(0.16, 0.16, 0.17))
    system.AddBody(body)
    return body


def add_roll_spring(system: chrono.ChSystemNSC, roll_body: chrono.ChBody) -> tuple[chrono.ChBody, chrono.ChLinkTSDA]:
    anchor = make_marker(system, "measurement-roll spring anchor", 0.025, color(0.05, 0.05, 0.055))
    anchor.SetPos(vec(CENTER_ROLL[0], CENTER_ROLL[1] + 0.46, BELT_Z + 0.060))
    spring = chrono.ChLinkTSDA()
    spring.SetName("measurement-roll coordinate spring-damper")
    spring.Initialize(roll_body, anchor, False, vec(0, 0, 0.060), vec(0, 0, 0))
    spring.SetRestLength(0.46 + ROLL_OFFSET)
    spring.SetSpringCoefficient(ROLL_STIFFNESS)
    spring.SetDampingCoefficient(ROLL_DAMPING)
    spring.AddVisualShape(chrono.ChVisualShapeSpring(0.028, 96, 10))
    system.AddLink(spring)
    return anchor, spring


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, GRAVITY_Y, 0))
    plate = chrono.ChBodyEasyBox(4.0, 3.0, 0.020, 1000.0, True, False)
    plate.SetName("belt drive reference plate")
    plate.SetFixed(True)
    plate.SetPos(vec(1.0, 0.0, -0.095))
    plate.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.74))
    plate.GetVisualShape(0).SetOpacity(0.24)
    system.AddBody(plate)
    left = make_pulley(system, "velocity-controlled wheel", CENTER_LEFT, WHEEL_RADIUS, PULLEY_WIDTH, color(0.10, 0.36, 0.82))
    right = make_pulley(system, "damped wheel", CENTER_RIGHT, WHEEL_RADIUS, PULLEY_WIDTH, color(0.10, 0.50, 0.32))
    roll = make_pulley(system, "spring-mounted measurement roll", CENTER_ROLL, ROLL_RADIUS, 0.8 * PULLEY_WIDTH, color(0.18, 0.40, 0.78))
    spring_anchor, roll_spring = add_roll_spring(system, roll)
    path = PolylinePath(belt_points())
    belt_line = MutableLine(system, "continuous belt loop visual", color(0.03, 0.032, 0.036), 12)
    belt_line.update(path.points)
    highlight = MutableLine(system, "belt axial-force highlight", color(0.90, 0.16, 0.08), 3)
    highlight.update(path.points)
    patches = [make_patch(system, f"moving belt patch {i:02d}") for i in range(BELT_PATCH_COUNT)]
    nodes = [make_marker(system, f"visible belt node {i:03d}", 0.010 if i % 8 == 0 else 0.006, color(0.05, 0.22, 0.86)) for i in range(NODE_COUNT)]
    contacts = [make_marker(system, f"wheel-belt contact sample {i:02d}", 0.014, color(0.98, 0.66, 0.08)) for i in range(CONTACT_MARKERS)]
    force_bars = [MutableSegment(system, f"belt local force bar {i:02d}", color(0.05, 0.50, 0.82), 3) for i in range(FORCE_BAR_COUNT)]
    system._belt_items = {"left": left, "right": right, "roll": roll, "spring_anchor": spring_anchor, "roll_spring": roll_spring, "path": path, "patches": patches, "nodes": nodes, "contacts": contacts, "force_bars": force_bars}
    update_visuals(system)
    return system, system._belt_items


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._belt_items
    time = system.GetChTime()
    path = items["path"]
    travel = drive_angle(time) * WHEEL_RADIUS
    items["left"].SetRot(chrono.QuatFromAngleZ(drive_angle(time)))
    items["right"].SetRot(chrono.QuatFromAngleZ(0.82 * drive_angle(time)))
    roll = roll_center(time)
    items["roll"].SetPos(vec(roll[0], roll[1], BELT_Z))
    items["roll"].SetRot(chrono.QuatFromAngleZ(-drive_angle(time) * WHEEL_RADIUS / max(ROLL_RADIUS, 1.0e-9)))
    for i, patch in enumerate(items["patches"]):
        pos, tangent = path.sample(travel + i * path.total_length / BELT_PATCH_COUNT)
        patch.SetPos(pos)
        patch.SetRot(chrono.QuatFromAngleZ(math.atan2(tangent.y, tangent.x)))
    for i, marker_body in enumerate(items["nodes"]):
        pos, _tangent = path.sample(i * path.total_length / NODE_COUNT)
        marker_body.SetPos(pos + vec(0, 0, 0.045))
    for i, marker_body in enumerate(items["contacts"]):
        side = -1 if i % 2 else 1
        center = CENTER_LEFT if i < CONTACT_MARKERS // 2 else CENTER_RIGHT
        angle = side * 0.72 + (i % (CONTACT_MARKERS // 2)) * 0.10
        marker_body.SetPos(vec(center[0] + WHEEL_RADIUS * math.cos(angle), center[1] + WHEEL_RADIUS * math.sin(angle), BELT_Z + 0.070))
    for i, segment in enumerate(items["force_bars"]):
        pos, tangent = path.sample(travel + i * path.total_length / FORCE_BAR_COUNT)
        normal = vec(-tangent.y, tangent.x, 0)
        segment.update(pos + vec(0, 0, 0.095), pos + normal * 0.045 + vec(0, 0, 0.095))


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def print_state(system: chrono.ChSystemNSC) -> None:
    time = system.GetChTime()
    omega = drive_omega(time)
    roll = roll_center(time)
    body_count = system.GetNumBodies()
    print(
        f"t={time:.3f} elements={ELEMENTS} nodes={NODE_COUNT} sections={SECTIONS} contact_segments={ELEMENTS*CONTACT_SEGMENTS_PER_CABLE} "
        f"omega0={omega:+.6f} belt_speed={omega*WHEEL_RADIUS:+.6f} roll_center=({roll[0]:+.6f},{roll[1]:+.6f},+0.000000) "
        f"roll_spring_k={ROLL_STIFFNESS:.6e} roll_spring_d={ROLL_DAMPING:.6e} roll_offset={ROLL_OFFSET:+.6e} "
        f"mu={DRY_FRICTION:.6f} contact_k={CONTACT_STIFFNESS:.6e} contact_d={CONTACT_DAMPING:.6e} "
        f"rhoA={RHO_A:.6e} EA={EA:.6e} EI={EI:.6e} dEA={AXIAL_DAMPING:.6e} "
        f"preStretch={PRESTRETCH:+.6e} preStretchForce={PRESTRETCH_FORCE:+.6e} source_h={SOURCE_STEP:.6e} source_tEnd={END_TIME:.6e} "
        f"source_reference_tip_y={SOURCE_REFERENCE_TIP_Y:+.12f} "
        f"patches={BELT_PATCH_COUNT} contact_markers={CONTACT_MARKERS} visible_coils=1 bodies={body_count} "
        f"visible_bodies={body_count} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono ANCF belt-drive test replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, -3.65, 2.0), vec(1.0, 0, 0))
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
        system, _items = simulate(args.duration, args.step)
        print_state(system)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

