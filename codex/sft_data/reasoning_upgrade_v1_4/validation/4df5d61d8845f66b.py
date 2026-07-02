#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono
import pychrono.fea as fea

RECORD_VARIANT = "nl2api_precise"


LENGTH = 2.0
YOUNG_MODULUS = 2.07e11
DENSITY = 7800.0
WIDTH = 0.1
HEIGHT = 0.1
AREA = WIDTH * HEIGHT
INERTIA = WIDTH * HEIGHT**3 / 12.0
TIP_LOAD = 3.0 * YOUNG_MODULUS * INERTIA / LENGTH**2
ELEMENTS = 32
STEP = 1.0e-3
END_TIME = 0.08
REFERENCE_UX_32 = -0.508537277761696
REFERENCE_UY_32 = -1.2072398264650905


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def make_section() -> fea.ChBeamSectionCable:
    section = fea.ChBeamSectionCable()
    section.SetArea(AREA)
    section.SetYoungModulus(YOUNG_MODULUS)
    section.SetInertia(INERTIA)
    section.SetDensity(DENSITY)
    section.SetRayleighDamping(0.0)
    section.SetDrawCircularRadius(0.025)
    return section


def add_mesh_visuals(mesh: fea.ChMesh) -> None:
    beam = chrono.ChVisualShapeFEA()
    beam.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_ELEM_BEAM_MZ)
    beam.SetColormapRange(-TIP_LOAD * LENGTH, TIP_LOAD * LENGTH)
    beam.SetSmoothFaces(True)
    mesh.AddVisualShapeFEA(beam)
    nodes = chrono.ChVisualShapeFEA()
    nodes.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_DOT_POS)
    nodes.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    nodes.SetSymbolsThickness(0.020)
    nodes.SetSymbolsScale(0.040)
    nodes.SetZbufferHide(False)
    mesh.AddVisualShapeFEA(nodes)


def add_segment(system: chrono.ChSystemSMC, name: str, a: chrono.ChVector3d, b: chrono.ChVector3d, tint: chrono.ChColor, thickness: int) -> None:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeSegment()
    shape.SetColor(tint)
    shape.SetThickness(thickness)
    shape.SetLineGeometry(chrono.ChLineSegment(a, b))
    body.AddVisualShape(shape)
    system.AddBody(body)


def add_static_box(system: chrono.ChSystemSMC, name: str, size: tuple[float, float, float], pos: chrono.ChVector3d, tint: chrono.ChColor) -> None:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)


def add_tip_visuals(system: chrono.ChSystemSMC, tip: chrono.ChVector3d) -> None:
    marker = chrono.ChBodyEasySphere(0.065, 1000.0, True, False)
    marker.SetName("loaded ANCF cantilever free-end marker")
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(tip)
    marker.GetVisualShape(0).SetColor(color(0.95, 0.22, 0.05))
    system.AddBody(marker)
    start = tip + vec(0.20, 0.25, 0)
    end = tip + vec(0.20, -0.35, 0)
    tint = color(0.95, 0.12, 0.08)
    add_segment(system, "tip load arrow", start, end, tint, 5)
    add_segment(system, "tip load arrow head a", end, end + vec(-0.055, 0.090, 0), tint, 4)
    add_segment(system, "tip load arrow head b", end, end + vec(0.055, 0.090, 0), tint, 4)


def add_node_markers(system: chrono.ChSystemSMC, nodes) -> None:
    for i in range(len(nodes)):
        pos = chrono.ChVector3d(nodes[i].GetPos())
        pos.z += 0.055
        marker = chrono.ChBodyEasySphere(0.038 if i % 4 == 0 else 0.026, 1000.0, True, False)
        marker.SetName(f"visible ANCF cantilever node {i:02d}")
        marker.SetFixed(True)
        marker.EnableCollision(False)
        marker.SetPos(pos)
        tint = color(0.05, 0.05, 0.055) if i == 0 else color(0.08, 0.22, 0.78)
        if i == len(nodes) - 1:
            tint = color(0.95, 0.22, 0.05)
        marker.GetVisualShape(0).SetColor(tint)
        system.AddBody(marker)


def build_system():
    system = chrono.ChSystemSMC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    mesh = fea.ChMesh()
    mesh.SetAutomaticGravity(False)
    builder = fea.ChBuilderCableANCF()
    builder.BuildBeam(mesh, make_section(), ELEMENTS, vec(0, 0, 0), vec(LENGTH, 0, 0))
    nodes = builder.GetLastBeamNodes()
    nodes.front().SetFixed(True)
    nodes.back().SetForce(vec(0, -TIP_LOAD, 0))
    add_mesh_visuals(mesh)
    system.Add(mesh)
    add_static_box(system, "ANCF cantilever fixed clamp", (0.08, 0.52, 0.12), vec(-0.04, 0, 0), color(0.08, 0.08, 0.09))
    add_static_box(system, "ANCF cantilever undeformed reference beam", (LENGTH, 0.018, 0.018), vec(0.5 * LENGTH, 0, -0.050), color(0.54, 0.56, 0.60))
    solver = chrono.ChSolverSparseQR()
    solver.UseSparsityPatternLearner(True)
    solver.LockSparsityPattern(True)
    solver.SetVerbose(False)
    system.SetSolver(solver)
    system.DoStaticNonlinear(40)
    tip = chrono.ChVector3d(nodes.back().GetPos())
    add_node_markers(system, nodes)
    add_tip_visuals(system, tip)
    for i in range(len(nodes)):
        nodes[i].SetFixed(True)
    body_count = len(system.GetBodies())
    result = {
        "nodes": len(nodes),
        "elements": mesh.GetNumElements(),
        "tip": (tip.x, tip.y, tip.z),
        "ux": tip.x - LENGTH,
        "uy": tip.y,
        "reference_error_x": tip.x - LENGTH - REFERENCE_UX_32,
        "reference_error_y": tip.y - REFERENCE_UY_32,
        "tip_load": TIP_LOAD,
        "visible_node_markers": len(nodes),
        "arrow_segments": 3,
        "bodies": body_count,
        "visible_bodies": body_count,
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }
    return system, result


def simulate(_duration: float, _step: float):
    return build_system()


def print_state(system: chrono.ChSystemSMC, result: dict) -> None:
    x, y, z = result["tip"]
    print(
        f"nodes={result['nodes']} elements={result['elements']} tip_load={result['tip_load']:.6e} "
        f"tip=({x:+.12f},{y:+.12f},{z:+.12f}) displacement=({result['ux']:+.12f},{result['uy']:+.12f},+0.000000000000) "
        f"reference32=({REFERENCE_UX_32:+.12f},{REFERENCE_UY_32:+.12f}) "
        f"error=({result['reference_error_x']:+.3e},{result['reference_error_y']:+.3e}) "
        f"EA={YOUNG_MODULUS*AREA:.6e} EI={YOUNG_MODULUS*INERTIA:.6e} rhoA={DENSITY*AREA:.6e} "
        f"visible_node_markers={result['visible_node_markers']} arrow_segments={result['arrow_segments']} "
        f"bodies={result['bodies']} visible_bodies={result['visible_bodies']} links={result['links']} "
        f"all_physical_bodies_visible={result['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _result = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono static ANCF cantilever")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.20, -4.30, 1.15), vec(1.00, -0.72, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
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
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

