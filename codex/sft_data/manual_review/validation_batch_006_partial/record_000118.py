import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"
import pychrono.fea as fea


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


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_section():
    section = fea.ChBeamSectionCable()
    young_modulus = EA / SECTION_AREA
    section.SetArea(SECTION_AREA)
    section.SetYoungModulus(young_modulus)
    section.SetInertia(EI / young_modulus)
    section.SetDensity(RHO_A / SECTION_AREA)
    section.SetRayleighDamping(0.0)
    section.SetDrawCircularRadius(DRAW_RADIUS)
    return section


def add_mesh_visuals(mesh):
    beam_vis = chrono.ChVisualShapeFEA()
    beam_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_ELEM_BEAM_MZ)
    beam_vis.SetColormapRange(-2800.0, 2800.0)
    beam_vis.SetSmoothFaces(True)
    beam_vis.SetWireframe(False)
    mesh.AddVisualShapeFEA(beam_vis)

    node_vis = chrono.ChVisualShapeFEA()
    node_vis.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_DOT_POS)
    node_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    node_vis.SetSymbolsThickness(0.018)
    node_vis.SetSymbolsScale(0.028)
    node_vis.SetZbufferHide(False)
    mesh.AddVisualShapeFEA(node_vis)


def add_reference_visuals(system):
    anchor = chrono.ChBodyEasySphere(0.065, 1000.0, True, False)
    anchor.SetName("fixed ANCF cable root")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.GetVisualShape(0).SetColor(color(0.05, 0.09, 0.12))
    system.AddBody(anchor)

    reference = chrono.ChBody()
    reference.SetName("undeformed cable reference line")
    reference.SetFixed(True)
    reference.EnableCollision(False)
    line = chrono.ChVisualShapeSegment()
    line.SetThickness(2)
    line.SetColor(color(0.52, 0.56, 0.60))
    line.SetLineGeometry(chrono.ChLineSegment(vec(0.0, 0.0, -0.015), vec(LENGTH, 0.0, -0.015)))
    reference.AddVisualShape(line)
    system.AddBody(reference)

    gravity_arrow = chrono.ChBody()
    gravity_arrow.SetName("gravity direction marker")
    gravity_arrow.SetFixed(True)
    gravity_arrow.EnableCollision(False)
    arrow = chrono.ChVisualShapeSegment()
    arrow.SetThickness(5)
    arrow.SetColor(color(0.10, 0.35, 0.95))
    arrow.SetLineGeometry(chrono.ChLineSegment(vec(0.22, 0.10, 0.06), vec(0.22, -0.35, 0.06)))
    gravity_arrow.AddVisualShape(arrow)
    system.AddBody(gravity_arrow)
    return anchor


def make_solver(system):
    solver = chrono.ChSolverSparseQR()
    system.SetSolver(solver)
    solver.UseSparsityPatternLearner(True)
    solver.LockSparsityPattern(True)
    solver.SetVerbose(False)
    return solver


def build_system():
    system = chrono.ChSystemSMC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    mesh = fea.ChMesh()
    mesh.SetAutomaticGravity(True)

    builder = fea.ChBuilderCableANCF()
    builder.BuildBeam(mesh, make_section(), ELEMENTS, vec(0.0, 0.0, 0.0), vec(LENGTH, 0.0, 0.0))
    nodes = builder.GetLastBeamNodes()

    anchor = add_reference_visuals(system)
    root_pos = fea.ChLinkNodeFrame()
    root_pos.Initialize(nodes.front(), anchor)
    system.Add(root_pos)

    root_slope = fea.ChLinkNodeSlopeFrame()
    root_slope.Initialize(nodes.front(), anchor)
    root_slope.SetDirectionInAbsoluteCoords(vec(1.0, 0.0, 0.0))
    system.Add(root_slope)

    add_mesh_visuals(mesh)
    system.Add(mesh)
    make_solver(system)
    system.DoStaticNonlinear(20)

    end_node = nodes.back()
    end_pos = chrono.ChVector3d(end_node.GetPos())
    end_marker = chrono.ChBodyEasySphere(0.075, 1000.0, True, False)
    end_marker.SetName("static ANCF cable free-end marker")
    end_marker.SetFixed(True)
    end_marker.EnableCollision(False)
    end_marker.SetPos(end_pos)
    end_marker.GetVisualShape(0).SetColor(color(0.95, 0.24, 0.08))
    system.AddBody(end_marker)

    ux = end_pos.x - LENGTH
    result = {
        "node_count": len(nodes),
        "element_count": mesh.GetNumElements(),
        "end_pos": end_pos,
        "ux": ux,
        "uy": end_pos.y,
        "reference_error": ux - REFERENCE_UX,
        "tip_deflection": norm(end_pos - vec(LENGTH, 0.0, 0.0)),
        "section_area": SECTION_AREA,
        "young_modulus": EA / SECTION_AREA,
    }
    return system, result


def print_result(result):
    p = result["end_pos"]
    print(
        f"static_ancf_cable: nodes={result['node_count']} elements={result['element_count']} "
        f"end_pos=({p.x:+.12f},{p.y:+.12f},{p.z:+.12f}) "
        f"ux={result['ux']:+.12f} uy={result['uy']:+.12f} "
        f"tip_deflection={result['tip_deflection']:+.12f} reference_ux={REFERENCE_UX:+.12f} "
        f"reference_error={result['reference_error']:+.3e} area={result['section_area']:.4e} "
        f"young={result['young_modulus']:.4e}"
    )


def run_no_vis():
    _system, result = build_system()
    print_result(result)


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _result = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono static ANCF cable cantilever")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.00, -2.65, 0.95), vec(1.00, -0.62, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.10)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis()
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
