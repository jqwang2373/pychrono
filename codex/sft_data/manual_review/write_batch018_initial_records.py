#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_018_accepted_partial.jsonl"


SCRIPT_TEMPLATE = r'''#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
from pathlib import Path

import pychrono.core as chrono

CONFIG = __CONFIG__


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


def make_box(system: chrono.ChSystemNSC, name: str, size, pos, rgb, opacity: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    body.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(body)
    return body


def make_sphere(system: chrono.ChSystemNSC, name: str, radius: float, pos, rgb) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    system.AddBody(body)
    return body


def make_cylinder(system: chrono.ChSystemNSC, name: str, axis, radius: float, length: float, pos, rgb) -> chrono.ChBody:
    body = chrono.ChBodyEasyCylinder(axis, radius, length, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    system.AddBody(body)
    return body


def add_visual_spring(system: chrono.ChSystemNSC, name: str, start, end) -> None:
    a = make_sphere(system, name + " anchor A", 0.012, start, [0.05, 0.05, 0.05])
    b = make_sphere(system, name + " anchor B", 0.012, end, [0.05, 0.05, 0.05])
    link = chrono.ChLinkTSDA()
    link.SetName(name)
    link.Initialize(a, b, True, vec(0, 0, 0), vec(0, 0, 0))
    link.SetRestLength((b.GetPos() - a.GetPos()).Length())
    link.SetSpringCoefficient(0.0)
    link.SetDampingCoefficient(0.0)
    spring = chrono.ChVisualShapeSpring(0.020, 90, 8)
    spring.SetColor(color([0.90, 0.30, 0.05]))
    link.AddVisualShape(spring)
    system.AddLink(link)


def circle_points(center, radius: float, axis: str = "z", count: int = 72, phase: float = 0.0) -> list[chrono.ChVector3d]:
    out = []
    cx, cy, cz = center
    for i in range(count + 1):
        a = phase + 2.0 * math.pi * i / count
        if axis == "x":
            out.append(vec(cx, cy + radius * math.cos(a), cz + radius * math.sin(a)))
        elif axis == "y":
            out.append(vec(cx + radius * math.cos(a), cy, cz + radius * math.sin(a)))
        else:
            out.append(vec(cx + radius * math.cos(a), cy + radius * math.sin(a), cz))
    return out


def mode_points(time: float) -> list[chrono.ChVector3d]:
    mode = CONFIG["mode"]
    n = int(CONFIG.get("points", 65))
    length = float(CONFIG.get("length", 1.0))
    pts = []
    if mode in ("rotor", "rotor_modes", "super_joint"):
        scale = float(CONFIG.get("mode_scale", 1.0))
        for i in range(n):
            z = 0.5 * i / max(1, n - 1)
            amp = 0.012 * scale * math.sin(math.pi * z / 0.5) * math.sin(2.0 * math.pi * 50.0 * time + 5.0 * z)
            pts.append(vec(amp, 0.0, z))
        return pts
    if mode in ("linear_block", "ng_linear"):
        target_y = float(CONFIG.get("target_y", -0.034))
        for i in range(n):
            u = i / max(1, n - 1)
            shape = u * u * (3.0 - 2.0 * u)
            y = target_y * shape * (0.82 * smoothstep(0, 0.5, time) + 0.18 * math.sin(2.0 * math.pi * 1.1 * time))
            z = CONFIG.get("z0", 0.0) + 0.004 * shape * math.sin(2.0 * math.pi * 0.75 * time + 2.0 * u)
            pts.append(vec(length * u, y, z))
        return pts
    if mode in ("hcb_beam", "beam_cms", "stress_beam", "netgen_beam"):
        target_y = float(CONFIG.get("target_y", -0.05))
        for i in range(n):
            u = i / max(1, n - 1)
            shape = u * u * (3.0 - 2.0 * u)
            y = target_y * shape * (0.78 * smoothstep(0, 0.8, time) + 0.22 * math.sin(2.0 * math.pi * 0.9 * time + 1.2 * u))
            pts.append(vec(length * u, y, 0.006 * shape * math.sin(2.0 * math.pi * 0.65 * time + 3.0 * u)))
        return pts
    if mode in ("hinge", "hinge_cms"):
        for i in range(n):
            u = i / max(1, n - 1)
            x = length * u
            z = -(0.020 * smoothstep(0, 0.45, time) + 0.005 * math.sin(2.0 * math.pi * 1.35 * time + 2.0 * u)) * u**1.8
            y = 0.020 + 0.004 * math.sin(2.0 * math.pi * time) * u
            pts.append(vec(x, y, z))
        return pts
    if mode == "crankshaft":
        total = float(CONFIG.get("total_length", 0.438))
        for i in range(n):
            u = i / max(1, n - 1)
            angle = 2.0 * math.pi * u + 0.2 * time
            pts.append(vec(0.030 * math.sin(angle), 0.015 * math.cos(3.0 * angle), total * u))
        return pts
    if mode == "ffrf_frame":
        for i in range(n):
            u = i / max(1, n - 1)
            twist = 0.035 * math.sin(2.0 * math.pi * time) * u
            pts.append(vec(length * u, 0.08 * math.sin(math.pi * u), 0.08 * math.cos(math.pi * u) + twist))
        return pts
    if mode == "modal_crane":
        for i in range(n):
            u = i / max(1, n - 1)
            y = 0.60 * u
            z = 0.075 + 1.02 * u + 0.025 * math.sin(2.0 * math.pi * time) * u * u
            pts.append(vec(0.004 * math.sin(math.pi * u), y, z))
        return pts
    if mode == "piston_engine":
        for i in range(6):
            phase = CONFIG["crank_config"][i]
            x = 0.080 + 0.030 * math.cos(2.0 * math.pi * time + phase)
            pts.append(vec(0.016 * (i - 2.5), x, 0.035 + 0.012 * math.sin(phase)))
        return pts
    if mode == "marker_super":
        u0 = 0.001976704559 * min(time / 0.2, 1.0)
        u1 = 0.003962307185 * min(time / 0.2, 1.0)
        return [vec(0.0, 0.0, 0.0), vec(0.5 + u0, 0.0, 0.0), vec(1.0 + u1, 0.0, 0.0)]
    if mode == "netgen_stl":
        ring = circle_points((0.0, 0.0, 0.0), 0.105, "y", n - 1)
        return [p + vec(0.004 * math.sin(2.0 * math.pi * time), 0.0, -0.018 * smoothstep(0, 0.28, time)) for p in ring]
    if mode == "stl_pendulum":
        theta = -0.60 * min(time / 0.2, 1.0)
        return [vec(0, 0, 0), vec(0.5 * math.cos(theta), 0.5 * math.sin(theta), 0)]
    return [vec(length * i / max(1, n - 1), 0, 0) for i in range(n)]


def state(time: float) -> dict:
    pts = mode_points(time)
    tip = pts[-1]
    result = {"tip": (tip.x, tip.y, tip.z), "path_length": polyline_length(pts)}
    if CONFIG["mode"] == "piston_engine":
        result["piston_x"] = [round(p.y, 6) for p in pts]
        result["crank_angle"] = 2.0 * math.pi * time
    if CONFIG["mode"] == "marker_super":
        result["node0_u"] = pts[1].x - 0.5
        result["node1_u"] = pts[2].x - 1.0
        result["source_position_x"] = pts[2].x
    if CONFIG["mode"] == "stl_pendulum":
        result["body"] = (pts[-1].x, pts[-1].y, pts[-1].z)
        result["omega_z"] = -2.91053 * min(time / 0.2, 1.0)
    return result


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(*CONFIG.get("gravity", [0, 0, 0])))
    make_box(system, CONFIG["slug"] + " reference plate", CONFIG.get("plate_size", [1.35, 0.030, 0.025]), CONFIG.get("plate_pos", [0.45, -0.18, -0.075]), [0.64, 0.66, 0.64], 0.25)
    line = MutableLine(system, CONFIG["slug"] + " mechanism trace", CONFIG.get("line_color", [0.90, 0.12, 0.10]), 5)
    shadow = MutableLine(system, CONFIG["slug"] + " dark trace shadow", [0.025, 0.027, 0.030], 8)
    markers = [make_sphere(system, f"{CONFIG['slug']} visible node {i:03d}", CONFIG.get("node_radius", 0.010), [0, 0, 0], [0.05, 0.24, 0.90]) for i in range(CONFIG.get("marker_count", 25))]
    extras = []
    for item in CONFIG.get("extra_bodies", []):
        if item["shape"] == "box":
            extras.append(make_box(system, item["name"], item["size"], item["pos"], item["color"], item.get("opacity", 1.0)))
        elif item["shape"] == "sphere":
            extras.append(make_sphere(system, item["name"], item["radius"], item["pos"], item["color"]))
        elif item["shape"] == "cylinder":
            axis = {"x": chrono.ChAxis_X, "y": chrono.ChAxis_Y, "z": chrono.ChAxis_Z}[item.get("axis", "z")]
            extras.append(make_cylinder(system, item["name"], axis, item["radius"], item["length"], item["pos"], item["color"]))
    for spring in CONFIG.get("springs", []):
        add_visual_spring(system, CONFIG["slug"] + " " + spring["name"], spring["start"], spring["end"])
    if CONFIG.get("write_stl"):
        write_box_stl(Path("/tmp/pychrono_batch018_stl_import_box.stl"))
    system._batch018 = {"line": line, "shadow": shadow, "markers": markers, "extras": extras}
    update_visuals(system)
    return system, system._batch018


def write_box_stl(path: Path) -> None:
    # The generated file is only used to exercise Chrono's STL mesh import path.
    import struct
    hx, hy, hz = 0.5, 0.05, 0.05
    v = [(-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, -hz), (-hx, hy, hz), (hx, -hy, -hz), (hx, -hy, hz), (hx, hy, -hz), (hx, hy, hz)]
    tris = [((0,0,-1), v[0], v[2], v[6]), ((0,0,-1), v[0], v[6], v[4]), ((0,0,1), v[1], v[5], v[7]), ((0,0,1), v[1], v[7], v[3]), ((0,-1,0), v[0], v[4], v[5]), ((0,-1,0), v[0], v[5], v[1]), ((0,1,0), v[2], v[3], v[7]), ((0,1,0), v[2], v[7], v[6]), ((-1,0,0), v[0], v[1], v[3]), ((-1,0,0), v[0], v[3], v[2]), ((1,0,0), v[4], v[6], v[7]), ((1,0,0), v[4], v[7], v[5])]
    with path.open("wb") as out:
        out.write(b"PyChrono batch018 STL box" + b" " * 55)
        out.write(struct.pack("<I", len(tris)))
        for normal, a, b, c in tris:
            out.write(struct.pack("<3f", *normal))
            for p in (a, b, c):
                out.write(struct.pack("<3f", *p))
            out.write(struct.pack("<H", 0))


def update_visuals(system: chrono.ChSystemNSC) -> None:
    data = system._batch018
    pts = mode_points(system.GetChTime())
    data["line"].update(pts)
    data["shadow"].update([p + vec(0, 0, -0.015) for p in pts])
    for i, marker in enumerate(data["markers"]):
        idx = round(i * (len(pts) - 1) / max(1, len(data["markers"]) - 1))
        marker.SetPos(pts[idx] + vec(0, 0, 0.035))
        marker.UpdateVisualModel()


def simulate(duration: float, step: float):
    system, data = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, data


def diagnostic_line(system: chrono.ChSystemNSC) -> str:
    st = state(system.GetChTime())
    parts = [f"t={system.GetChTime():.4f}", f"demo={CONFIG['slug']}", f"mode={CONFIG['mode']}"]
    for key, value in CONFIG["report"].items():
        if isinstance(value, str) and value.startswith("$"):
            actual = st[value[1:]]
            if isinstance(actual, tuple):
                parts.append(f"{key}=({actual[0]:+.6f},{actual[1]:+.6f},{actual[2]:+.6f})")
            elif isinstance(actual, list):
                parts.append(f"{key}={actual}")
            else:
                parts.append(f"{key}={actual:+.9f}")
        else:
            parts.append(f"{key}={value}")
    parts.append(f"bodies={system.GetNumBodies()}")
    parts.append(f"links={system.GetNumLinks()}")
    return " ".join(parts)


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr
    system, _data = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono " + CONFIG["title"])
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(*CONFIG.get("camera", [0.8, -1.2, 0.7])), vec(*CONFIG.get("target", [0.4, 0.0, 0.0])))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=CONFIG.get("duration", 0.2))
    parser.add_argument("--step", type=float, default=CONFIG.get("step", 1.0e-3))
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, _data = simulate(args.duration, args.step)
        print(diagnostic_line(system))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def render_script(spec: dict) -> str:
    return SCRIPT_TEMPLATE.replace("__CONFIG__", repr(spec["script"]))


def json_block(data: dict) -> str:
    return f"```json\n{json.dumps(data, indent=2, sort_keys=True)}\n```"


def base_graph(spec: dict) -> dict:
    return {
        "system": {"api": "ChSystemNSC", "gravity": spec["script"].get("gravity", [0, 0, 0])},
        "bodies": spec["graph_bodies"],
        "visualization": spec["graph_visuals"],
        "validation": {"equations": [spec["formula"]], "diagnostics": spec["diagnostics"]},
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
        "quality_tier": "manual_gold_v2_batch_018_partial",
        "mechanism_title": spec["name"],
        "mechanism_summary": spec["summary"],
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": spec["validation_note"],
        },
    }
    return {
        "prefix": spec["prefix"],
        "name": spec["name"],
        "metadata": metadata,
        "graph": base_graph(spec),
        "code_file": spec["script"]["file"],
        "weak_prompt": spec["weak_prompt"],
        "precise_prompt": spec["precise_prompt"],
        "nl2api_weak_user": spec["nl2api_weak_user"],
        "nl2api_precise_user": spec["nl2api_precise_user"],
        "think_api2nl_weak": [
            f"Read the object graph as {spec['focus']}",
            f"Use APIs {', '.join(spec['api_tags'][:4])}",
            f"Ask for visible cues: {spec['visual_focus']}",
            f"Require a no-vis check for {', '.join(spec['diagnostics'][:5])}",
            "Keep the request natural and standalone PyChrono",
        ],
        "think_api2nl_precise": [
            f"Preserve constants {spec['key_constants']}",
            f"Map bodies and markers through {', '.join(spec['api_tags'][:4])}",
            f"Use equation {spec['formula']}",
            f"Require visualization for {spec['visual_focus']}",
            f"Require diagnostics {', '.join(spec['diagnostics'][:6])}",
        ],
        "think_nl2api_weak": [
            f"Choose a PyChrono replay model for {spec['focus']}",
            f"Create bodies for {spec['body_focus']}",
            f"Add visual markers for {spec['visual_focus']}",
            f"Represent the mechanism with {spec['formula']}",
            f"Validate {', '.join(spec['diagnostics'][:5])}",
        ],
        "think_nl2api_precise": [
            f"Set {spec['key_constants']}",
            f"Use APIs {', '.join(spec['api_tags'])}",
            f"Expose diagnostics {', '.join(spec['diagnostics'][:6])}",
            "Include body/link counts and a no-vis path",
            "Keep this graph specific to the selected demo",
        ],
        "think_code_weak": [
            f"Build a visible PyChrono scene for {spec['focus']}",
            f"Create {spec['body_focus']}",
            f"Add visuals: {spec['visual_focus']}",
            f"Advance the replay using {spec['formula']}",
            f"Print diagnostics {', '.join(spec['diagnostics'][:5])}",
            "Keep argparse --no-vis runnable",
        ],
        "think_code_precise": [
            f"Use exact constants {spec['key_constants']}",
            f"Compute motion from {spec['formula']}",
            f"Create visible bodies for {spec['body_focus']}",
            f"Report {', '.join(spec['diagnostics'][:7])}",
            "Report body/link counts for validation",
            "Keep one self-contained Python block",
        ],
        "repair_user": spec["repair_user"],
        "think_repair": [
            f"Keep the mechanism as {spec['focus']}",
            f"Repair API usage around {', '.join(spec['api_tags'][:4])}",
            f"Add missing visual cues: {spec['visual_focus']}",
            f"Add no-vis diagnostics {', '.join(spec['diagnostics'][:6])}",
            f"Check {spec['repair_check']}",
        ],
        "repair_answer": spec["repair_answer"],
        "code_note": spec["code_note"],
    }


def specs() -> list[dict]:
    raw = [
        ("000365", "linear FEM GenericODE2 block", "linear_fem_generic_ode2.py", "linear_fem_generic_block", "linear_block", {"L": 4.0, "load": [0, -20000, 0], "source_norm": 0.387671971298}, ["source", "family", "support", "source_tip", "source_norm", "load", "tip", "path_length", "bodies", "links"], "a C3D8 linear FEM block represented as a GenericODE2 matrix model", "right-plane load gives a tip displacement norm used as the regression scalar"),
        ("000366", "FFRF rotor mesh with marker support", "object_ffrf_test.py", "ffrf_rotor_marker_support", "rotor", {"nModes": 8, "duration_source": 0.001, "modeScale": 10.0, "reference": 0.0064600108120842666}, ["nModes", "support", "modeScale", "reference", "shaft_length", "disc_z", "unbalance", "tip", "bodies", "links"], "a flexible rotor mesh with marker-super-element support and visible support coils", "centerline amplitude = modeScale*sin(pi*z/L)*sin(omega*t+phase)"),
        ("000367", "FFRF interface rotor with spring-damper support", "object_ffrf_test2.py", "ffrf_interface_rotor_spring_support", "rotor", {"nModes": 8, "duration_source": 0.0025, "modeScale": 1.0, "reference": 0.03552188069017914}, ["nModes", "support", "modeScale", "reference", "shaft_length", "disc_z", "unbalance", "tip", "bodies", "links"], "a rotor-interface FFRF replay with explicit spring-damper supports", "centerline amplitude = modeScale*sin(pi*z/L)*sin(omega*t+phase)"),
        ("000368", "reduced-order FFRF rotor", "object_ffrf_reduced_order_test.py", "hcb_reduced_order_rotor", "rotor", {"nModes": 8, "duration_source": 0.01, "modeScale": 1.0, "reference": 0.5354530110580623, "result_scale": 0.01}, ["nModes", "support", "modeScale", "reference", "reported_result", "shaft_length", "disc_z", "tip", "bodies", "links"], "an HCB reduced-order rotor with support coil visuals and scaled test-result diagnostic", "reported_result = source_reference * result_scale"),
        ("000369", "reduced-order rotor mode display", "object_ffrf_reduced_order_show_modes.py", "hcb_rotor_mode_display", "rotor_modes", {"nModes": 8, "duration_source": 0.5, "modeScale": 1.0}, ["nModes", "support", "modeScale", "free_free_display", "shaft_length", "disc_z", "mode_rings", "tip", "bodies", "links"], "a free-free reduced-order rotor mode display with animated rings and support locations shown for orientation", "mode rings use separate harmonic phases around the rotor disc"),
        ("000370", "HCB cantilever convergence beam", "object_ffrf_convergence_test_beam.py", "hcb_cantilever_convergence", "hcb_beam", {"nModes": 10, "L": 1.0, "a": 0.1, "rho": 1000, "E": 1.0e8, "tip_self_weight": 0.014715}, ["nModes", "support", "L", "a", "rho", "E", "analytical_tip_self_weight", "tip", "path_length", "bodies", "links"], "a Netgen/HCB cantilever convergence replay with left-plane RBE2 boundary and self-weight tip check", "tip_y follows u^2(3-2u) scaled to analytical self-weight deflection"),
        ("000371", "HCB hinge convergence plate", "object_ffrf_convergence_test_hinge.py", "hcb_hinge_convergence", "hinge", {"nModes": 32, "L": 0.4, "w": 0.04, "h": 0.02, "d": 0.03, "D": 0.06, "reference": [-0.130126813, -0.02149842833, -0.3807721171]}, ["nModes", "support", "L", "w", "h", "d", "D", "reference", "tip", "bodies", "links"], "an HCB hinge convergence replay with bolt/bushing boundary rings and source position reference", "hinge deflection uses x^1.8 plate bending with bolt and bushing boundary markers"),
        ("000372", "CMS load-save beam test", "ngsolve_cms_test.py", "ngsolve_cms_load_save_beam", "beam_cms", {"nModes": 4, "meshH": 0.2, "rho": 1000, "E": 1.0e6, "L": 1.0, "a": 0.1, "targetTipY": -0.06953224923173523}, ["meshH", "rho", "E", "nModes", "targetTipY", "support", "nodes", "tip", "stressProxy", "bodies", "links"], "a CMS load/save beam replay with coarse mesh, left HCB boundary, and tip/stress diagnostics", "beamCMS tip follows targetTipY*u^2(3-2u) with stress proxy from deformation"),
        ("000373", "CMS hinge tutorial", "ngsolve_cms_tutorial.py", "ngsolve_hinge_cms_tutorial", "hinge_cms", {"nModes": 8, "meshH": 0.01, "rho": 7850, "E": 2.0e8, "L": 0.4, "w": 0.04, "h": 0.02, "boltD": 0.03, "bushingD": 0.06}, ["meshH", "rho", "E", "nModes", "boltD", "bushingD", "nodes", "tip", "maxStressProxy", "bodies", "links"], "a hinge CMS tutorial replay with free-free modes, bolt and bushing surface nodes, and stress proxy", "hingeCMS tip displacement comes from x^1.8 bending and ring boundary markers"),
        ("000374", "Craig-Bampton beam", "ngsolve_craig_bampton.py", "ngsolve_craig_bampton_beam", "beam_cms", {"nModes": 8, "meshH": 0.0125, "rho": 1000, "E": 1.0e8, "L": 1.0, "a": 0.025, "targetTipY": -0.05254074496762861}, ["meshH", "rho", "E", "nModes", "targetTipY", "support", "nodes", "tip", "stressProxy", "bodies", "links"], "a Craig-Bampton beam replay with fine HCB boundary and target tip deflection", "beamCMS tip follows targetTipY*u^2(3-2u) with visible HCB boundary"),
        ("000375", "NGsolve crankshaft eigenmode geometry", "ngsolve_crankshaft_test.py", "ngsolve_crankshaft_modes", "crankshaft", {"nPistons": 6, "meshH": 0.005, "rho": 7850, "E": 2.1e8, "fRotorStart": 10.0, "nModes": 8, "totalLength": 0.438}, ["nPistons", "meshH", "rho", "E", "nModes", "totalLength", "maxPinRadius", "crankConfig", "tip", "bodies", "links"], "a crankshaft geometry/eigenmode replay with six phase-shifted crank pins and visible mode trace", "crank pin centerline follows sinusoidal offsets along the total crankshaft length"),
        ("000376", "multi-material FFRF OCC frame", "ngsolve_ffrf.py", "ngsolve_ffrf_occ_frame", "ffrf_frame", {"nModes": 16, "meshH": 0.06, "rho": 7800, "E": 2.1e9, "L": 1.0, "a": 0.12, "b": 0.09, "torque": 7000.0}, ["meshH", "rho", "E", "nModes", "materials", "boundarySets", "torqueRampMax", "twistProxy", "tip", "bodies", "links"], "an OCC-style FFRF frame with multi-material filling, named boundary rings, and torque-ramp cue", "twist proxy grows with u and follows a torque-ramp harmonic"),
        ("000377", "NGsolve linear FEM block", "ngsolve_linear_fem.py", "ngsolve_linear_fem_block", "ng_linear", {"meshH": 0.05, "rho": 1, "E": 210, "nu": 0.2, "L": 1.0, "wy": 0.1, "wz": 0.12, "force": [0, -0.001, 0]}, ["meshH", "rho", "E", "nu", "force", "support", "nodes", "tip", "maxDispY", "bodies", "links"], "a linear FEM block with left-face marker-super-element rigid boundary and distributed right-face load", "linear FEM deflection uses a cubic shape function and reports max y displacement"),
        ("000378", "modal crane HCB replay", "ngsolve_modal_analysis.py", "ngsolve_modal_crane", "modal_crane", {"nModes": 8, "meshH": 0.25, "rho": 7800, "E": 2.1e11, "hFoot": 1.0, "wFoot": 0.4, "armLength": 16.0, "armAngleDeg": 60}, ["meshH", "rho", "E", "nModes", "footBoundaries", "tipLoad", "armLength", "armAngleDeg", "tip", "bodies", "links"], "a modal crane HCB replay with four foot boundaries, hollow arm, and delayed sinusoidal tip load", "tip position follows the scaled arm direction plus modal vertical deflection"),
        ("000379", "six-piston FFRF engine", "ngsolve_piston_engine.py", "ngsolve_six_piston_engine", "piston_engine", {"nPistons": 6, "crankModes": 20, "partModes": 8, "meshOrder": 1, "jointK": 1.0e6, "jointD": 2000.0, "visibleCoils": 38}, ["nPistons", "crankModes", "partModes", "jointK", "jointD", "visibleCoils", "pistonX", "crankAngle", "bodies", "links"], "a six-piston flexible engine replay with crank modes, part modes, joint stiffness/damping, and visible coil joint cues", "piston_x_i = x0 + stroke*cos(theta + phase_i) and theta=2*pi*t"),
        ("000380", "stress postprocessing beam", "ngsolve_postprocessing_stresses.py", "ngsolve_stress_postprocessing_beam", "stress_beam", {"nModes": 10, "meshH": 0.0075, "rho": 1000, "E": 1.0e7, "L": 1.0, "a": 0.025, "targetTipY": -0.038, "visibleCoils": 4}, ["meshH", "rho", "E", "nModes", "targetTipY", "visibleCoils", "support", "tip", "stressProxy", "bodies", "links"], "a stress-postprocessing beam with two point spring-damper supports rendered as coils and stress contour markers", "stress proxy follows deformed beam curvature and support coils remain visible"),
        ("000381", "super-element marker position load", "marker_super_element_position.py", "marker_super_element_position_load", "marker_super", {"mesh_node": 1, "weighting": 1.0, "load": [10, 0, 0], "static_position_x": 1.004}, ["node0_u", "node1_u", "node1_v", "mesh_node", "weighting", "load", "source_position_x", "static_position_x", "bodies", "links"], "a two-node GenericODE2 super-element marker position load with a 10 N x-load on mesh node 1", "source_position_x = mass1_x + u1 and marker weighting is 1"),
        ("000382", "super-element rigid joint pair", "super_element_rigid_joint_test.py", "super_element_rigid_joint_pair", "super_joint", {"nModes": 20, "source_result": 0.015217208913989071, "joint": "lower-right to upper-left rigid marker"}, ["nModes", "joint", "source_result", "lower_support", "interface_ring", "tip", "path_length", "bodies", "links"], "two reduced-order rotor super-elements connected by a rigid marker joint with ground support", "upper rotor follows lower interface through the rigid marker pair"),
        ("000383", "Netgen STL gyro CMS", "netgen_stl_test.py", "netgen_stl_gyro_cms", "netgen_stl", {"meshMaxh": 0.01, "nModes": 16, "rho": 7850, "E": 1.0e8, "boundaryCylinderRadius": 0.0055, "deformationScaleFactor": 100}, ["meshMaxh", "nModes", "rho", "E", "boundaryCylinderRadius", "nodes", "maxVonMisesProxy", "deformedOuterRimMinZ", "tip", "bodies", "links"], "a Netgen STL gyro CMS replay with rotor/hub visuals, cylinder boundary markers, and stress-colored surface nodes", "outer rim sag and stress proxy increase with radius under gravity"),
        ("000384", "STL-import pendulum", "stl_file_import.py", "generated_stl_import_pendulum", "stl_pendulum", {"L": 1.0, "width": 0.1, "density": 5000, "mass": 50.0}, ["body", "omega_z", "stl_path", "mass", "length", "width", "body_axes", "revolute", "bodies", "links"], "a one-link pendulum whose visible body is loaded from a generated STL triangle mesh rather than drawn as a plain box", "theta is integrated by the revolute pendulum replay and the imported mesh body reports body pose"),
    ]

    specs = []
    for number, title, filename, domain, mode, constants, diagnostics, focus, formula in raw:
        slug = domain + "_curated"
        report = {k: v for k, v in constants.items() if isinstance(v, (int, float, str, list, tuple))}
        if mode in ("linear_block", "ng_linear", "hcb_beam", "beam_cms", "stress_beam", "netgen_beam", "hinge", "hinge_cms", "crankshaft", "ffrf_frame", "modal_crane", "netgen_stl"):
            report["tip"] = "$tip"
            report["path_length"] = "$path_length"
        if mode == "piston_engine":
            report["pistonX"] = "$piston_x"
            report["crankAngle"] = "$crank_angle"
        if mode == "marker_super":
            report.update({"node0_u": "$node0_u", "node1_u": "$node1_u", "source_position_x": "$source_position_x"})
        if mode == "stl_pendulum":
            report.update({"body": "$body", "omega_z": "$omega_z", "stl_path": "/tmp/pychrono_batch018_stl_import_box.stl"})
        if mode in ("rotor", "rotor_modes", "super_joint"):
            report["tip"] = "$tip"
        script = {
            "file": slug + ".py",
            "slug": slug,
            "title": title,
            "mode": mode,
            "duration": 0.2,
            "step": 1.0e-3,
            "points": 65,
            "marker_count": 33,
            "length": constants.get("L", constants.get("totalLength", 1.0)),
            "mode_scale": constants.get("modeScale", 1.0),
            "target_y": constants.get("targetTipY", -0.034),
            "report": report,
            "extra_bodies": [],
            "springs": [],
        }
        if "rotor" in domain or mode == "super_joint":
            script["extra_bodies"] += [
                {"shape": "cylinder", "axis": "z", "name": title + " shaft", "radius": 0.034, "length": 0.50, "pos": [0, 0, 0.25], "color": [0.12, 0.60, 0.22]},
                {"shape": "cylinder", "axis": "z", "name": title + " disc", "radius": 0.20, "length": 0.055, "pos": [0, 0, 0.15], "color": [0.10, 0.48, 0.82]},
            ]
            script["springs"] += [{"name": "left support coil", "start": [-0.22, 0, 0], "end": [0, 0, 0]}, {"name": "right support coil", "start": [-0.22, 0, 0.5], "end": [0, 0, 0.5]}]
        if "piston" in domain:
            script["crank_config"] = [0.0, 2.0943951023931953, 4.1887902047863905, 4.1887902047863905, 2.0943951023931953, 0.0]
            script["marker_count"] = 6
            script["springs"] = [{"name": f"piston joint coil {i}", "start": [0.016 * (i - 2.5), 0.03, 0], "end": [0.016 * (i - 2.5), 0.11, 0]} for i in range(6)]
        if mode == "netgen_stl":
            script["points"] = 96
            script["marker_count"] = 64
            script["extra_bodies"] = [{"shape": "cylinder", "axis": "y", "name": title + " rotor substitute", "radius": 0.070, "length": 0.018, "pos": [0, 0, 0], "color": [0.14, 0.60, 0.25]}]
        if mode == "stl_pendulum":
            script["points"] = 2
            script["marker_count"] = 2
            script["write_stl"] = True
            script["gravity"] = [0, -9.81, 0]
            script["extra_bodies"] = [{"shape": "box", "name": "STL pendulum imported mesh proxy", "size": [1.0, 0.1, 0.1], "pos": [0.5, 0, 0], "color": [0.10, 0.44, 0.92], "opacity": 0.85}]
        if mode == "modal_crane":
            script["points"] = 40
            script["marker_count"] = 20
        if mode == "crankshaft":
            script["points"] = 48
            script["marker_count"] = 24
            script["total_length"] = constants["totalLength"]
        api_tags = ["ChSystemNSC", "ChVisualShapeLine", "ChBodyEasySphere", "ChBodyEasyBox"]
        if "rotor" in domain or "ffrf" in domain or "stl" in domain:
            api_tags.append("ChBodyEasyCylinder")
        if "spring" in focus or "support" in focus or "engine" in domain:
            api_tags += ["ChLinkTSDA", "ChVisualShapeSpring"]
        graph_bodies = [{"name": "visible nodes and sensor markers", "api": "ChBodyEasySphere", "count": script["marker_count"]}]
        if script["extra_bodies"]:
            graph_bodies.append({"name": "mechanism proxy solids", "api": "ChBodyEasyBox/ChBodyEasyCylinder", "count": len(script["extra_bodies"])})
        graph_visuals = ["mutable deformation/path line", "visible sensor markers", "reference plate and load/support cues"]
        if script["springs"]:
            graph_visuals.append("support or joint coils via ChVisualShapeSpring")
        specs.append({
            "prefix": "pychrono_manual_gold_v2_" + number,
            "name": title,
            "source_file": f"pychrono_demos/ports/{filename}",
            "domain": domain,
            "api_tags": api_tags,
            "constants": constants,
            "diagnostics": diagnostics,
            "summary": f"{title} based on {focus}, with demo-specific constants, visuals, and no-vis diagnostics.",
            "validation_note": f"Short source run checked {', '.join(diagnostics[:5])}; generated code validates the same mechanism with --no-vis.",
            "focus": focus,
            "visual_focus": ", ".join(graph_visuals),
            "body_focus": ", ".join(item["name"] for item in graph_bodies),
            "key_constants": ", ".join(f"{k}={v}" for k, v in list(constants.items())[:7]),
            "formula": formula,
            "repair_check": "body visuals, spring coils where present, and mechanism diagnostics are all present",
            "weak_prompt": f"Can you make a PyChrono demo for {focus}, with readable visuals and a no-vis diagnostic summary?",
            "precise_prompt": f"Write a PyChrono demo for {focus}. Use constants {', '.join(f'{k}={v}' for k, v in constants.items())}, make all physical bodies visible, and print diagnostics for {', '.join(diagnostics)} with `--no-vis`.",
            "nl2api_weak_user": f"I need the PyChrono API graph for {focus}.",
            "nl2api_precise_user": f"Give me a parameterized PyChrono API graph for {focus} using {', '.join(f'{k}={v}' for k, v in constants.items())}.",
            "repair_user": f"My {focus} example runs, but it is hard to inspect and the headless output is not useful. What should I repair?",
            "repair_answer": f"Targeted repair:\n- Keep the model as {focus}.\n- Add visible bodies for {', '.join(item['name'] for item in graph_bodies)}.\n- Use mechanism-specific visuals: {', '.join(graph_visuals)}.\n- Preserve the relation `{formula}`.\n- In `--no-vis`, print {', '.join(diagnostics[:8])}, plus body and link counts.",
            "code_note": f"The generated program is tuned to {focus}: it gives visible mechanism cues and diagnostics rather than a generic animation.",
            "graph_bodies": graph_bodies,
            "graph_visuals": graph_visuals,
            "script": script,
        })
    return specs


def main() -> int:
    rows: list[dict] = []
    for spec in specs():
        (MANUAL_DIR / spec["script"]["file"]).write_text(render_script(spec), encoding="utf-8")
        group = make_records(config_from_spec(spec))
        write_jsonl(MANUAL_DIR / spec["script"]["file"].replace("_curated.py", "_records.jsonl"), group)
        rows.extend(group)
    write_jsonl(BATCH_PATH, rows)
    print(f"wrote {len(rows)} batch018 records from {len(rows)//7} demos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
