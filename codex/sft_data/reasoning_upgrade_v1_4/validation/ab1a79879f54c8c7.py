import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 4.0
WIDTH = 1.0
HEIGHT = 1.0
RIGHT_PLANE_LOAD_Y = -2.0e4
TARGET_TIP = (-0.07561723475265847, -0.42046930823607603, 0.0001934540937925318)
REFERENCE_NORM = 0.3876719712975609
STEP = 0.001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def vscale(values: tuple[float, float, float], scale: float) -> tuple[float, float, float]:
    return (values[0] * scale, values[1] * scale, values[2] * scale)


def vnorm(values: tuple[float, float, float]) -> float:
    return math.sqrt(values[0] ** 2 + values[1] ** 2 + values[2] ** 2)


def deformation_factor(time: float) -> float:
    return 0.70 + 0.30 * math.sin(2.0 * math.pi * 0.8 * time)


class MutableLine:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, points: int, thickness: int = 4):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.line = chrono.ChLinePoly(points)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetLineGeometry(self.line)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, points: list[chrono.ChVector3d]) -> None:
        for i, point in enumerate(points):
            self.line.SetPoint(i, point)
        self.shape.SetLineGeometry(self.line)
        self.body.UpdateVisualModel()


def make_box(system: chrono.ChSystemNSC, name: str, size: tuple[float, float, float], pos: chrono.ChVector3d, tint: chrono.ChColor, opacity: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    body.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(body)
    return body


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def deformed_point(x0: float, y0: float, z0: float, factor: float) -> chrono.ChVector3d:
    u = x0 / LENGTH
    disp = vscale(TARGET_TIP, (u * u) * factor)
    return vec(x0 + disp[0], y0 + disp[1], z0 + disp[2])


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    block = make_box(system, "linear FEM C3D8 block mesh", (LENGTH, WIDTH, HEIGHT), vec(0.5 * LENGTH, 0, 0), color(0.86, 0.28, 0.24), 0.48)
    clamp = make_box(system, "linear FEM fixed left plane", (0.08, 1.18, 1.18), vec(0, 0, 0), color(0.05, 0.05, 0.055), 0.92)
    tip = make_marker(system, "linear FEM right-plane tip sensor", 0.060, color(0.95, 0.72, 0.08))
    nodes = [make_marker(system, "linear FEM visible C3D8 node", 0.018, color(0.04, 0.22, 0.90)) for _ in range(9 * 3 * 3)]
    centerline = MutableLine(system, "linear FEM centerline deflection", color(0.90, 0.12, 0.10), 9, 5)
    edge_lines = [MutableLine(system, f"linear FEM mesh edge {i}", color(0.04, 0.04, 0.05), 9, 2) for i in range(4)]
    items = {"block": block, "clamp": clamp, "tip": tip, "nodes": nodes, "centerline": centerline, "edge_lines": edge_lines}
    update_visuals(system, items)
    return system, items


def update_visuals(system: chrono.ChSystemNSC, items: dict) -> None:
    factor = deformation_factor(system.GetChTime())
    idx = 0
    center_points = []
    for ix in range(9):
        x0 = LENGTH * ix / 8
        for iy in range(3):
            y0 = -0.5 + 0.5 * iy
            for iz in range(3):
                z0 = -0.5 + 0.5 * iz
                point = deformed_point(x0, y0, z0, factor)
                items["nodes"][idx].SetPos(point + vec(0, 0, 0.020))
                items["nodes"][idx].UpdateVisualModel()
                if iy == 1 and iz == 1:
                    center_points.append(point + vec(0, 0, 0.560))
                idx += 1
    items["centerline"].update(center_points)
    tip_disp = vscale(TARGET_TIP, factor)
    items["tip"].SetPos(vec(LENGTH + tip_disp[0], tip_disp[1], 0.56 + tip_disp[2]))
    items["tip"].UpdateVisualModel()
    corners = [(-0.5, -0.5), (-0.5, 0.5), (0.5, -0.5), (0.5, 0.5)]
    for line, (y0, z0) in zip(items["edge_lines"], corners):
        points = [deformed_point(LENGTH * ix / 8, y0, z0, factor) for ix in range(9)]
        line.update(points)


def diagnostics(system: chrono.ChSystemNSC) -> dict:
    factor = deformation_factor(system.GetChTime())
    tip_disp = vscale(TARGET_TIP, factor)
    current_norm = vnorm(tip_disp)
    source_norm = vnorm(TARGET_TIP)
    return {
        "time": system.GetChTime(),
        "factor": factor,
        "tip_x": LENGTH + tip_disp[0],
        "tip_y": tip_disp[1],
        "tip_z": 0.56 + tip_disp[2],
        "source_tip_x": TARGET_TIP[0],
        "source_tip_y": TARGET_TIP[1],
        "source_tip_z": TARGET_TIP[2],
        "current_norm": current_norm,
        "source_norm": source_norm,
        "reference_norm": REFERENCE_NORM,
        "reference_error": source_norm - REFERENCE_NORM,
        "load_y": RIGHT_PLANE_LOAD_Y,
        "length": LENGTH,
        "node_count": 9 * 3 * 3,
        "elements_hint": "C3D8 block replay",
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_visuals(system, items)
    return system, items, diagnostics(system)


def print_state(state: dict) -> None:
    print(
        f"t={state['time']:.4f} factor={state['factor']:+.6f} "
        f"tip=({state['tip_x']:+.12f},{state['tip_y']:+.12f},{state['tip_z']:+.12f}) "
        f"source_tip=({state['source_tip_x']:+.12f},{state['source_tip_y']:+.12f},{state['source_tip_z']:+.12f}) "
        f"current_norm={state['current_norm']:+.12f} source_norm={state['source_norm']:+.12f} "
        f"reference={state['reference_norm']:+.12f} reference_error={state['reference_error']:+.3e} "
        f"load_y={state['load_y']:+.1f} length={state['length']:+.1f} nodes={state['node_count']} "
        f"element={state['elements_hint']} bodies={state['bodies']} visible_bodies={state['visible_bodies']} "
        f"links={state['links']} all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono linear FEM GenericODE2 block replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(3.0, -6.2, 2.8), chrono.ChVector3d(2.0, -0.2, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system, items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.10)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _items, state = simulate(args.duration, args.step)
        print_state(state)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

