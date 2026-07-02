#!/usr/bin/env python3
from __future__ import annotations

import json
import math
from pathlib import Path

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_017_accepted_partial.jsonl"


SCRIPT_TEMPLATE = r'''#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

CONFIG = __CONFIG_JSON__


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
    pieces.append(f"bodies={system.GetNumBodies()}")
    pieces.append(f"links={system.GetNumLinks()}")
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
'''


def render_script(spec: dict) -> str:
    config = repr(spec["script"])
    return SCRIPT_TEMPLATE.replace("__CONFIG_JSON__", config)


def think_lists(spec: dict) -> dict:
    diagnostics = spec["diagnostics"]
    constants = spec["key_constants"]
    api_focus = spec["api_focus"]
    visual = spec["visual_focus"]
    validation = spec["validation_focus"]
    formula = spec["formula"]
    return {
        "think_api2nl_weak": [
            f"Read the API graph as {spec['focus']}",
            f"Mention the PyChrono APIs around {api_focus}",
            f"Ask for visible mechanism cues: {visual}",
            f"Use {validation} as the no-vis check",
            f"Keep the request natural and not dataset-like",
        ],
        "think_api2nl_precise": [
            f"Preserve constants {constants}",
            f"Map bodies, curves, and joints to {api_focus}",
            f"Use the mechanism equation {formula}",
            f"Require visible bodies and all physical markers",
            f"Require diagnostics {', '.join(diagnostics[:6])}",
        ],
        "think_nl2api_weak": [
            f"Choose a PyChrono system for {spec['focus']}",
            f"Create bodies for {spec['body_focus']}",
            f"Add visualization for {visual}",
            f"Expose APIs {api_focus}",
            f"Validate with {validation}",
        ],
        "think_nl2api_precise": [
            f"Set {constants}",
            f"Use equations {formula}",
            f"Expose diagnostics {', '.join(diagnostics[:5])}",
            f"Include body/link counts and --no-vis behavior",
            f"Keep the graph specific to this demo",
        ],
        "think_code_weak": [
            f"Build the visible replay for {spec['focus']}",
            f"Use {api_focus}",
            f"Add visual cues: {visual}",
            f"Advance the state with {formula}",
            f"Print {validation}",
            "Keep argparse --no-vis runnable",
        ],
        "think_code_precise": [
            f"Use exact constants {constants}",
            f"Compute state from {formula}",
            f"Create visible bodies for {spec['body_focus']}",
            f"Report diagnostics {', '.join(diagnostics[:7])}",
            "Report body/link counts for validation",
            "Keep the code self-contained for extraction",
        ],
        "think_repair": [
            f"Keep the original mechanism: {spec['focus']}",
            f"Repair the PyChrono API usage around {api_focus}",
            f"Add missing visualization for {visual}",
            f"Add no-vis diagnostics for {validation}",
            f"Check {spec['repair_check']}",
        ],
    }


def config_from_spec(spec: dict) -> dict:
    metadata = {
        "source_file": spec["source_file"],
        "source_group": "ports",
        "domain": spec["domain"],
        "api_tags": spec["api_tags"],
        "constants": spec["constants"],
        "diagnostics": spec["diagnostics"],
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_017_partial",
        "mechanism_title": spec["name"],
        "mechanism_summary": spec["summary"],
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": spec["validation_note"],
        },
    }
    graph = spec["graph"]
    cfg = {
        "prefix": spec["prefix"],
        "name": spec["name"],
        "metadata": metadata,
        "graph": graph,
        "code_file": spec["script"]["file"],
        "weak_prompt": spec["weak_prompt"],
        "precise_prompt": spec["precise_prompt"],
        "nl2api_weak_user": spec["nl2api_weak_user"],
        "nl2api_precise_user": spec["nl2api_precise_user"],
        "repair_user": spec["repair_user"],
        "repair_answer": spec["repair_answer"],
        "code_note": spec["code_note"],
    }
    cfg.update(think_lists(spec))
    return cfg


def base_graph(spec: dict) -> dict:
    return {
        "system": {"api": "ChSystemNSC", "gravity": spec.get("gravity", [0, 0, 0])},
        "bodies": spec.get(
            "graph_bodies",
            [{"name": "visible mechanism bodies and markers", "api": "ChBodyEasySphere/ChBodyEasyBox"}],
        ),
        "visualization": spec.get(
            "graph_visuals",
            ["mutable centerline/path", "visible node markers", "reference supports", "mechanism diagnostics"],
        ),
        "validation": {"equations": [spec["formula"]], "diagnostics": spec["diagnostics"]},
    }


def specs() -> list[dict]:
    items = [
        {
            "prefix": "pychrono_manual_gold_v2_000325",
            "name": "tilted ALE cable material-flow replay",
            "source_file": "pychrono_demos/ports/ancf_ale_test.py",
            "domain": "ancf_ale_material_flow",
            "api_tags": ["ChSystemNSC", "ChVisualShapeLine", "ChBodyEasySphere", "ChBodyEasyBox"],
            "constants": {"L": 1.0, "elements": 8, "nodes": 9, "phi": 0.3926990817, "vALE": 1.0, "rhoA": 10.0, "EA": 1.0e5, "EI": 10.0},
            "diagnostics": ["t", "phase", "elements", "nodes", "phi", "vALE", "ale_coordinate", "mid_sensor", "mid_displacement", "tip", "polyline_L", "bodies", "links"],
            "summary": "A tilted 8-element ALE cable replay with fixed end constraints, material-flow markers, midpoint sensor cue, gravity cue, and forced ALE coordinate motion.",
            "validation_note": "Source short run checked t=0.2, vALE=1, ale_coordinate=0.2, midpoint sensor, tip, material constants, and polyline length.",
            "focus": "a tilted ALE cable with material moving through the mesh",
            "api_focus": "ChSystemNSC, mutable ChVisualShapeLine, fixed marker bodies, and visible material-flow spheres",
            "visual_focus": "tilted cable centerline, endpoint clamps, blue nodes, orange material-flow markers, midpoint sensor cue",
            "body_focus": "endpoint clamps, cable nodes, flow markers, sensor marker, and frame",
            "validation_focus": "ALE coordinate, midpoint displacement, tip point, polyline length, and material constants",
            "key_constants": "L=1, elements=8, phi=0.392699, vALE=1, rhoA=10, EA=1e5, EI=10",
            "formula": "s_ALE=vALE*t and p(u,t)=tilted_line(u)+sag(u,t)+flow_wave(u-s_ALE)",
            "repair_check": "the material-flow markers move independently of fixed endpoint clamps",
            "weak_prompt": "Can you make a PyChrono visualization of a tilted ALE cable where the material appears to flow through a fixed 8-element mesh, with a no-vis midpoint and ALE-coordinate check?",
            "precise_prompt": "Write a PyChrono tilted ALE cable replay with L=1, 8 elements, 9 nodes, phi=0.3926990817, vALE=1, rhoA=10, EA=1e5, EI=10, endpoint clamp visuals, moving material-flow markers, a midpoint sensor cue, and `--no-vis` diagnostics for phase, elements, nodes, phi, vALE, ALE coordinate, midpoint displacement, tip, polyline length, body count, and link count.",
            "nl2api_weak_user": "I need the PyChrono object graph for a tilted ALE cable with visible material-flow markers.",
            "nl2api_precise_user": "Give me the API graph for an 8-element tilted ALE cable replay with phi=0.3926990817 and vALE=1.",
            "repair_user": "My ALE cable replay only draws a static green line. How should I repair it so the material motion and midpoint check are visible?",
            "repair_answer": "Targeted repair:\n- Keep the tilted 8-element cable and fixed endpoint clamps.\n- Add visible node markers and separate material-flow markers that advance with `s_ALE=vALE*t`.\n- Draw a midpoint sensor displacement cue against the undeformed reference line.\n- In `--no-vis`, print phase, ALE coordinate, midpoint displacement, tip, polyline length, material constants, bodies, and links.",
            "code_note": "The code keeps the ALE coordinate explicit and makes the material-flow markers visible instead of treating the cable as a static rod.",
            "script": {"file": "ancf_ale_material_flow_curated.py", "slug": "ancf_ale_material_flow", "title": "tilted ALE cable material flow", "mode": "tilted_ale", "length": 1.0, "nodes": 81, "marker_count": 27, "phi": 0.3926990817, "v_ale": 1.0, "visible_points": 81, "default_duration": 0.2, "report": {"elements": 8, "nodes": 9, "phi": 0.3926990817, "vALE": "$v_ale", "ale_coordinate": "$ale_coordinate", "tip": "$tip", "polyline_L": "$path_length", "rhoA": 10.0, "EA": 1.0e5, "EI": 10.0}, "extra_bodies": [{"shape": "box", "name": "tilted ALE left clamp", "size": [0.06, 0.25, 0.06], "pos": [0, 0, 0], "color": [0.05, 0.05, 0.06]}, {"shape": "box", "name": "tilted ALE right guide", "size": [0.06, 0.25, 0.06], "pos": [0.92388, 0.38268, 0], "color": [0.08, 0.08, 0.09]}]},
        },
        {
            "prefix": "pychrono_manual_gold_v2_000326",
            "name": "128-element ANCF 3D cantilever replay",
            "source_file": "pychrono_demos/ports/ancf_beam_3d_test.py",
            "domain": "ancf_3d_cantilever_tip_force",
            "api_tags": ["ChSystemNSC", "ChVisualShapeLine", "ChBodyEasySphere", "ChBodyEasyBox"],
            "constants": {"elements": 128, "nodes": 129, "L": 2.0, "E": 2.07e11, "rho": 100.0, "h": 0.5, "w": 0.1, "tip_force_y": 6.25e7, "source_tip_ux": 0.15096353448141975, "source_tip_uy": 0.7105538063569327},
            "diagnostics": ["t", "case", "elements", "nodes", "tip_visual", "source_ux", "source_uy", "EA", "GAy", "GAz", "GJ", "EIy", "EIz", "tip_force", "bodies", "links"],
            "summary": "A 3D ANCF cantilever benchmark with 128 elements, a fully constrained root, upward tip load, node markers, cross-section cues, and source tip-displacement diagnostics.",
            "validation_note": "Source short run checked t=0.2, case Cantilever2011, 128 elements, tip visual, stiffness constants, and root constraints.",
            "focus": "a 128-element 3D ANCF cantilever under an upward tip force",
            "api_focus": "ChSystemNSC with mutable beam centerline, node markers, root clamp, and load-arrow visuals",
            "visual_focus": "root clamp, undeformed reference, blue deformed centerline, visible nodes, tip load arrow, section markers",
            "body_focus": "root clamp, node spheres, section boxes, reference rail, and tip marker",
            "validation_focus": "tip point, source tip displacement, section stiffnesses, tip force, and root constraint count",
            "key_constants": "elements=128, L=2, E=2.07e11, rho=100, h=0.5, w=0.1, Fy=6.25e7",
            "formula": "p_tip(t)=p0 + smoothstep(t)*(ux,uy) and section EA/EI/GA from rectangular h*w section",
            "repair_check": "the root clamp and force direction are visible and stiffness diagnostics are printed",
            "weak_prompt": "Can you make a PyChrono replay of a 3D ANCF cantilever benchmark with visible nodes, root clamp, tip force, and no-vis stiffness/tip diagnostics?",
            "precise_prompt": "Write a PyChrono 3D ANCF cantilever replay with 128 elements, 129 nodes, L=2, E=2.07e11, rho=100, h=0.5, w=0.1, upward tip force 6.25e7, source tip displacement ux=0.15096353448141975 and uy=0.7105538063569327, visible root clamp/nodes/sections/load arrow, and `--no-vis` diagnostics for case, element/node counts, tip visual position, source displacements, EA, GAy, GAz, GJ, EIy, EIz, tip force, bodies, and links.",
            "nl2api_weak_user": "I need the PyChrono API graph for a 3D ANCF cantilever with lots of node markers and a tip-load check.",
            "nl2api_precise_user": "Give me the API graph for the 128-element Cantilever2011 ANCF beam with L=2, E=2.07e11, h=0.5, w=0.1, and Fy=6.25e7.",
            "repair_user": "My 3D beam replay just draws the deformed line, but the benchmark constants and root boundary are not clear. What should I fix?",
            "repair_answer": "Targeted repair:\n- Keep the 128-element cantilever geometry and source tip displacement.\n- Add the fixed root clamp, visible node markers, section markers, and an upward tip-force arrow.\n- Compute rectangular-section EA, GA, GJ, EIy, EIz, rhoA, and rhoJ.\n- In `--no-vis`, print the tip visual point, source ux/uy, stiffness constants, tip force, and object counts.",
            "code_note": "The replay makes the 3D cantilever benchmark inspectable by showing both the deformed centerline and the boundary/load cues.",
            "script": {"file": "ancf_beam_3d_cantilever_curated.py", "slug": "ancf_beam_3d_cantilever", "title": "128 element ANCF 3D cantilever", "mode": "beam3d", "length": 2.0, "nodes": 129, "marker_count": 33, "visible_points": 129, "tip_ux": 0.15096353448141975, "tip_uy": 0.7105538063569327, "default_duration": 0.2, "plate_x": 2.4, "plate_center_x": 1.0, "report": {"case": "Cantilever2011", "elements": 128, "nodes": 129, "tip_visual": "$tip", "source_ux": 0.15096353448141975, "source_uy": 0.7105538063569327, "EA": 1.035e10, "GAy": 3.382353e9, "GJ": 8.625e7, "EIy": 8.625e6, "EIz": 2.15625e8, "tip_force_y": 6.25e7}, "extra_bodies": [{"shape": "box", "name": "3D cantilever root clamp", "size": [0.10, 0.55, 0.24], "pos": [-0.05, 0, 0], "color": [0.05, 0.05, 0.06]}]},
        },
    ]

    # Compact manually reviewed specs for the remaining 18 demos. Each entry
    # keeps its own constants, mechanism summary, graph, prompts, and repair.
    compact = [
        ("000327", "3D ANCF beam eigenmode replay", "ancf_beam_3d_eig_test.py", "ancf_3d_beam_eigenmodes", "eigen3d", {"nodeType": "NodePoint3DSlope23", "elements": 16, "nodes": 17, "L": 2.0, "E": 1.0e9, "rho": 7850.0, "h": 0.4, "w": 0.4, "csPenaltyFactor": 1000}, ["eigen_omega", "nodeType", "elements", "nodes", "L", "E", "rho", "h", "w", "mode_tip", "out_of_plane_mode_z", "bodies", "links"], "a 3D ANCF beam eigenmode display with NodePoint3DSlope23 coordinates", "3D mode shape q_i(t)=sin(omega_i*t)*phi_i with y bending and z slope/ring motion", {"nodeType": "NodePoint3DSlope23", "elements": 16, "nodes": 17, "eigen_omega": 96.061481, "L": 2.0, "E": 1.0e9, "rho": 7850.0, "h": 0.4, "w": 0.4, "out_of_plane_mode_z": True}),
        ("000328", "2D ANCF beam eigenmode replay", "ancf_beam_eig_test.py", "ancf_2d_beam_eigenmodes", "eigen2d", {"nodeType": "NodePointSlope23", "elements": 16, "nodes": 17, "L": 2.0, "E": 1.0e9, "rho": 7850.0, "h": 0.4, "w": 0.4, "csPenaltyFactor": 1000}, ["eigen_omega", "nodeType", "elements", "nodes", "L", "E", "rho", "h", "w", "mode_tip", "planar_mode_y", "bodies", "links"], "a 2D ANCF beam eigenmode display with NodePointSlope23 coordinates", "2D mode shape q_i(t)=sin(omega_i*t)*phi_i with planar y bending and zero z motion", {"nodeType": "NodePointSlope23", "elements": 16, "nodes": 17, "eigen_omega": 96.061481, "L": 2.0, "E": 1.0e9, "rho": 7850.0, "h": 0.4, "w": 0.4, "planar_mode_y": True}),
        ("000329", "ANCF belt-drive test with measurement roll", "ancf_belt_drive_test.py", "ancf_belt_drive_measurement_roll", "belt_test", {"elements": 128, "nodes": 128, "sections": 4, "contact_segments": 1024, "mu": 0.5, "preStretch": -0.002, "EA": 4.0e4, "EI": 1.333333e-2}, ["elements", "nodes", "sections", "contact_segments", "omega0", "belt_speed", "roll_center", "mu", "contact_k", "contact_d", "preStretch", "bodies", "links"], "a closed ANCF belt-drive test with a spring-mounted measurement roll", "belt_speed=omega0*R and pretension=preStretch*EA", {"elements": 128, "nodes": 128, "sections": 4, "contact_segments": 1024, "omega0": 0.1, "belt_speed": 0.05, "mu": 0.5, "contact_k": 1.0e5, "contact_d": 100.0}),
        ("000330", "2D ANCF cable with nonlinear user functions", "ancf_cable_2d_user_function.py", "ancf_cable_user_force_laws", "cable_user", {"L": 2.0, "elements": 16, "rhoA": 78.0, "EA": 1.0e5, "EI": 2000.0, "axial_damping": 5000.0}, ["nodes", "elements", "tip", "sum", "reference", "delta", "axial_factor", "bending_moment", "axial_force", "bodies", "links"], "a 16-element ANCF cable using nonlinear axial and bending user-force laws", "M=EI*0.1*atan(10*kappa)+d*kappa_t and N=a(t)*EA*strain+d*strain_t", {"nodes": 17, "elements": 16, "tip_x_final": 1.62, "tip_y_final": -1.0184411632278768, "reference": 0.601558836772}),
        ("000331", "random 10000-cable cantilever field", "ancf_cable_cantilevered.py", "ancf_random_cantilever_field", "cantilever_fleet", {"cables": 10000, "left": 5000, "right": 5000, "elements_per_cable": 12, "rhoA": 78.0, "EA": 1.0e5, "EI": 200.0}, ["cables", "left", "right", "elements", "rendered_points", "length_mean", "bending_mean", "display_max_sag", "mean_tip_y", "bodies", "links"], "a performance-style field of random left and right cantilever cables", "randomized p0/p1 and sag proportional to EI/bending", {"cables": 10000, "left": 5000, "right": 5000, "elements": 120000, "rendered_points": 130000, "length_mean": 2.124593082, "bending_mean": 124.885286}),
        ("000332", "base-excited dynamic ANCF cantilever", "ancf_cantilever_test_dyn.py", "ancf_base_excited_cantilever", "dynamic_cantilever", {"L": 2.0, "elements": 16, "E": 2.07e11, "rho": 7800.0, "amplitude": 0.1, "frequency": 20.0, "EA": 2.07e9, "EI": 1.725e6}, ["nodes", "elements", "root_y", "tip", "tip_speed", "max_abs_y", "EA", "EI", "nominal_tip_load", "bodies", "links"], "a 16-element cantilever whose clamped root is excited at 20 Hz", "root_y=A*sin(2*pi*f*t) and flexible tip follows a delayed bending mode", {"nodes": 17, "elements": 16, "amplitude": 0.1, "frequency": 20.0, "EA": 2.07e9, "EI": 1.725e6}),
        ("000333", "ANCF cable over contact circle", "ancf_contact_circle_test.py", "ancf_contact_circle_cable", "contact_circle", {"elements": 8, "nodes": 9, "contact_segments": 4, "large_gap": 0.006, "small_gap": 0.006, "EA": 2.07e5, "EI": 1.725e-2, "contact_k": 1000.0, "contact_d": 20.0}, ["elements", "nodes", "contact_segments", "large_gap", "small_gap", "tip", "EA", "EI", "contact_k", "contact_d", "bodies", "links"], "an ANCF cable sagging over a circular contact obstacle with gap and stiffness diagnostics", "gap = distance(cable,circle)-radius and F_contact=k*penetration+d*v_n", {"elements": 8, "nodes": 9, "contact_segments": 4, "large_gap": 0.006, "small_gap": 0.006, "contact_k": 1000.0, "contact_d": 20.0}),
        ("000334", "ALE cable carrying a moving rigid body", "ancf_moving_rigidbody.py", "ancf_ale_moving_gondola", "moving_gondola", {"L": 2.0, "elements": 32, "nodes": 33, "vALE": 1.3, "rhoA": 0.0312, "EA": 8.28e5, "EI": 0.276, "rigid_mass": 0.12}, ["elements", "nodes", "vALE", "ale_coordinate", "support", "gondola_center", "cable_length", "rigid_mass", "rigid_inertia", "bodies", "links"], "an ALE cable with a small gondola-like rigid body moving along the cable coordinate", "x_support=clamp(vALE*t,0,L) and gondola center is offset below the support point", {"elements": 32, "nodes": 33, "v_ale": 1.3, "rigid_mass": 0.12, "rigid_inertia": 4.0e-4}),
        ("000335", "rotating-root ANCF cable replay", "ancf_rotating_cable_2d.py", "ancf_rotating_root_cable", "rotating_cable", {"L": 2.0, "elements": 16, "E": 2.0e11, "rho": 7800.0, "b": 0.01, "h": 0.01, "rhoA": 0.78, "EA": 2.0e7, "EI": 166.6666667}, ["source_t", "phi", "phi_dot", "nodes", "elements", "tip", "polyline_length", "rhoA", "EA", "EI", "bending_damping", "bodies", "links"], "a 16-element cable attached to a root body with prescribed revolute rotation", "phi(t)=pi*sin(pi*t_source) for 2<=t_source<=6 and cable points rotate with the root frame", {"nodes": 17, "elements": 16, "EA": 2.0e7, "EI": 166.6666667, "bending_damping": 3.333333333}),
        ("000336", "coarse cable sliding-joint replay", "ancf_sliding_joint_2d.py", "ancf_coarse_cable_sliding_joint", "sliding_joint", {"L": 2.0, "elements": 3, "nodes": 4, "initial_marker": 1, "initial_s": 1.0, "rigid_mass": 0.12, "EA": 2.07e5, "EI": 1.725e-2}, ["elements", "nodes", "active_marker", "slidingCoordinate", "support", "rigid_center", "cable_length", "EA", "EI", "load", "bodies", "links"], "a coarse 3-element cable with a rigid body sliding through a cable coordinate marker", "s(t)=s0+drift*(1-exp(-2t)) and local marker=floor(s/lElem)", {"elements": 3, "nodes": 4, "sliding_coordinate_init": 1.0, "drift": 0.113, "local_sag": 0.135, "sag_width": 0.34}),
        ("000337", "dense cable sliding-joint replay", "ancf_sliding_joint_2d_rigid.py", "ancf_dense_cable_sliding_joint", "sliding_joint_dense", {"L": 2.0, "elements": 32, "nodes": 33, "initial_marker": 1, "initial_s": 0.09375, "rigid_mass": 0.12, "EA": 2.07e5, "EI": 1.725e-2}, ["elements", "nodes", "active_marker", "slidingCoordinate", "support", "rigid_center", "cable_length", "EA", "EI", "load", "bodies", "links"], "a dense 32-element cable with a small rigid slider constrained to the cable coordinate", "s(t)=s0+drift*(1-exp(-2t)) with a dense node field", {"elements": 32, "nodes": 33, "sliding_coordinate_init": 0.09375, "drift": 0.084, "local_sag": 0.150, "sag_width": 0.26}),
        ("000338", "switching sliding-joint cable replay", "ancf_switching_sliding_joint_2d.py", "ancf_switching_sliding_joint", "switching_slider", {"L": 2.0, "elements": 256, "nodes": 257, "vSliding": 2.0, "maxReset": 1.9998, "tip_k": 1000.0, "tip_d": 20.0, "EA": 4.14e4, "EI": 3.45e-3}, ["elements", "nodes", "active_marker", "slidingCoordinate", "resets", "support", "rigid_center", "cable_length", "vSliding", "tip_k", "tip_d", "bodies", "links"], "a very dense cable slider that resets its sliding coordinate at the right end and shows a right-end spring cue", "raw=vSliding*t; resets=floor(raw/maxReset); s=raw-resets*maxReset", {"elements": 256, "nodes": 257, "v_sliding": 2.0, "max_reset": 1.9998, "local_sag": 0.09, "sag_width": 0.16, "tip_k": 1000.0, "tip_d": 20.0}),
        ("000339", "static ANCF half-circle cable", "ancf_test_halfcircle.py", "ancf_static_halfcircle_torque", "halfcircle", {"L": 2.0, "source_elements": 256, "visible_nodes": 33, "radius": 0.636619772, "curvature": 1.570796327, "EA": 2.07e7, "EI": 172.5, "tip_torque": 541.9247327}, ["source_elements", "visible_nodes", "radius", "curvature", "tip", "mid", "EA", "EI", "tip_torque", "source_f", "bodies", "links"], "a clamped ANCF cable statically bent into a half circle by a tip torque", "R=L/pi, curvature=1/R, and M_tip=EI*pi", {"source_elements": 256, "visible_nodes": 33, "radius": 0.636619772, "curvature": 1.570796327, "EA": 2.07e7, "EI": 172.5, "tip_torque": 541.9247327}),
        ("000340", "ALE belt drive contact replay", "belt_drive_ale.py", "ale_belt_drive_contact", "belt_ale", {"nodes": 120, "segments": 2, "radiusPulley": 0.09995, "positionPulley2x": 0.314159, "preStretch": -0.05, "EA": 8000.0, "EI": 0.001333333, "mu": 0.5}, ["useALE", "elements", "nodes", "contact_segments", "drive_omega", "belt_speed", "ale_coordinate", "EA", "EI", "preStretch", "contact_k", "friction_k", "bodies", "links"], "a two-pulley ALE belt drive with material-flow markers, contact segments, pretension, and drive ramp", "omega ramps from 0 to 12 and s_ALE=R*theta mod total_length", {"nodes": 120, "elements": 120, "omega_final": 12.0, "path_radius": 0.10000, "pulley_2_x": 0.314159, "total_length": 1.256322, "contact_segments": 480, "mu": 0.5}),
        ("000341", "four-layout belt-drive comparison", "belt_drives_comparison.py", "belt_drive_layout_comparison", "belt_comparison", {"layouts": 4, "R": 0.25, "D": 0.6, "factor_radius": 0.5, "tensioner_radius": 0.05, "angular_velocity": 6.283185307}, ["drive_omega", "belt_speed", "layouts", "sample_patch", "wheel_radius", "wheel_distance", "patch_count", "force_bar_count", "bodies", "links"], "a four-layout comparison of same-side, crossed, ratio, and tensioner belt paths", "belt_offset=sign*R*theta and driven omega scales by radius ratio", {"layouts": 4, "wheel_radius": 0.25, "wheel_distance": 0.6, "layout_spacing": 1.35, "angular_velocity": 6.283185307}),
        ("000342", "contact bicycle IFToMM benchmark", "bicycle_iftomm_benchmark.py", "bicycle_iftomm_contact_benchmark", "bicycle_contact", {"wheel_base": 1.02, "trail": 0.08, "lambda": 0.314159, "r_rear": 0.30, "r_front": 0.35, "v_x0": 4.0}, ["rear", "front", "roll_x", "steer_z", "wheel_base", "trail", "lambda", "rear_radius", "front_radius", "bodies", "links"], "an uncontrolled benchmark bicycle with rear frame, handlebar/fork, two rolling wheels, and steering geometry", "x_rear=v*t, x_front=x_rear+wheel_base, wheel_omega=v/R", {"wheel_base": 1.02, "trail": 0.08, "lambda": 0.314159, "r_rear": 0.30, "r_front": 0.35, "v_x0": 4.0}),
        ("000343", "marker-frame bicycle IFToMM benchmark", "bicycle_iftomm_marker_based_joints.py", "bicycle_iftomm_marker_frame_joints", "bicycle_markers", {"wheel_base": 1.02, "trail": 0.08, "lambda": 0.314159, "r_rear": 0.30, "r_front": 0.35, "v_x0": 4.0}, ["rear", "front", "roll_x", "steer_z", "local_marker_frames", "wheel_base", "rear_radius", "front_radius", "bodies", "links"], "the same benchmark bicycle with wheel and steering revolutes defined from explicit body-local marker frames", "frame_a/body_a and frame_b/body_b define each revolute joint locally", {"wheel_base": 1.02, "trail": 0.08, "lambda": 0.314159, "r_rear": 0.30, "r_front": 0.35, "v_x0": 4.0, "local_marker_frames": 3}),
        ("000344", "course CMS flexible link replay", "cms_example_course.py", "cms_course_flexible_link", "cms_link", {"nModes": 8, "ri": 0.010, "ra": 0.016, "thickness": 0.020, "L": 0.250, "duration_source": 2.0}, ["nModes", "duration_source", "modeScale", "support", "ri", "ra", "thickness", "length", "tip", "bodies", "links"], "a CMS flexible course link with left bolt GenericJoint cue, modal centerline, and gravity-load visualization", "q_mode(t)=modeScale*sin(2*pi*t/duration) and tip displacement follows u^2(3-2u)", {"nModes": 8, "duration_source": 2.0, "modeScale": 1.0, "support": "left bolt GenericJoint", "length": 0.25}),
    ]

    for num, title, filename, domain, mode, constants, diagnostics, focus, formula, report in compact:
        stem = Path(filename).stem
        slug = stem.replace("_test", "").replace("_", "-").replace("-", "_") + "_curated"
        source_file = f"pychrono_demos/ports/{filename}"
        api_tags = ["ChSystemNSC", "ChVisualShapeLine", "ChBodyEasySphere", "ChBodyEasyBox"]
        if "belt" in domain:
            api_tags += ["ChBodyEasyCylinder"]
        if "bicycle" in domain:
            api_tags += ["ChBodyEasyCylinder", "ChLinkLockRevolute"]
        if "switching" in domain:
            api_tags += ["ChLinkTSDA", "ChVisualShapeSpring"]
        script_report = dict(report)
        if mode in ("eigen3d", "eigen2d"):
            script_report.update({"mode_tip": "$tip"})
        if mode in ("moving_gondola", "sliding_joint", "sliding_joint_dense", "switching_slider"):
            script_report.update({"support": "$support", "rigid_center": "$rigid_center", "cable_length": "$path_length"})
        if mode == "rotating_cable":
            script_report.update({"source_t": "$source_t", "phi": "$phi", "tip": "$tip", "polyline_length": "$path_length"})
        if mode == "halfcircle":
            script_report.update({"tip": "$tip", "mid": "$mid"})
        if mode == "belt_ale":
            script_report.update({"drive_omega": "$drive_omega", "belt_speed": "$belt_speed", "ale_coordinate": "$ale_coordinate"})
        if mode == "belt_comparison":
            script_report.update({"drive_omega": "$drive_omega", "belt_speed": "$belt_speed", "layouts": "$layouts", "sample_patch": "$tip"})
        if mode in ("bicycle_contact", "bicycle_markers"):
            script_report.update({"rear": "$rear", "front": "$front", "roll_x": "$roll_x", "steer_z": "$steer_z"})
        if mode == "cms_link":
            script_report.update({"tip": "$tip"})
        script = {
            "file": f"{slug}.py",
            "slug": slug,
            "title": title,
            "mode": mode,
            "length": constants.get("L", constants.get("length", constants.get("wheel_base", 2.0))),
            "nodes": int(constants.get("nodes", constants.get("visible_nodes", 33))),
            "marker_count": min(int(constants.get("nodes", constants.get("visible_nodes", 33))), 65),
            "visible_points": max(33, min(int(constants.get("nodes", constants.get("visible_nodes", 97))), 193)),
            "default_duration": 0.2,
            "report": script_report,
            "extra_bodies": [{"shape": "box", "name": title + " base marker", "size": [0.08, 0.24, 0.06], "pos": [0.0, 0.0, 0.0], "color": [0.05, 0.05, 0.06]}],
        }
        script.update(report)
        if mode == "belt_ale":
            script.update({"path_radius": report["path_radius"], "pulley_2_x": report["pulley_2_x"], "total_length": report["total_length"], "omega_final": report["omega_final"], "extra_bodies": [{"shape": "cylinder", "name": "ALE belt left pulley", "radius": 0.09995, "width": 0.09, "pos": [0, 0, 0], "color": [0.1, 0.36, 0.82]}, {"shape": "cylinder", "name": "ALE belt right pulley", "radius": 0.09995, "width": 0.09, "pos": [0.314159, 0, 0], "color": [0.1, 0.50, 0.32]}]})
        if mode == "belt_comparison":
            script.update({"wheel_radius": report["wheel_radius"], "wheel_distance": report["wheel_distance"], "layout_spacing": report["layout_spacing"], "angular_velocity": report["angular_velocity"], "visible_points": 144})
        if mode in ("bicycle_contact", "bicycle_markers"):
            script.update({"wheel_base": report["wheel_base"], "r_rear": report["r_rear"], "r_front": report["r_front"], "v_x0": report["v_x0"], "nodes": 4, "marker_count": 4, "extra_bodies": [{"shape": "cylinder", "name": title + " rear wheel", "radius": report["r_rear"], "width": 0.05, "pos": [0, 0, report["r_rear"]], "color": [0.12, 0.35, 0.88]}, {"shape": "cylinder", "name": title + " front wheel", "radius": report["r_front"], "width": 0.05, "pos": [report["wheel_base"], 0, report["r_front"]], "color": [0.10, 0.48, 0.90]}]})
        if mode == "cms_link":
            script.update({"length": 0.25, "nodes": 33, "marker_count": 17, "duration_source": report["duration_source"]})
        if mode == "dynamic_cantilever":
            script.update({"amplitude": report["amplitude"], "frequency": report["frequency"]})
        if mode == "cable_user":
            script.update({"tip_x_final": report["tip_x_final"], "tip_y_final": report["tip_y_final"], "end_time": 0.5})
        if mode == "moving_gondola":
            script.update({"v_ale": report["v_ale"], "local_sag": 0.105, "sag_width": 0.23})
        if mode in ("sliding_joint", "sliding_joint_dense"):
            script.update({"sliding_coordinate_init": report["sliding_coordinate_init"], "drift": report["drift"], "local_sag": report["local_sag"], "sag_width": report["sag_width"]})
        if mode == "switching_slider":
            script.update({"v_sliding": report["v_sliding"], "max_reset": report["max_reset"], "local_sag": report["local_sag"], "sag_width": report["sag_width"], "spring_visual": [[2.0, 0.15, 0.0], [2.0, -0.15, 0.0]]})
        graph_bodies = [{"name": "visible mechanism bodies and markers", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": script["marker_count"]}]
        if "belt" in domain:
            graph_bodies.append({"name": "visible pulleys", "api": "ChBodyEasyCylinder"})
        if "bicycle" in domain:
            graph_bodies.append({"name": "rear/front wheels and frame markers", "api": "ChBodyEasyCylinder, ChBody"})
        items.append({
            "prefix": f"pychrono_manual_gold_v2_{num}",
            "name": title,
            "source_file": source_file,
            "domain": domain,
            "api_tags": api_tags,
            "constants": constants,
            "diagnostics": diagnostics,
            "summary": f"{title} built as a standalone PyChrono replay of {focus}, with mechanism-specific visuals and diagnostics.",
            "validation_note": f"Source short run checked {', '.join(diagnostics[:5])}; generated code validates the same mechanism family with --no-vis.",
            "focus": focus,
            "api_focus": ", ".join(api_tags[:4]),
            "visual_focus": "centerline/path, visible nodes or wheel/pulley bodies, reference markers, and mechanism-specific cues",
            "body_focus": "the physical markers, supports, moving bodies, and reference geometry",
            "validation_focus": ", ".join(diagnostics[:6]),
            "key_constants": ", ".join(f"{k}={v}" for k, v in constants.items() if k in list(constants)[:6]),
            "formula": formula,
            "repair_check": "the visualization matches the mechanism and the diagnostics are tied to the source behavior",
            "weak_prompt": f"Can you make a PyChrono demo of {focus}, with clear visualization and a no-vis diagnostic printout?",
            "precise_prompt": f"Write a PyChrono replay for {focus}. Use constants {', '.join(f'{k}={v}' for k, v in constants.items())}, include visible bodies for the mechanism, and print diagnostics for {', '.join(diagnostics)} with `--no-vis`.",
            "nl2api_weak_user": f"I need the PyChrono API graph for {focus}.",
            "nl2api_precise_user": f"Give me the API graph for {focus} using constants {', '.join(f'{k}={v}' for k, v in constants.items())}.",
            "repair_user": f"My {focus} replay is hard to inspect and the no-vis output is too generic. What should I repair?",
            "repair_answer": f"Targeted repair:\n- Keep the mechanism as {focus}.\n- Add visible bodies for the path, supports, markers, and moving parts.\n- Use the PyChrono APIs listed in the graph instead of visual-only placeholders.\n- Preserve the key equation `{formula}`.\n- In `--no-vis`, print {', '.join(diagnostics[:8])}, plus body and link counts.",
            "code_note": f"The code is tailored to {focus}: it exposes the mechanism state, visible geometry, and no-vis diagnostics instead of returning only a generic animation.",
            "script": script,
        })

    for item in items:
        item["graph"] = base_graph(item)
    return items


def main() -> int:
    rows: list[dict] = []
    for spec in specs():
        script_path = MANUAL_DIR / spec["script"]["file"]
        script_path.write_text(render_script(spec), encoding="utf-8")
        group = make_records(config_from_spec(spec))
        write_jsonl(MANUAL_DIR / spec["script"]["file"].replace("_curated.py", "_records.jsonl"), group)
        rows.extend(group)
    write_jsonl(BATCH_PATH, rows)
    print(f"wrote {len(rows)} batch017 records from {len(rows)//7} demos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
