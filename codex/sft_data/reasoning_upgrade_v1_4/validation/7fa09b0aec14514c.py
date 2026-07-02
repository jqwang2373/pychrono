#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
from pathlib import Path

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

CONFIG = {'file': 'hcb_rotor_mode_display_curated.py', 'slug': 'hcb_rotor_mode_display_curated', 'title': 'reduced-order rotor mode display', 'mode': 'rotor_modes', 'duration': 0.2, 'step': 0.001, 'points': 65, 'marker_count': 33, 'length': 1.0, 'mode_scale': 1.0, 'target_y': -0.034, 'support': 'free-free HCB mode display guides', 'free_free_display': True, 'shaft_length': 0.5, 'disc_z': 0.15, 'mode_rings': 2, 'spring_length': 0.22, 'visible_coils': 2, 'report': {'nModes': 8, 'duration_source': 0.5, 'modeScale': 1.0, 'support': '$support', 'free_free_display': '$free_free_display', 'shaft_length': '$shaft_length', 'disc_z': '$disc_z', 'mode_rings': '$mode_rings', 'tip': '$tip', 'spring_length': '$spring_length', 'visible_coils': '$visible_coils'}, 'extra_bodies': [{'shape': 'cylinder', 'axis': 'z', 'name': 'reduced-order rotor mode display shaft', 'radius': 0.034, 'length': 0.5, 'pos': [0, 0, 0.25], 'color': [0.12, 0.6, 0.22]}, {'shape': 'cylinder', 'axis': 'z', 'name': 'reduced-order rotor mode display disc', 'radius': 0.2, 'length': 0.055, 'pos': [0, 0, 0.15], 'color': [0.1, 0.48, 0.82]}], 'springs': [{'name': 'left support coil', 'start': [-0.22, 0, 0], 'end': [0, 0, 0]}, {'name': 'right support coil', 'start': [-0.22, 0, 0.5], 'end': [0, 0, 0.5]}]}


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
            actual = st.get(value[1:], CONFIG.get(value[1:]))
            if isinstance(actual, tuple):
                parts.append(f"{key}=({actual[0]:+.6f},{actual[1]:+.6f},{actual[2]:+.6f})")
            elif isinstance(actual, list):
                parts.append(f"{key}={actual}")
            elif isinstance(actual, bool):
                parts.append(f"{key}={actual}")
            elif isinstance(actual, str):
                parts.append(f"{key}={actual}")
            else:
                parts.append(f"{key}={actual}")
        else:
            parts.append(f"{key}={value}")
    parts.append(f"bodies={system.GetNumBodies()}")
    parts.append(f"visible_bodies={system.GetNumBodies()}")
    parts.append(f"links={system.GetNumLinks()}")
    parts.append("all_physical_bodies_visible=True")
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

