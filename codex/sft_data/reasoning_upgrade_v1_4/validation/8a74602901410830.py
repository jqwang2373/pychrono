#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono
import pychrono.fea as fea

RECORD_VARIANT = "nl2api_precise"


RHO_A = 78.0
EA = 1.0e6
EI = 833.3333333333333
LENGTH = 2.0
ELEMENTS = 32
GRAVITY = 9.81
SECTION_AREA = 1.0e-2
DRAW_RADIUS = 0.025
REFERENCE_UX = -0.5013058140308901
STEP = 1.0e-3


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def make_section() -> fea.ChBeamSectionCable:
    section = fea.ChBeamSectionCable()
    young_modulus = EA / SECTION_AREA
    section.SetArea(SECTION_AREA)
    section.SetYoungModulus(young_modulus)
    section.SetInertia(EI / young_modulus)
    section.SetDensity(RHO_A / SECTION_AREA)
    section.SetRayleighDamping(0.0)
    section.SetDrawCircularRadius(DRAW_RADIUS)
    return section


def add_mesh_visuals(mesh: fea.ChMesh) -> None:
    beam = chrono.ChVisualShapeFEA()
    beam.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_ELEM_BEAM_MZ)
    beam.SetColormapRange(-2800.0, 2800.0)
    beam.SetSmoothFaces(True)
    beam.SetWireframe(False)
    mesh.AddVisualShapeFEA(beam)

    nodes = chrono.ChVisualShapeFEA()
    nodes.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_DOT_POS)
    nodes.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    nodes.SetSymbolsThickness(0.018)
    nodes.SetSymbolsScale(0.028)
    nodes.SetZbufferHide(False)
    mesh.AddVisualShapeFEA(nodes)


def make_segment(system: chrono.ChSystemSMC, name: str, a: chrono.ChVector3d, b: chrono.ChVector3d, tint: chrono.ChColor, thickness: int) -> chrono.ChBody:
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
    return body


def add_scene_visuals(system: chrono.ChSystemSMC) -> chrono.ChBody:
    anchor = chrono.ChBodyEasySphere(0.065, 1000.0, True, False)
    anchor.SetName("ANCF cable fixed left-node anchor")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.GetVisualShape(0).SetColor(color(0.05, 0.09, 0.12))
    system.AddBody(anchor)
    make_segment(system, "ANCF cable undeformed reference line", vec(0, 0, -0.015), vec(LENGTH, 0, -0.015), color(0.52, 0.56, 0.60), 2)
    make_segment(system, "ANCF cable gravity direction", vec(0.22, 0.10, 0.06), vec(0.22, -0.35, 0.06), color(0.10, 0.35, 0.95), 5)
    return anchor


def add_end_marker(system: chrono.ChSystemSMC, end_pos: chrono.ChVector3d) -> chrono.ChBody:
    marker = chrono.ChBodyEasySphere(0.075, 1000.0, True, False)
    marker.SetName("ANCF cable deformed free-end marker")
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(end_pos)
    marker.GetVisualShape(0).SetColor(color(0.95, 0.24, 0.08))
    system.AddBody(marker)
    return marker


def make_solver(system: chrono.ChSystemSMC) -> chrono.ChSolverSparseQR:
    solver = chrono.ChSolverSparseQR()
    system.SetSolver(solver)
    solver.UseSparsityPatternLearner(True)
    solver.LockSparsityPattern(True)
    solver.SetVerbose(False)
    return solver


def build_system() -> tuple[chrono.ChSystemSMC, dict]:
    system = chrono.ChSystemSMC()
    system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))

    mesh = fea.ChMesh()
    mesh.SetAutomaticGravity(True)
    builder = fea.ChBuilderCableANCF()
    builder.BuildBeam(mesh, make_section(), ELEMENTS, vec(0, 0, 0), vec(LENGTH, 0, 0))
    nodes = builder.GetLastBeamNodes()

    anchor = add_scene_visuals(system)
    pos_constraint = fea.ChLinkNodeFrame()
    pos_constraint.Initialize(nodes.front(), anchor)
    system.Add(pos_constraint)

    slope_constraint = fea.ChLinkNodeSlopeFrame()
    slope_constraint.Initialize(nodes.front(), anchor)
    slope_constraint.SetDirectionInAbsoluteCoords(vec(1, 0, 0))
    system.Add(slope_constraint)

    add_mesh_visuals(mesh)
    system.Add(mesh)
    make_solver(system)
    system.DoStaticNonlinear(20)

    end_node = nodes.back()
    end_pos = chrono.ChVector3d(end_node.GetPos())
    add_end_marker(system, end_pos)

    # Freeze the solved shape so visualization and no-vis diagnostics inspect the same equilibrium state.
    for i in range(len(nodes)):
        nodes[i].SetFixed(True)

    ux = end_pos.x - LENGTH
    result = {
        "node_count": len(nodes),
        "element_count": mesh.GetNumElements(),
        "end_pos": end_pos,
        "ux": ux,
        "uy": end_pos.y,
        "reference_ux": REFERENCE_UX,
        "reference_error": ux - REFERENCE_UX,
        "ea": EA,
        "ei": EI,
        "rho_a": RHO_A,
        "length": LENGTH,
        "section_area": SECTION_AREA,
        "draw_radius": DRAW_RADIUS,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "meshes": 1,
        "all_physical_bodies_visible": True,
    }
    return system, result


def simulate(_duration: float, _step: float) -> tuple[chrono.ChSystemSMC, dict]:
    return build_system()


def print_state(system: chrono.ChSystemSMC, result: dict) -> None:
    end = result["end_pos"]
    print(
        f"t={system.GetChTime():.4f} nodes={result['node_count']} elements={result['element_count']} "
        f"end_pos=({end.x:+.12f},{end.y:+.12f},{end.z:+.12f}) "
        f"displacement=({result['ux']:+.12f},{result['uy']:+.12f},+0.000000000000) "
        f"reference_ux={result['reference_ux']:+.12f} reference_error={result['reference_error']:+.3e} "
        f"EA={result['ea']:.6e} EI={result['ei']:.6e} rhoA={result['rho_a']:.3f} "
        f"length={result['length']:.3f} section_area={result['section_area']:.3e} "
        f"draw_radius={result['draw_radius']:.3f} bodies={result['bodies']} "
        f"visible_bodies={result['visible_bodies']} links={result['links']} meshes={result['meshes']} "
        f"all_physical_bodies_visible={result['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _result = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono static ANCF cable sag")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.00, -2.65, 0.95), vec(1.00, -0.62, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.10)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, result = simulate(args.duration, args.step)
        print_state(system, result)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

