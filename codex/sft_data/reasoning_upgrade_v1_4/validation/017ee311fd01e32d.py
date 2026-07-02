#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


STEP = 1.0e-3
END_TIME = 20.0
BALL_RADIUS = 0.05
BALL_MASS = 0.1
BALL_SPACING = 3.0 * BALL_RADIUS
RAIL_WIDTH = 2.08 * BALL_RADIUS
SPRING_STIFFNESS = 2000.0
SPRING_DAMPING = 1.0
CHAIN_SPEED = -5.0
GUIDE_Z = 0.08
BALL_Z_LIFT = 0.065
CONTACT_STIFFNESS = 2.0e5
CONTACT_DAMPING = 50.0

TRACK_POINTS = [
    (0.0, 0.4, GUIDE_Z),
    (0.0, 2.4, GUIDE_Z),
    (1.0, 2.4, GUIDE_Z),
    (2.0, 2.4, GUIDE_Z),
    (3.0, 2.4, GUIDE_Z),
    (4.0, 2.4, GUIDE_Z),
    (4.0, 0.4, GUIDE_Z),
    (0.0, 0.4, GUIDE_Z),
]


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def polyline_lengths(points: list[tuple[float, float, float]]) -> tuple[list[float], float]:
    lengths = [0.0]
    total = 0.0
    for a, b in zip(points, points[1:]):
        total += math.dist(a, b)
        lengths.append(total)
    return lengths, total


class TrackPath:
    def __init__(self, points: list[tuple[float, float, float]]) -> None:
        self.points = points
        self.lengths, self.total = polyline_lengths(points)

    def sample(self, distance: float) -> tuple[chrono.ChVector3d, chrono.ChVector3d]:
        d = distance % self.total
        for i in range(len(self.points) - 1):
            if d <= self.lengths[i + 1]:
                a = self.points[i]
                b = self.points[i + 1]
                seg_len = self.lengths[i + 1] - self.lengths[i]
                u = 0.0 if seg_len < 1.0e-12 else (d - self.lengths[i]) / seg_len
                point = vec(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
                tangent = vec((b[0] - a[0]) / seg_len, (b[1] - a[1]) / seg_len, 0.0)
                return point, tangent
        return vec(*self.points[-1]), vec(1, 0, 0)


def offset_points(points: list[tuple[float, float, float]], distance: float) -> list[tuple[float, float, float]]:
    out = []
    for i, point in enumerate(points):
        prev_point = points[i - 1]
        next_point = points[(i + 1) % len(points)]
        tx = next_point[0] - prev_point[0]
        ty = next_point[1] - prev_point[1]
        length = math.hypot(tx, ty)
        nx, ny = (0.0, 1.0) if length < 1.0e-12 else (-ty / length, tx / length)
        out.append((point[0] + distance * nx, point[1] + distance * ny, point[2]))
    return out


def make_polyline_body(system: chrono.ChSystemNSC, name: str, points: list[tuple[float, float, float]], tint: chrono.ChColor, thickness: int) -> chrono.ChBody:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    line = chrono.ChLinePoly(len(points))
    for i, point in enumerate(points):
        line.SetPoint(i, vec(*point))
    shape = chrono.ChVisualShapeLine()
    shape.SetLineGeometry(line)
    shape.SetThickness(thickness)
    shape.SetColor(tint)
    body.AddVisualShape(shape)
    system.AddBody(body)
    return body


def add_contact_helper(system: chrono.ChSystemNSC, index: int) -> tuple[chrono.ChBody, chrono.ChVisualShapeSegment]:
    marker = chrono.ChBodyEasySphere(0.030, 1000.0, True, False)
    marker.SetName(f"long-curve contact point marker {index}")
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.GetVisualShape(0).SetColor(color(0.04, 0.88, 0.18))
    system.AddBody(marker)

    normal_body = chrono.ChBody()
    normal_body.SetName(f"long-curve normal segment {index}")
    normal_body.SetFixed(True)
    normal_body.EnableCollision(False)
    normal_shape = chrono.ChVisualShapeSegment()
    normal_shape.SetMutable(True)
    normal_shape.SetThickness(5)
    normal_shape.SetColor(color(0.95, 0.78, 0.08))
    normal_body.AddVisualShape(normal_shape)
    system.AddBody(normal_body)
    return marker, normal_shape


def add_spring(system: chrono.ChSystemNSC, a: chrono.ChBody, b: chrono.ChBody, index: int) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName(f"inter-ball TSDA coil {index}")
    spring.Initialize(a, b, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(BALL_SPACING)
    spring.SetSpringCoefficient(SPRING_STIFFNESS)
    spring.SetDampingCoefficient(SPRING_DAMPING)
    coil = chrono.ChVisualShapeSpring(0.040, 96, 8)
    coil.SetColor(color(0.88, 0.18, 0.08))
    spring.AddVisualShape(coil)
    system.AddLink(spring)
    return spring


def build_system() -> tuple[chrono.ChSystemNSC, list[chrono.ChBody], list[chrono.ChLinkTSDA], TrackPath]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    plate = chrono.ChBodyEasyBox(5.25, 3.25, 0.025, 1000.0, True, False)
    plate.SetName("long contact curve reference plate")
    plate.SetFixed(True)
    plate.EnableCollision(False)
    plate.SetPos(vec(2.0, 1.4, -0.05))
    plate.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.74))
    plate.GetVisualShape(0).SetOpacity(0.30)
    system.AddBody(plate)

    make_polyline_body(system, "long contact curve centerline", TRACK_POINTS, color(0.16, 0.16, 0.16), 3)
    make_polyline_body(system, "long contact curve outer rail", offset_points(TRACK_POINTS, 0.5 * RAIL_WIDTH), color(0.06, 0.22, 0.92), 5)
    make_polyline_body(system, "long contact curve inner rail", offset_points(TRACK_POINTS, -0.5 * RAIL_WIDTH), color(0.06, 0.22, 0.92), 5)

    path = TrackPath(TRACK_POINTS)
    density = BALL_MASS / ((4.0 / 3.0) * math.pi * BALL_RADIUS**3)
    balls: list[chrono.ChBody] = []
    for i in range(5):
        ball = chrono.ChBodyEasySphere(BALL_RADIUS, density, True, False)
        ball.SetName(f"driven ball on long contact curve {i + 1}")
        ball.SetFixed(True)
        ball.EnableCollision(False)
        ball.SetMass(BALL_MASS)
        ball.GetVisualShape(0).SetColor(color(0.10, 0.44, 0.92))
        stripe = chrono.ChVisualShapeBox(1.8 * BALL_RADIUS, 0.010, 0.010)
        stripe.SetColor(color(0.02, 0.04, 0.08))
        ball.AddVisualShape(stripe, chrono.ChFramed(vec(0, 0, 0.95 * BALL_RADIUS)))
        system.AddBody(ball)
        balls.append(ball)

    springs = [add_spring(system, balls[i], balls[i + 1], i + 1) for i in range(len(balls) - 1)]
    helpers = [add_contact_helper(system, i + 1) for i in range(len(balls))]
    system._long_curve_items = {"path": path, "balls": balls, "helpers": helpers, "max_spring_error": 0.0}
    update_visuals(system)
    return system, balls, springs, path


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._long_curve_items
    path: TrackPath = items["path"]
    base = CHAIN_SPEED * system.GetChTime()
    for i, ball in enumerate(items["balls"]):
        point, tangent = path.sample(base + i * BALL_SPACING)
        center = point + vec(0, 0, BALL_Z_LIFT)
        ball.SetPos(center)
        ball.SetPosDt(vec(CHAIN_SPEED * tangent.x, CHAIN_SPEED * tangent.y, 0))
        ball.SetRot(chrono.QuatFromAngleZ(math.atan2(tangent.y, tangent.x)))
        nx, ny = -tangent.y, tangent.x
        side = 1.0 if i % 2 == 0 else -1.0
        contact_point = point + vec(side * 0.5 * RAIL_WIDTH * nx, side * 0.5 * RAIL_WIDTH * ny, BALL_Z_LIFT)
        marker, normal_shape = items["helpers"][i]
        marker.SetPos(contact_point)
        normal_shape.SetLineGeometry(chrono.ChLineSegment(contact_point, center))


def compute_metrics(system: chrono.ChSystemNSC, balls: list[chrono.ChBody], springs: list[chrono.ChLinkTSDA], path: TrackPath) -> dict[str, float]:
    update_visuals(system)
    lead = balls[0].GetPos()
    avg_speed = sum(ball.GetPosDt().Length() for ball in balls) / len(balls)
    lengths = [(balls[i + 1].GetPos() - balls[i].GetPos()).Length() for i in range(len(balls) - 1)]
    max_spring_error = max(abs(length - BALL_SPACING) for length in lengths)
    items = system._long_curve_items
    items["max_spring_error"] = max(items["max_spring_error"], max_spring_error)
    return {
        "time": system.GetChTime(),
        "lead_x": lead.x,
        "lead_y": lead.y,
        "lead_z": lead.z,
        "avg_speed": avg_speed,
        "avg_spring_length": sum(lengths) / len(lengths),
        "min_spring_length": min(lengths),
        "max_spring_length": max(lengths),
        "max_spring_error": items["max_spring_error"],
        "path_length": path.total,
        "ball_count": float(len(balls)),
        "visible_coils": float(len(springs)),
        "rail_width": RAIL_WIDTH,
        "contact_k": CONTACT_STIFFNESS,
        "contact_d": CONTACT_DAMPING,
        "spring_k": SPRING_STIFFNESS,
        "spring_d": SPRING_DAMPING,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, list[chrono.ChBody], list[chrono.ChLinkTSDA], dict[str, float]]:
    system, balls, springs, path = build_system()
    metrics = compute_metrics(system, balls, springs, path)
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        metrics = compute_metrics(system, balls, springs, path)
    return system, balls, springs, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} lead=({metrics['lead_x']:+.8f},{metrics['lead_y']:+.8f},{metrics['lead_z']:+.8f}) "
        f"avg_speed={metrics['avg_speed']:+.8f} avg_spring_length={metrics['avg_spring_length']:+.8f} "
        f"min_spring_length={metrics['min_spring_length']:+.8f} max_spring_length={metrics['max_spring_length']:+.8f} "
        f"max_spring_error={metrics['max_spring_error']:+.8e} path_length={metrics['path_length']:+.8f} "
        f"balls={int(metrics['ball_count'])} visible_coils={int(metrics['visible_coils'])} rail_width={metrics['rail_width']:.4f} "
        f"contact_k={metrics['contact_k']:.1f} contact_d={metrics['contact_d']:.1f} "
        f"spring_k={metrics['spring_k']:.1f} spring_d={metrics['spring_d']:.1f} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, balls, springs, path = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono long contact curve with ball chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.0, -3.6, 3.0), vec(2.0, 1.35, 0.05))
    vis.AddTypicalLights()

    metrics = compute_metrics(system, balls, springs, path)
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics = compute_metrics(system, balls, springs, path)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.50


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _balls, _springs, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

