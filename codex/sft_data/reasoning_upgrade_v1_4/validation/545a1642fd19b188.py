#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


STEP = 1.0e-3
END_TIME = 2.45
T_ACC_START = 0.05
T_ACC_END = 0.60
OMEGA_FINAL = 12.0
RADIUS_PULLEY = 0.09995
PULLEY_SPACING = 0.1 * math.pi
PULLEY_WIDTH = 0.12
BELT_Z = 0.070
BELT_PATCH_COUNT = 32

CENTER_LEFT = (0.0, 0.0)
CENTER_RIGHT = (PULLEY_SPACING, 0.0)


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def drive_omega(time: float) -> float:
    if time < T_ACC_START:
        return 0.0
    if time < T_ACC_END:
        return OMEGA_FINAL * (time - T_ACC_START) / (T_ACC_END - T_ACC_START)
    return OMEGA_FINAL


def drive_angle(time: float) -> float:
    if time <= T_ACC_START:
        return 0.0
    acceleration = OMEGA_FINAL / (T_ACC_END - T_ACC_START)
    if time < T_ACC_END:
        dt = time - T_ACC_START
        return 0.5 * acceleration * dt * dt
    ramp_angle = 0.5 * acceleration * (T_ACC_END - T_ACC_START) ** 2
    return ramp_angle + OMEGA_FINAL * (time - T_ACC_END)


def make_visual_plate(
    system: chrono.ChSystemNSC,
    name: str,
    pos: tuple[float, float, float],
    size: tuple[float, float, float],
    tint: chrono.ChColor,
    opacity: float,
) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(chrono.ChVector3d(*pos))
    body.GetVisualShape(0).SetColor(tint)
    body.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(body)
    return body


def make_pulley(
    system: chrono.ChSystemNSC,
    name: str,
    center: tuple[float, float],
    radius: float,
    width: float,
    tint: chrono.ChColor,
    stripe_tint: chrono.ChColor,
) -> chrono.ChBody:
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, radius, width, 1000, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(chrono.ChVector3d(center[0], center[1], 0.0))
    body.GetVisualShape(0).SetColor(tint)

    stripe = chrono.ChVisualShapeBox(radius * 1.55, 0.012, width * 1.08)
    stripe.SetColor(stripe_tint)
    body.AddVisualShape(stripe, chrono.ChFramed(chrono.ChVector3d(radius * 0.25, 0, 0)))
    system.AddBody(body)
    return body


def make_two_pulley_belt_path(
    left: tuple[float, float],
    right: tuple[float, float],
    radius: float,
    z: float,
    arc_samples: int = 18,
) -> list[chrono.ChVector3d]:
    lx, ly = left
    rx, ry = right
    points: list[chrono.ChVector3d] = []
    points.append(chrono.ChVector3d(lx, ly + radius, z))
    points.append(chrono.ChVector3d(rx, ry + radius, z))
    for i in range(1, arc_samples + 1):
        a = math.pi / 2.0 - math.pi * i / arc_samples
        points.append(chrono.ChVector3d(rx + radius * math.cos(a), ry + radius * math.sin(a), z))
    points.append(chrono.ChVector3d(lx, ly - radius, z))
    for i in range(1, arc_samples + 1):
        a = -math.pi / 2.0 - math.pi * i / arc_samples
        points.append(chrono.ChVector3d(lx + radius * math.cos(a), ly + radius * math.sin(a), z))
    return points


def make_polyline_body(
    system: chrono.ChSystemNSC,
    name: str,
    points: list[chrono.ChVector3d],
    tint: chrono.ChColor,
    thickness: float,
) -> chrono.ChBody:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    for start, end in zip(points, points[1:] + points[:1]):
        segment = chrono.ChVisualShapeSegment()
        segment.SetColor(tint)
        segment.SetThickness(thickness)
        segment.SetLineGeometry(chrono.ChLineSegment(start, end))
        body.AddVisualShape(segment)
    system.AddBody(body)
    return body


class PolylinePath:
    def __init__(self, points: list[chrono.ChVector3d]) -> None:
        self.points = points
        self.lengths: list[float] = []
        total = 0.0
        for a, b in zip(points, points[1:] + points[:1]):
            total += (b - a).Length()
            self.lengths.append(total)
        self.total_length = total

    def sample(self, distance: float) -> tuple[chrono.ChVector3d, chrono.ChVector3d]:
        if self.total_length <= 0:
            return self.points[0], chrono.ChVector3d(1, 0, 0)
        s = distance % self.total_length
        previous = 0.0
        for i, end_length in enumerate(self.lengths):
            if s <= end_length:
                a = self.points[i]
                b = self.points[(i + 1) % len(self.points)]
                seg_len = max(1.0e-12, end_length - previous)
                u = (s - previous) / seg_len
                point = a + (b - a) * u
                tangent = b - a
                tangent.Normalize()
                return point, tangent
            previous = end_length
        a = self.points[-1]
        b = self.points[0]
        tangent = b - a
        tangent.Normalize()
        return a, tangent


def make_belt_patch(
    system: chrono.ChSystemNSC,
    name: str,
    length: float,
    width: float,
    height: float,
    tint: chrono.ChColor,
) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(length, width, height, 1000, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def update_belt_patches(path: PolylinePath, patches: list[chrono.ChBody], offset: float, z_lift: float) -> None:
    spacing = path.total_length / len(patches)
    for i, patch in enumerate(patches):
        point, tangent = path.sample(offset + i * spacing)
        angle = math.atan2(tangent.y, tangent.x)
        patch.SetPos(point + chrono.ChVector3d(0, 0, z_lift))
        patch.SetRot(chrono.QuatFromAngleZ(angle))


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))
    make_visual_plate(
        system,
        "belt drive reference plate",
        (0.5 * PULLEY_SPACING, 0.0, -0.09),
        (0.56, 0.36, 0.020),
        color(0.78, 0.78, 0.74),
        0.30,
    )
    left = make_pulley(
        system,
        "velocity-controlled pulley",
        CENTER_LEFT,
        RADIUS_PULLEY,
        PULLEY_WIDTH,
        color(0.12, 0.36, 0.82),
        color(0.95, 0.52, 0.08),
    )
    right = make_pulley(
        system,
        "kinematically matched driven pulley",
        CENTER_RIGHT,
        RADIUS_PULLEY,
        PULLEY_WIDTH,
        color(0.10, 0.48, 0.30),
        color(0.95, 0.72, 0.12),
    )
    points = make_two_pulley_belt_path(CENTER_LEFT, CENTER_RIGHT, RADIUS_PULLEY, z=BELT_Z)
    make_polyline_body(system, "continuous belt path visual", points, color(0.04, 0.04, 0.045), 11)
    make_polyline_body(system, "belt centerline highlight", points, color(0.88, 0.18, 0.10), 3)
    path = PolylinePath(points)
    patches = [
        make_belt_patch(
            system,
            f"moving belt patch {i + 1:02d}",
            path.total_length / BELT_PATCH_COUNT * 0.70,
            0.026,
            0.018,
            color(0.16, 0.16, 0.17),
        )
        for i in range(BELT_PATCH_COUNT)
    ]
    items = {"left": left, "right": right, "path": path, "patches": patches}
    update_visuals(system, items)
    return system, items


def update_visuals(system: chrono.ChSystemNSC, items: dict) -> None:
    time = system.GetChTime()
    angle = drive_angle(time)
    omega = drive_omega(time)
    belt_offset = RADIUS_PULLEY * angle
    for pulley in (items["left"], items["right"]):
        pulley.SetRot(chrono.QuatFromAngleZ(angle))
        pulley.SetAngVelParent(chrono.ChVector3d(0, 0, omega))
    update_belt_patches(items["path"], items["patches"], belt_offset, z_lift=0.016)


def diagnostics(system: chrono.ChSystemNSC, items: dict, max_belt_speed: float) -> dict:
    omega = drive_omega(system.GetChTime())
    angle = drive_angle(system.GetChTime())
    sample = items["patches"][0].GetPos()
    return {
        "drive_angle": angle,
        "drive_omega": omega,
        "belt_speed": omega * RADIUS_PULLEY,
        "max_belt_speed": max_belt_speed,
        "sample_patch": sample,
        "path_length": items["path"].total_length,
        "patch_count": len(items["patches"]),
        "radius": RADIUS_PULLEY,
        "spacing": PULLEY_SPACING,
        "bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    max_belt_speed = 0.0
    while system.GetChTime() < duration:
        update_visuals(system, items)
        max_belt_speed = max(max_belt_speed, abs(drive_omega(system.GetChTime()) * RADIUS_PULLEY))
        system.DoStepDynamics(step)
    update_visuals(system, items)
    max_belt_speed = max(max_belt_speed, abs(drive_omega(system.GetChTime()) * RADIUS_PULLEY))
    state = diagnostics(system, items, max_belt_speed)
    return system, items, state


def vector_text(v: chrono.ChVector3d) -> str:
    return f"({v.x:+.6f},{v.y:+.6f},{v.z:+.6f})"


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} "
        f"drive_angle={state['drive_angle']:+.8f} "
        f"drive_omega={state['drive_omega']:+.8f} "
        f"belt_speed={state['belt_speed']:+.8f} "
        f"max_belt_speed={state['max_belt_speed']:+.8f} "
        f"sample_patch={vector_text(state['sample_patch'])} "
        f"path_length={state['path_length']:+.8f} "
        f"patches={state['patch_count']} "
        f"radius={state['radius']:+.5f} spacing={state['spacing']:+.8f} "
        f"bodies={state['bodies']} visible_bodies={state['bodies']} "
        f"links={state['links']} all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono two-pulley belt drive")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.16, -0.70, 0.42), chrono.ChVector3d(0.16, 0.0, 0.0))
    vis.AddTypicalLights()

    max_belt_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system, items)
        max_belt_speed = max(max_belt_speed, abs(drive_omega(system.GetChTime()) * RADIUS_PULLEY))
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_belt_speed))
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

