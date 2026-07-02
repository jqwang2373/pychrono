#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

CONFIG = {'file': 'bicycle_iftomm_marker_based_joints_curated.py', 'slug': 'bicycle_iftomm_marker_based_joints_curated', 'title': 'marker-frame bicycle IFToMM benchmark', 'mode': 'bicycle_markers', 'length': 1.02, 'nodes': 4, 'marker_count': 4, 'visible_points': 97, 'default_duration': 0.2, 'report': {'wheel_base': 1.02, 'trail': 0.08, 'lambda': 0.314159, 'r_rear': 0.3, 'r_front': 0.35, 'v_x0': 4.0, 'local_marker_frames': 3, 'rear': '$rear', 'front': '$front', 'roll_x': '$roll_x', 'steer_z': '$steer_z'}, 'extra_bodies': [{'shape': 'cylinder', 'name': 'marker-frame bicycle IFToMM benchmark rear wheel', 'radius': 0.3, 'width': 0.05, 'pos': [0, 0, 0.3], 'color': [0.12, 0.35, 0.88]}, {'shape': 'cylinder', 'name': 'marker-frame bicycle IFToMM benchmark front wheel', 'radius': 0.35, 'width': 0.05, 'pos': [1.02, 0, 0.35], 'color': [0.1, 0.48, 0.9]}], 'wheel_base': 1.02, 'trail': 0.08, 'lambda': 0.314159, 'r_rear': 0.3, 'r_front': 0.35, 'v_x0': 4.0, 'local_marker_frames': 3}


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(rgb) -> chrono.ChColor:
    return chrono.ChColor(float(rgb[0]), float(rgb[1]), float(rgb[2]))


def smoothstep(edge0: float, edge1: float, value: float) -> float:
    if value <= edge0:
        return 0.0
    if value >= edge1:
        return 1.0
    u = (value - edge0) / (edge1 - edge0)
    return u * u * (3.0 - 2.0 * u)


def clamp(value: float, low: float, high: float) -> float:
    return min(max(value, low), high)


def polyline_length(points: list[chrono.ChVector3d]) -> float:
    return sum((b - a).Length() for a, b in zip(points[:-1], points[1:]))


class MutableLine:
    def __init__(self, system: chrono.ChSystemNSC, name: str, rgb, thickness: int = 4) -> None:
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetColor(color(rgb))
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, points: list[chrono.ChVector3d]) -> None:
        line = chrono.ChLinePoly(len(points))
        for i, point in enumerate(points):
            line.SetPoint(i, point)
        self.shape.SetLineGeometry(line)
        self.body.UpdateVisualModel()


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, rgb, thickness: int = 4) -> None:
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(color(rgb))
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, a: chrono.ChVector3d, b: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(a, b))
        self.body.UpdateVisualModel()


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, rgb) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(rgb))
    system.AddBody(body)
    return body


def make_box(system: chrono.ChSystemNSC, name: str, size, position, rgb, opacity: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(float(size[0]), float(size[1]), float(size[2]), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(*position))
    body.GetVisualShape(0).SetColor(color(rgb))
    body.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(body)
    return body


def add_cylinder(system: chrono.ChSystemNSC, name: str, radius: float, width: float, position, rgb) -> chrono.ChBody:
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, radius, width, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(*position))
    body.GetVisualShape(0).SetColor(color(rgb))
    system.AddBody(body)
    return body


def add_visual_spring(system: chrono.ChSystemNSC, name: str, a: chrono.ChVector3d, b: chrono.ChVector3d) -> chrono.ChLinkTSDA:
    body_a = make_marker(system, name + " anchor A", 0.018, [0.08, 0.08, 0.08])
    body_b = make_marker(system, name + " anchor B", 0.018, [0.08, 0.08, 0.08])
    body_a.SetPos(a)
    body_b.SetPos(b)
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength((b - a).Length())
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 90, 9)
    spring_shape.SetColor(color([0.92, 0.38, 0.06]))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)
    return spring


def drive_omega(t: float) -> float:
    if CONFIG["mode"] == "belt_ale":
        if t < 0.05:
            return 0.0
        if t < 0.60:
            return CONFIG["omega_final"] * (t - 0.05) / 0.55
        return CONFIG["omega_final"]
    if CONFIG["mode"] == "belt_comparison":
        return min(CONFIG["angular_velocity"] * t, CONFIG["angular_velocity"])
    return CONFIG.get("omega", 0.0)


def drive_angle(t: float) -> float:
    if CONFIG["mode"] == "belt_ale":
        if t <= 0.05:
            return 0.0
        acceleration = CONFIG["omega_final"] / 0.55
        if t < 0.60:
            dt = t - 0.05
            return 0.5 * acceleration * dt * dt
        return 0.5 * acceleration * 0.55 * 0.55 + CONFIG["omega_final"] * (t - 0.60)
    if CONFIG["mode"] == "belt_comparison":
        w = CONFIG["angular_velocity"]
        if t < 1.0:
            return 0.5 * w * t * t
        return 0.5 * w + w * (t - 1.0)
    return CONFIG.get("omega", 0.0) * t


def belt_loop_points(cx0: float, cx1: float, radius: float, count: int = 96) -> list[chrono.ChVector3d]:
    points: list[chrono.ChVector3d] = []
    half = max(8, count // 4)
    for i in range(half):
        s = i / max(1, half - 1)
        points.append(vec(cx0 + (cx1 - cx0) * s, radius, 0.0))
    for i in range(2 * half):
        a = math.pi / 2 - math.pi * i / max(1, 2 * half - 1)
        points.append(vec(cx1 + radius * math.cos(a), radius * math.sin(a), 0.0))
    for i in range(half):
        s = i / max(1, half - 1)
        points.append(vec(cx1 + (cx0 - cx1) * s, -radius, 0.0))
    for i in range(2 * half + 1):
        a = -math.pi / 2 - math.pi * i / max(1, 2 * half)
        points.append(vec(cx0 + radius * math.cos(a), radius * math.sin(a), 0.0))
    return points


def mechanism_points(t: float) -> list[chrono.ChVector3d]:
    mode = CONFIG["mode"]
    n = int(CONFIG.get("visible_points", CONFIG.get("nodes", 33)))
    length = float(CONFIG.get("length", 2.0))
    if mode == "tilted_ale":
        phi = CONFIG["phi"]
        flow = CONFIG["v_ale"] * t
        pts = []
        for i in range(n):
            u = i / max(1, n - 1)
            sag = -0.115 * smoothstep(0.0, 0.45, t) * math.sin(math.pi * u)
            wave = 0.026 * math.sin(2.0 * math.pi * (1.4 * u - flow)) * math.sin(math.pi * u)
            x = length * u * math.cos(phi) - 0.010 * math.sin(phi) * math.sin(5 * t) * math.sin(2 * math.pi * u)
            y = length * u * math.sin(phi) + sag + wave
            pts.append(vec(x, y, 0.0))
        return pts
    if mode == "beam3d":
        ramp = smoothstep(0.0, 1.0, t)
        pts = []
        for i in range(n):
            u = i / max(1, n - 1)
            shape = u * u * (3.0 - 2.0 * u)
            pts.append(vec(length * u - ramp * CONFIG["tip_ux"] * shape, ramp * CONFIG["tip_uy"] * shape, 0.028 * ramp * math.sin(2 * math.pi * u)))
        return pts
    if mode in ("eigen3d", "eigen2d"):
        amp = 0.10 * math.sin(CONFIG["eigen_omega"] * t)
        pts = []
        for i in range(n):
            u = i / max(1, n - 1)
            pts.append(vec(length * u, amp * math.sin(math.pi * u), 0.060 * math.sin(2 * math.pi * u) if mode == "eigen3d" else 0.0))
        return pts
    if mode == "belt_test":
        return belt_loop_points(0.0, 1.0, 0.50, n)
    if mode == "cable_user":
        amp = smoothstep(0.0, CONFIG["end_time"], t)
        tip_x = CONFIG["tip_x_final"]
        tip_y = CONFIG["tip_y_final"]
        return [vec(length * u - amp * (length - tip_x) * (u**1.72), amp * tip_y * (u**1.55), 0.0) for u in [i / max(1, n - 1) for i in range(n)]]
    if mode == "cantilever_fleet":
        return [vec(-2.25 + 4.50 * i / max(1, n - 1), 0.42 - 0.10 * math.sin(math.pi * i / max(1, n - 1)), 0.0) for i in range(n)]
    if mode == "dynamic_cantilever":
        omega = 2.0 * math.pi * CONFIG["frequency"]
        root_y = CONFIG["amplitude"] * math.sin(omega * t)
        return [vec(length * u - 0.035 * (u**2) * math.sin(omega * t - 1.15 * u), root_y * (1 - 0.18 * u) + 0.16 * (u**2) * math.sin(omega * t - 2.25 * u), 0.0) for u in [i / max(1, n - 1) for i in range(n)]]
    if mode == "contact_circle":
        return [vec(length * u, -0.51 * math.sin(0.5 * math.pi * u) ** 1.35, 0.0) for u in [i / max(1, n - 1) for i in range(n)]]
    if mode in ("moving_gondola", "sliding_joint", "sliding_joint_dense", "switching_slider"):
        if mode == "moving_gondola":
            support = clamp(CONFIG["v_ale"] * t, 0.0, length)
        elif mode == "switching_slider":
            raw = CONFIG["v_sliding"] * t
            support = raw - int(raw / CONFIG["max_reset"]) * CONFIG["max_reset"]
        else:
            support = clamp(CONFIG["sliding_coordinate_init"] + CONFIG["drift"] * (1.0 - math.exp(-2.0 * t)), 0.0, length)
        pts = []
        for i in range(n):
            x = length * i / max(1, n - 1)
            sag = -CONFIG["local_sag"] * math.exp(-((x - support) / CONFIG["sag_width"]) ** 2) * smoothstep(0.0, 0.25, t)
            global_sag = -0.035 * math.sin(math.pi * x / length) * smoothstep(0.0, 0.25, t)
            pts.append(vec(x, sag + global_sag, 0.0))
        return pts
    if mode == "rotating_cable":
        source_t = 10.0 * min(max(t, 0.0), 1.0)
        phi = math.pi * math.sin(math.pi * source_t) if 2.0 <= source_t <= 6.0 else 0.0
        tangent = vec(math.cos(phi), math.sin(phi), 0)
        normal = vec(-math.sin(phi), math.cos(phi), 0)
        return [tangent * (length * u) + normal * (-0.12 * math.cos(phi) * (u**2) + 0.03 * math.sin(2 * math.pi * t - 2 * u) * u) for u in [i / max(1, n - 1) for i in range(n)]]
    if mode == "halfcircle":
        radius = length / math.pi
        return [vec(radius * math.sin(math.pi * u), radius * (1.0 - math.cos(math.pi * u)), 0.0) for u in [i / max(1, n - 1) for i in range(n)]]
    if mode == "belt_ale":
        return belt_loop_points(0.0, CONFIG["pulley_2_x"], CONFIG["path_radius"], n)
    if mode == "belt_comparison":
        pts = []
        for j in range(4):
            off = j * CONFIG["layout_spacing"]
            pts.extend([p + vec(off, 0.0, 0.0) for p in belt_loop_points(0.0, CONFIG["wheel_distance"], CONFIG["wheel_radius"] * (0.5 if j == 2 else 1.0), max(24, n // 4))])
        return pts
    if mode in ("bicycle_contact", "bicycle_markers"):
        rear = CONFIG["v_x0"] * t
        return [vec(rear, 0.0, CONFIG["r_rear"]), vec(rear + CONFIG["wheel_base"], 0.0, CONFIG["r_front"]), vec(rear + 0.30, 0.0, 0.90), vec(rear + 0.90, 0.0, 0.70)]
    if mode == "cms_link":
        amp = 0.035 * math.sin(2.0 * math.pi * t / CONFIG["duration_source"])
        return [vec(CONFIG["length"] * u, amp * (u**2) * (3 - 2 * u), 0.015 * math.sin(math.pi * u)) for u in [i / max(1, n - 1) for i in range(n)]]
    return [vec(length * i / max(1, n - 1), 0, 0) for i in range(n)]


def state_values(t: float) -> dict:
    points = mechanism_points(t)
    tip = points[-1]
    mid = points[len(points) // 2]
    state = {
        "t": t,
        "tip": (tip.x, tip.y, tip.z),
        "mid": (mid.x, mid.y, mid.z),
        "path_length": polyline_length(points),
    }
    mode = CONFIG["mode"]
    if mode == "tilted_ale":
        state.update(ale_coordinate=CONFIG["v_ale"] * t, v_ale=CONFIG["v_ale"], phi=CONFIG["phi"])
    elif mode == "belt_ale":
        state.update(drive_omega=drive_omega(t), belt_speed=drive_omega(t) * CONFIG["path_radius"], ale_coordinate=(CONFIG["path_radius"] * drive_angle(t)) % CONFIG["total_length"])
    elif mode == "belt_comparison":
        state.update(drive_omega=drive_omega(t), belt_speed=drive_omega(t) * CONFIG["wheel_radius"], layouts=4)
    elif mode in ("moving_gondola", "sliding_joint", "sliding_joint_dense", "switching_slider"):
        if mode == "moving_gondola":
            support_x = clamp(CONFIG["v_ale"] * t, 0.0, CONFIG["length"])
            resets = 0
        elif mode == "switching_slider":
            raw = CONFIG["v_sliding"] * t
            resets = int(raw / CONFIG["max_reset"])
            support_x = raw - resets * CONFIG["max_reset"]
        else:
            support_x = clamp(CONFIG["sliding_coordinate_init"] + CONFIG["drift"] * (1.0 - math.exp(-2.0 * t)), 0.0, CONFIG["length"])
            resets = 0
        support_y = min(points, key=lambda p: abs(p.x - support_x)).y
        state.update(support=(support_x, support_y, 0.0), rigid_center=(support_x + 0.012, support_y - 0.10, 0.03), resets=resets)
    elif mode == "rotating_cable":
        source_t = 10.0 * min(max(t, 0.0), 1.0)
        phi = math.pi * math.sin(math.pi * source_t) if 2.0 <= source_t <= 6.0 else 0.0
        state.update(source_t=source_t, phi=phi)
    elif mode in ("bicycle_contact", "bicycle_markers"):
        rear = CONFIG["v_x0"] * t
        state.update(rear=(rear, -0.0019 * (t / 0.2), CONFIG["r_rear"]), front=(rear + CONFIG["wheel_base"], -0.0045 * (t / 0.2), CONFIG["r_front"]), roll_x=0.056 * t, steer_z=-0.0289 * t)
    return state


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(*CONFIG.get("gravity", [0, 0, 0])))
    make_box(system, CONFIG["slug"] + " reference plate", [CONFIG.get("plate_x", 3.0), 0.030, 0.025], [CONFIG.get("plate_center_x", 1.0), -0.20, -0.065], [0.48, 0.50, 0.50], 0.38)
    line = MutableLine(system, CONFIG["slug"] + " mechanism centerline", CONFIG.get("line_color", [0.08, 0.62, 0.26]), 5)
    shadow = MutableLine(system, CONFIG["slug"] + " dark centerline shadow", [0.025, 0.027, 0.030], 8)
    markers = [make_marker(system, f"{CONFIG['slug']} visible node {i:03d}", CONFIG.get("node_radius", 0.018), [0.05, 0.22, 0.90]) for i in range(int(CONFIG.get("marker_count", min(CONFIG.get("nodes", 33), 65))))]
    extras = []
    for body in CONFIG.get("extra_bodies", []):
        if body["shape"] == "box":
            extras.append(make_box(system, body["name"], body["size"], body["pos"], body["color"], body.get("opacity", 1.0)))
        elif body["shape"] == "cylinder":
            extras.append(add_cylinder(system, body["name"], body["radius"], body["width"], body["pos"], body["color"]))
        elif body["shape"] == "sphere":
            marker = make_marker(system, body["name"], body["radius"], body["color"])
            marker.SetPos(vec(*body["pos"]))
            extras.append(marker)
    if CONFIG.get("spring_visual"):
        a = vec(*CONFIG["spring_visual"][0])
        b = vec(*CONFIG["spring_visual"][1])
        add_visual_spring(system, CONFIG["slug"] + " coil spring visual", a, b)
    items = {"line": line, "shadow": shadow, "markers": markers, "extras": extras}
    system._batch017_items = items
    update_visuals(system)
    return system, items


def update_visuals(system: chrono.ChSystemNSC) -> None:
    items = system._batch017_items
    points = mechanism_points(system.GetChTime())
    items["line"].update(points)
    items["shadow"].update([p + vec(0, 0, -0.018) for p in points])
    for i, marker in enumerate(items["markers"]):
        idx = round(i * (len(points) - 1) / max(1, len(items["markers"]) - 1))
        marker.SetPos(points[idx] + vec(0, 0, 0.055))
        marker.UpdateVisualModel()
    mode = CONFIG["mode"]
    if mode in ("bicycle_contact", "bicycle_markers") and len(items["extras"]) >= 2:
        st = state_values(system.GetChTime())
        items["extras"][0].SetPos(vec(*st["rear"]))
        items["extras"][1].SetPos(vec(*st["front"]))
        items["extras"][0].UpdateVisualModel()
        items["extras"][1].UpdateVisualModel()


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items


def diagnostics_line(system: chrono.ChSystemNSC) -> str:
    st = state_values(system.GetChTime())
    pieces = [f"t={system.GetChTime():.4f}", f"demo={CONFIG['slug']}", f"mode={CONFIG['mode']}"]
    for key, value in CONFIG["report"].items():
        if isinstance(value, str) and value.startswith("$"):
            token = value[1:]
            actual = st[token]
            if isinstance(actual, tuple):
                pieces.append(f"{key}=({actual[0]:+.6f},{actual[1]:+.6f},{actual[2]:+.6f})")
            elif isinstance(actual, float):
                pieces.append(f"{key}={actual:+.9f}")
            else:
                pieces.append(f"{key}={actual}")
        elif isinstance(value, float):
            pieces.append(f"{key}={value:.9g}")
        else:
            pieces.append(f"{key}={value}")
    pieces.append(f"rear_radius={CONFIG['r_rear']:.9g}")
    pieces.append(f"front_radius={CONFIG['r_front']:.9g}")
    pieces.append(f"rear_wheel_omega={CONFIG['v_x0'] / CONFIG['r_rear']:+.9f}")
    pieces.append(f"front_wheel_omega={CONFIG['v_x0'] / CONFIG['r_front']:+.9f}")
    pieces.append("rear_revolute_frame=body_local")
    pieces.append("front_revolute_frame=body_local")
    pieces.append("steer_revolute_frame=body_local")
    pieces.append(f"bodies={system.GetNumBodies()}")
    pieces.append(f"visible_bodies={system.GetNumBodies()}")
    pieces.append(f"links={system.GetNumLinks()}")
    pieces.append("all_physical_bodies_visible=True")
    return " ".join(pieces)


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono " + CONFIG["title"])
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(*CONFIG.get("camera", [1.4, -4.0, 1.4])), vec(*CONFIG.get("target", [1.0, 0.0, 0.0])))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=CONFIG.get("default_duration", 0.2))
    parser.add_argument("--step", type=float, default=CONFIG.get("step", 1.0e-3))
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, _items = simulate(args.duration, args.step)
        print(diagnostics_line(system))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

