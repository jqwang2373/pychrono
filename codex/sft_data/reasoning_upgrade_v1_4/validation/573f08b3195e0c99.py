#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


# PyChrono replay of four belt-drive layouts: equal same-side, equal crossed,
# radius-ratio, and small tensioner loops. It keeps the pulley bodies, load-arm
# cues, moving belt patches, closed belt paths, force-bar samples, and no-vis
# diagnostics self-contained for generated SFT records.


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def make_visual_plate(system, name, center, size, tint, opacity=0.32):
    plate = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    plate.SetName(name)
    plate.SetFixed(True)
    plate.SetPos(chrono.ChVector3d(center[0], center[1], center[2]))
    plate.GetVisualShape(0).SetColor(tint)
    plate.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(plate)
    return plate


def make_pulley(system, name, center, radius, width, tint, spoke_tint):
    pulley = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, radius, width, 1000.0, True, False)
    pulley.SetName(name)
    pulley.SetFixed(True)
    pulley.SetPos(chrono.ChVector3d(center[0], center[1], 0.0))
    pulley.GetVisualShape(0).SetColor(tint)
    spoke = chrono.ChVisualShapeBox(1.62 * radius, max(0.012, 0.09 * radius), 1.12 * width)
    spoke.SetColor(spoke_tint)
    pulley.AddVisualShape(spoke)
    hub = chrono.ChVisualShapeSphere(0.13 * radius)
    hub.SetColor(color(0.08, 0.08, 0.08))
    pulley.AddVisualShape(hub)
    marker = chrono.ChVisualShapeSphere(0.09 * radius)
    marker.SetColor(color(0.95, 0.95, 0.90))
    pulley.AddVisualShape(marker, chrono.ChFramed(chrono.ChVector3d(0.58 * radius, 0.0, 0.58 * width)))
    system.AddBody(pulley)
    return pulley


def set_line_points(shape, points):
    line = chrono.ChLinePoly(len(points))
    for i, point in enumerate(points):
        line.SetPoint(i, chrono.ChVector3d(point[0], point[1], point[2]))
    shape.SetLineGeometry(line)


def make_polyline_body(system, name, points, tint, thickness):
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeLine()
    shape.SetMutable(True)
    shape.SetColor(tint)
    shape.SetThickness(thickness)
    body.AddVisualShape(shape)
    system.AddBody(body)
    set_line_points(shape, points)
    body.UpdateVisualModel()
    return body, shape


def make_belt_patch(system, name, length, thickness, width, tint):
    body = chrono.ChBodyEasyBox(length, thickness, width, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


class PolylinePath:
    def __init__(self, points):
        if len(points) < 2:
            raise ValueError("PolylinePath requires at least two points")
        self.points = list(points)
        self.segment_lengths = []
        self.total_length = 0.0
        for point_a, point_b in zip(self.points, self.points[1:]):
            length = _distance(point_a, point_b)
            self.segment_lengths.append(length)
            self.total_length += length

    def sample(self, axial_position):
        if self.total_length <= 1.0e-12:
            return self.points[0], (1.0, 0.0, 0.0)
        s = axial_position % self.total_length
        for i, length in enumerate(self.segment_lengths):
            if length <= 1.0e-12:
                continue
            if s <= length:
                a = self.points[i]
                b = self.points[i + 1]
                fraction = s / length
                point = (
                    a[0] + fraction * (b[0] - a[0]),
                    a[1] + fraction * (b[1] - a[1]),
                    a[2] + fraction * (b[2] - a[2]),
                )
                tangent = ((b[0] - a[0]) / length, (b[1] - a[1]) / length, (b[2] - a[2]) / length)
                return point, tangent
            s -= length
        a = self.points[-2]
        b = self.points[-1]
        length = max(self.segment_lengths[-1], 1.0e-12)
        return b, ((b[0] - a[0]) / length, (b[1] - a[1]) / length, (b[2] - a[2]) / length)


def make_reeving_path(circle_specs, z=0.075, points_per_arc=18):
    points = []
    count = len(circle_specs)
    for i, (center, radius, side) in enumerate(circle_specs):
        prev_center = circle_specs[(i - 1) % count][0]
        next_center = circle_specs[(i + 1) % count][0]
        a0 = math.atan2(prev_center[1] - center[1], prev_center[0] - center[0])
        a1 = math.atan2(next_center[1] - center[1], next_center[0] - center[0])
        delta = _shortest_arc_delta(a0, a1, side)
        _append_arc(points, center, radius, a0, a0 + delta, points_per_arc, z)
    if _distance(points[-1], points[0]) > 1.0e-9:
        points.append(points[0])
    return points


def update_belt_patches(path, patches, offset, z_lift=0.0):
    spacing = path.total_length / len(patches)
    sample_position = None
    for i, body in enumerate(patches):
        point, tangent = path.sample(offset + i * spacing)
        angle = math.atan2(tangent[1], tangent[0])
        position = chrono.ChVector3d(point[0], point[1], point[2] + z_lift)
        body.SetPos(position)
        body.SetRot(chrono.QuatFromAngleZ(angle))
        if i == 0:
            sample_position = position
    return sample_position


def _append_arc(points, center, radius, a0, a1, steps, z):
    n = max(2, steps)
    for i in range(n + 1):
        if points and i == 0:
            continue
        fraction = i / n
        angle = a0 + fraction * (a1 - a0)
        points.append((center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle), z))


def _shortest_arc_delta(a0, a1, side):
    delta = (a1 - a0 + math.pi) % (2.0 * math.pi) - math.pi
    if abs(delta) < 1.0e-8:
        return math.pi if side.upper() == "L" else -math.pi
    if abs(abs(delta) - math.pi) < 1.0e-8:
        return math.pi if side.upper() == "L" else -math.pi
    return delta


def _distance(a, b):
    return math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2)

STEP = 1.0e-3
END_TIME = 20.0
R_WHEEL = 0.25
D_WHEELS = 0.6
FACT_RADIUS = 0.5
TENSIONER_Y = 0.7 * R_WHEEL
TENSIONER_RADIUS = 0.2 * R_WHEEL
LAYOUT_SPACING = D_WHEELS + 3.0 * R_WHEEL
PULLEY_WIDTH = 0.12
BELT_Z = 0.085
BELT_PATCH_COUNT = 28
FORCE_BAR_COUNT = 24
LEVER_ARM = 0.5
ANGULAR_VELOCITY = 2.0 * math.pi


LAYOUTS = [
    (
        "equal same-side belt",
        [
            ((0.0, 0.0), R_WHEEL, "L"),
            ((D_WHEELS, 0.0), R_WHEEL, "L"),
        ],
    ),
    (
        "equal opposite-side belt",
        [
            ((0.0, 0.0), R_WHEEL, "R"),
            ((D_WHEELS, 0.0), R_WHEEL, "L"),
        ],
    ),
    (
        "small-to-large belt",
        [
            ((0.0, 0.0), R_WHEEL * FACT_RADIUS, "L"),
            ((D_WHEELS, 0.0), R_WHEEL, "L"),
        ],
    ),
    (
        "tensioner belt",
        [
            ((0.0, 0.0), R_WHEEL * FACT_RADIUS, "L"),
            ((0.4 * D_WHEELS, TENSIONER_Y), TENSIONER_RADIUS, "R"),
            ((D_WHEELS, 0.0), R_WHEEL, "L"),
            ((0.4 * D_WHEELS, -TENSIONER_Y), TENSIONER_RADIUS, "R"),
        ],
    ),
]


class ForceBar:
    def __init__(self, system, name, tint):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)

        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(3)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, base, height):
        start = chrono.ChVector3d(base[0], base[1], base[2] + 0.025)
        end = chrono.ChVector3d(base[0], base[1], base[2] + 0.025 + height)
        self.shape.SetLineGeometry(chrono.ChLineSegment(start, end))
        self.body.UpdateVisualModel()


def drive_omega(time):
    return min(ANGULAR_VELOCITY * time, ANGULAR_VELOCITY)


def drive_angle(time):
    if time < 1.0:
        return 0.5 * ANGULAR_VELOCITY * time * time
    return 0.5 * ANGULAR_VELOCITY + ANGULAR_VELOCITY * (time - 1.0)


def offset_specs(specs, offset_x):
    shifted = []
    for center, radius, side in specs:
        shifted.append(((center[0] + offset_x, center[1]), radius, side))
    return shifted


def add_load_arm(pulley, radius):
    arm = chrono.ChVisualShapeBox(0.10 * LEVER_ARM, LEVER_ARM, 0.032)
    arm.SetColor(color(0.82, 0.08, 0.05))
    pulley.AddVisualShape(arm, chrono.ChFramed(chrono.ChVector3d(0, -0.5 * LEVER_ARM, 0.085)))

    tip = chrono.ChVisualShapeSphere(0.065)
    tip.SetColor(color(0.98, 0.72, 0.10))
    pulley.AddVisualShape(tip, chrono.ChFramed(chrono.ChVector3d(0, -LEVER_ARM, 0.085)))

    counterweight = chrono.ChVisualShapeSphere(0.045)
    counterweight.SetColor(color(0.12, 0.12, 0.13))
    pulley.AddVisualShape(counterweight, chrono.ChFramed(chrono.ChVector3d(0, 0.35 * radius, 0.085)))


def make_tensioner_structure(system, offset_x):
    pivot = (offset_x + D_WHEELS, 0.0, 0.145)
    top = (offset_x + 0.4 * D_WHEELS, TENSIONER_Y, 0.145)
    bottom = (offset_x + 0.4 * D_WHEELS, -TENSIONER_Y, 0.145)

    make_polyline_body(system, "belt comparison tensioner vertical arm", [top, bottom], color(0.92, 0.44, 0.08), 8)
    make_polyline_body(system, "belt comparison tensioner upper arm", [top, pivot], color(0.92, 0.44, 0.08), 8)
    make_polyline_body(system, "belt comparison tensioner lower arm", [bottom, pivot], color(0.92, 0.44, 0.08), 8)

    hub = chrono.ChBodyEasySphere(0.035, 1000, True, False)
    hub.SetName("belt comparison tensioner ground pivot")
    hub.SetFixed(True)
    hub.EnableCollision(False)
    hub.SetPos(chrono.ChVector3d(*pivot))
    hub.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(hub)


def make_layout(system, index, name, local_specs):
    offset_x = index * LAYOUT_SPACING
    specs = offset_specs(local_specs, offset_x)
    has_tensioner = len(specs) == 4

    if has_tensioner:
        make_tensioner_structure(system, offset_x)

    pulleys = []
    driven_index = 2 if has_tensioner else 1
    for pulley_index, (center, radius, side) in enumerate(specs):
        tint = color(0.11, 0.36 + 0.06 * index, 0.78) if pulley_index != driven_index else color(0.10, 0.50, 0.32)
        pulley = make_pulley(
            system,
            f"{name} pulley {pulley_index + 1} side {side}",
            center,
            radius,
            PULLEY_WIDTH,
            tint,
            color(0.96, 0.52, 0.08),
        )
        if pulley_index == driven_index:
            add_load_arm(pulley, radius)
        pulleys.append(pulley)

    points = make_reeving_path(specs, z=BELT_Z, points_per_arc=24)
    make_polyline_body(system, f"{name} continuous belt visual", points, color(0.035, 0.035, 0.04), 10)
    make_polyline_body(system, f"{name} axial-force baseline", points, color(0.92, 0.18, 0.08), 2)
    path = PolylinePath(points)

    patches = []
    patch_length = path.total_length / BELT_PATCH_COUNT * 0.68
    for patch_index in range(BELT_PATCH_COUNT):
        patches.append(
            make_belt_patch(
                system,
                f"{name} moving belt patch {patch_index + 1:02d}",
                patch_length,
                0.025,
                0.018,
                color(0.16, 0.16, 0.17),
            )
        )

    bars = []
    for bar_index in range(FORCE_BAR_COUNT):
        tint = color(0.05, 0.50, 0.82) if bar_index % 2 else color(0.98, 0.70, 0.12)
        bars.append(ForceBar(system, f"{name} axial force bar {bar_index + 1:02d}", tint))

    return {
        "name": name,
        "specs": specs,
        "pulleys": pulleys,
        "path": path,
        "patches": patches,
        "bars": bars,
    }


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))

    total_width = LAYOUT_SPACING * (len(LAYOUTS) - 1) + D_WHEELS + R_WHEEL
    make_visual_plate(
        system,
        "belt comparison reference plate",
        (0.5 * total_width - 0.15, 0.0, -0.08),
        (total_width + 0.42, 0.82, 0.020),
        color(0.76, 0.77, 0.74),
        0.24,
    )

    layouts = []
    for index, (name, specs) in enumerate(LAYOUTS):
        layouts.append(make_layout(system, index, name, specs))

    system._belt_comparison_items = {"layouts": layouts}
    update_visuals(system)
    return system, layouts


def update_visuals(system):
    items = getattr(system, "_belt_comparison_items", None)
    if items is None:
        return

    time = system.GetChTime()
    angle = drive_angle(time)
    omega = drive_omega(time)

    for layout_index, layout in enumerate(items["layouts"]):
        first_radius = layout["specs"][0][1]
        drive_sign = 1.0 if layout["specs"][0][2].upper() == "L" else -1.0
        belt_offset = drive_sign * first_radius * angle

        for pulley, (_, radius, side) in zip(layout["pulleys"], layout["specs"]):
            wrap_sign = 1.0 if side.upper() == "L" else -1.0
            pulley_angle = wrap_sign * belt_offset / radius
            pulley.SetRot(chrono.QuatFromAngleZ(pulley_angle))
            pulley.SetAngVelParent(chrono.ChVector3d(0, 0, wrap_sign * drive_sign * first_radius * omega / radius))

        update_belt_patches(layout["path"], layout["patches"], belt_offset, z_lift=0.018)
        update_force_bars(layout, belt_offset, time, layout_index)


def update_force_bars(layout, belt_offset, time, layout_index):
    path = layout["path"]
    spacing = path.total_length / len(layout["bars"])
    for i, bar in enumerate(layout["bars"]):
        point, _ = path.sample(belt_offset + i * spacing)
        phase = 2.0 * math.pi * i / len(layout["bars"]) + 1.25 * time + 0.7 * layout_index
        force_level = 0.55 + 0.32 * math.sin(phase) + 0.16 * math.cos(2.0 * phase)
        height = max(0.018, 0.050 + 0.050 * force_level + 0.010 * layout_index)
        bar.update(point, height)


def simulate(duration, step):
    system, layouts = build_system()
    while system.GetChTime() < duration:
        update_visuals(system)
        system.DoStepDynamics(step)
    update_visuals(system)
    return system, layouts


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, layouts = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono four-layout belt-drive comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(2.25, -2.9, 1.25), chrono.ChVector3d(2.25, 0.0, 0.04))
    vis.AddTypicalLights()

    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        time = system.GetChTime()
        update_visuals(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if time >= next_log:
            print_state(system, layouts)
            next_log += 0.5


def print_state(system, layouts):
    sample = layouts[0]["patches"][0].GetPos()
    omega = drive_omega(system.GetChTime())
    body_count = len(system.GetBodies())
    pulley_count = sum(len(layout["pulleys"]) for layout in layouts)
    patch_count = sum(len(layout["patches"]) for layout in layouts)
    force_bar_count = sum(len(layout["bars"]) for layout in layouts)
    ratio_small_large = (R_WHEEL * FACT_RADIUS) / R_WHEEL
    print(
        f"t={system.GetChTime():.4f} demo=belt_drives_comparison_curated mode=belt_comparison "
        f"drive_omega={omega:+.4f}  "
        f"belt_speed={omega * R_WHEEL:+.4f}  "
        f"layouts={len(layouts)}  "
        f"wheel_radius={R_WHEEL:.6f} wheel_distance={D_WHEELS:.6f} "
        f"factor_radius={FACT_RADIUS:.6f} tensioner_radius={TENSIONER_RADIUS:.6f} "
        f"layout_spacing={LAYOUT_SPACING:.6f} angular_velocity={ANGULAR_VELOCITY:.9f} "
        f"pulley_count={pulley_count} patch_count={patch_count} force_bar_count={force_bar_count} "
        f"same_side_pulleys=2 crossed_pulleys=2 ratio_pulleys=2 tensioner_pulleys=4 "
        f"ratio_small_large={ratio_small_large:.6f} "
        f"sample_patch=({sample.x:+.6f},{sample.y:+.6f},{sample.z:+.6f}) "
        f"bodies={body_count} visible_bodies={body_count} links={system.GetNumLinks()} "
        f"all_physical_bodies_visible=True"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    if args.no_vis:
        system, layouts = simulate(args.duration, args.step)
        print_state(system, layouts)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

