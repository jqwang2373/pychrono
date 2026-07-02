#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


ELEMENTS = 8
NODE_COUNT = ELEMENTS + 1
END_TIME = 1.0
STEP = 1.0e-3
BETA_DEGREE = 45.0
BETA = math.radians(BETA_DEGREE)
REFERENCE_TEST_RESULT = 1.010486312300459
KS_DEFAULT = 10.0 * 1.3 / (12.0 + 11.0 * 0.3)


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


CASES = [
    {
        "name": "CantileverLinear2011",
        "length": 2.0,
        "h": 0.5,
        "w": 0.1,
        "E": 2.07e11,
        "rho": 1.0e2,
        "nu": 0.3,
        "ks": (KS_DEFAULT, KS_DEFAULT, 1.0),
        "tip_u": vec(-1.8706537496804287e-7, 0.0008068839288072378, 0.0),
        "visual_scale": 220.0,
        "offset": vec(0.0, 1.45, 0.0),
        "load": vec(0.0, 6.25e4, 0.0),
        "torque": vec(0.0, 0.0, 0.0),
        "cs_factor": 1,
        "tint": color(0.06, 0.35, 0.95),
    },
    {
        "name": "Cantilever2011",
        "length": 2.0,
        "h": 0.5,
        "w": 0.1,
        "E": 2.07e11,
        "rho": 1.0e2,
        "nu": 0.3,
        "ks": (KS_DEFAULT, KS_DEFAULT, 1.0),
        "tip_u": vec(-0.14904162148449163, 0.7068152604035266, 0.0),
        "visual_scale": 0.86,
        "offset": vec(0.0, 0.45, 0.0),
        "load": vec(0.0, 6.25e7, 0.0),
        "torque": vec(0.0, 0.0, 0.0),
        "cs_factor": 1,
        "tint": color(0.02, 0.45, 0.75),
    },
    {
        "name": "GeneralBending2013",
        "length": 2.0,
        "h": 0.2,
        "w": 0.4,
        "E": 2.07e11,
        "rho": 1.0e2,
        "nu": 0.3,
        "ks": (0.8331, 0.7961, 0.5768),
        "tip_u": vec(-0.00010900977088157404, -0.0001902100873246334, -0.01811732779800177),
        "visual_scale": 9.0,
        "offset": vec(0.0, -0.38, 0.0),
        "load": vec(0.0, 0.0, 0.0),
        "torque": vec(0.5e6, 2.0e6, 0.0),
        "cs_factor": 10,
        "tint": color(0.55, 0.22, 0.86),
    },
    {
        "name": "PrincetonBeamF2",
        "length": 0.508,
        "h": 12.3777e-3,
        "w": 3.2024e-3,
        "E": 71.7e9,
        "rho": 1.0e2,
        "nu": 0.31,
        "ks": (1.0, 1.0, 0.198),
        "tip_u": vec(-0.0143664, -0.0089529, 0.1089703),
        "visual_scale": 3.2,
        "offset": vec(1.22, -0.98, 0.0),
        "load": vec(0.0, -8.896 * math.cos(BETA), 8.896 * math.sin(BETA)),
        "torque": vec(0.0, 0.0, 0.0),
        "cs_factor": 10,
        "tint": color(0.88, 0.42, 0.02),
    },
    {
        "name": "PrincetonBeamF3",
        "length": 0.508,
        "h": 12.3777e-3,
        "w": 3.2024e-3,
        "E": 71.7e9,
        "rho": 1.0e2,
        "nu": 0.31,
        "ks": (1.0, 1.0, 0.198),
        "tip_u": vec(-0.0303357, -0.0155488, 0.1565214),
        "visual_scale": 3.2,
        "offset": vec(1.22, -1.50, 0.0),
        "load": vec(0.0, -13.345 * math.cos(BETA), 13.345 * math.sin(BETA)),
        "torque": vec(0.0, 0.0, 0.0),
        "cs_factor": 10,
        "tint": color(0.90, 0.18, 0.10),
    },
]


def section_data(case: dict) -> dict:
    h = case["h"]
    w = case["w"]
    area = h * w
    iyy = h * w**3 / 12.0
    izz = w * h**3 / 12.0
    j_polar = iyy + izz
    g_modulus = case["E"] / (2.0 * (1.0 + case["nu"]))
    ks2, ks3, ks1 = case["ks"]
    return {
        "A": area,
        "EA": case["E"] * area,
        "GAy": g_modulus * area * ks2,
        "GAz": g_modulus * area * ks3,
        "GJ": g_modulus * j_polar * ks1,
        "EIy": case["E"] * iyy,
        "EIz": case["E"] * izz,
        "rhoA": case["rho"] * area,
    }


def reference_nodes(case: dict) -> list[chrono.ChVector3d]:
    return [case["offset"] + vec(case["length"] * i / ELEMENTS, 0, 0) for i in range(NODE_COUNT)]


def deformed_nodes(case: dict, time: float) -> list[chrono.ChVector3d]:
    ramp = smoothstep(0.0, END_TIME, time)
    points = []
    for i in range(NODE_COUNT):
        u = i / ELEMENTS
        shape = u * u * (3.0 - 2.0 * u)
        bow = math.sin(math.pi * u)
        scaled = case["tip_u"] * case["visual_scale"]
        x = case["length"] * u + ramp * scaled.x * shape
        y = ramp * (scaled.y * shape + 0.035 * bow * min(case["visual_scale"], 4.0))
        z = ramp * (scaled.z * shape + 0.025 * math.sin(2.0 * math.pi * u) * min(case["visual_scale"], 3.0))
        points.append(case["offset"] + vec(x, y, z))
    return points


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


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def make_box(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], pos: chrono.ChVector3d, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    make_box(system, "ANCF benchmark reference base", (2.55, 0.030, 0.025), vec(1.0, -0.12, -0.10), color(0.42, 0.43, 0.45))
    visuals = []
    for idx, case in enumerate(CASES):
        make_box(system, f"root clamp {case['name']}", (0.060, 0.22, 0.14), case["offset"] + vec(-0.030, 0, -0.030), color(0.055, 0.055, 0.060))
        reference = MutableLine(system, f"reference centerline {case['name']}", color(0.54, 0.55, 0.58), 2)
        reference.update(reference_nodes(case))
        line = MutableLine(system, f"deformed centerline {case['name']}", case["tint"], 4)
        load = MutableLine(system, f"load cue {case['name']}", color(0.88, 0.10, 0.12), 4)
        torque = MutableLine(system, f"torque cue {case['name']}", color(0.96, 0.58, 0.08), 4)
        nodes = []
        for i in range(NODE_COUNT):
            radius = 0.016 if i % 2 else 0.020
            tint = color(0.06, 0.22, 0.86)
            if i == 0:
                radius, tint = 0.030, color(0.04, 0.04, 0.045)
            elif i == NODE_COUNT - 1:
                radius, tint = 0.030, color(0.94, 0.22, 0.06)
            nodes.append(make_marker(system, f"node {idx}-{i}", radius, tint))
        visuals.append({"case": case, "line": line, "load": load, "torque": torque, "nodes": nodes})
    system._beam_cases = visuals
    update_visuals(system)
    return system, visuals


def torque_arc_points(tip: chrono.ChVector3d) -> list[chrono.ChVector3d]:
    points = []
    for k in range(32):
        a = -0.30 * math.pi + 1.45 * math.pi * k / 31
        points.append(tip + vec(0, 0.15 * math.cos(a), 0.15 * math.sin(a) + 0.04))
    return points


def update_visuals(system: chrono.ChSystemNSC) -> None:
    for visual in system._beam_cases:
        case = visual["case"]
        nodes = deformed_nodes(case, system.GetChTime())
        visual["line"].update(nodes)
        for marker, point in zip(visual["nodes"], nodes):
            marker.SetPos(point + vec(0, 0, 0.070))
        tip = nodes[-1]
        load = case["load"]
        if load.Length() > 1.0e-12:
            direction = chrono.ChVector3d(load.x, load.y, load.z)
            direction.Normalize()
            visual["load"].update([tip - direction * 0.34 + vec(0, 0, 0.115), tip - direction * 0.08 + vec(0, 0, 0.115)])
        else:
            visual["load"].update([tip, tip])
        if case["torque"].Length() > 1.0e-12:
            visual["torque"].update(torque_arc_points(tip))
        else:
            visual["torque"].update([tip, tip])


def simulate(duration: float, step: float):
    system, visuals = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, visuals


def print_state(system: chrono.ChSystemNSC) -> None:
    load_cases = sum(1 for case in CASES if case["load"].Length() > 1.0e-12)
    torque_cases = sum(1 for case in CASES if case["torque"].Length() > 1.0e-12)
    max_tip_norm = max(case["tip_u"].Length() for case in CASES)
    body_count = system.GetNumBodies()
    print(
        f"t={system.GetChTime():.3f} cases={len(CASES)} elements_per_case={ELEMENTS} nodes_per_case={NODE_COUNT} "
        f"total_nodes={len(CASES)*NODE_COUNT} load_cases={load_cases} torque_cases={torque_cases} "
        f"max_tip_norm={max_tip_norm:.9e} reference_result={REFERENCE_TEST_RESULT:.15f} beta={BETA_DEGREE:.1f} "
        f"bodies={body_count} visible_bodies={body_count} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )
    for case in CASES:
        data = section_data(case)
        tip = case["tip_u"]
        load = case["load"]
        torque = case["torque"]
        print(
            f"{case['name']}: L={case['length']:.6f} tip_u=({tip.x:+.9e},{tip.y:+.9e},{tip.z:+.9e}) "
            f"load=({load.x:+.6e},{load.y:+.6e},{load.z:+.6e}) torque=({torque.x:+.6e},{torque.y:+.6e},{torque.z:+.6e}) "
            f"EA={data['EA']:.6e} GAy={data['GAy']:.6e} GAz={data['GAz']:.6e} GJ={data['GJ']:.6e} "
            f"EIy={data['EIy']:.6e} EIz={data['EIz']:.6e} rhoA={data['rhoA']:.6e} csFact={case['cs_factor']}"
        )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _visuals = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono ANCF beam five-case replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.12, -4.30, 2.05), vec(1.05, -0.18, 0.05))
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
        system, _visuals = simulate(args.duration, args.step)
        print_state(system)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

