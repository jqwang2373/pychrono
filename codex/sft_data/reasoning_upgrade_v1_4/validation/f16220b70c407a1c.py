import argparse
import math

import pychrono.core as chrono
import pychrono.fea as fea

RECORD_VARIANT = "api_graph_sketch"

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


def young_modulus():
    return EA / SECTION_AREA


def section_inertia():
    return EI / young_modulus()


def material_density():
    return RHO_A / SECTION_AREA


def make_section():
    section = fea.ChBeamSectionCable()
    section.SetArea(SECTION_AREA)
    section.SetYoungModulus(young_modulus())
    section.SetInertia(section_inertia())
    section.SetDensity(material_density())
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


def make_segment_body(system, name, a, b, tint, thickness):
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


def add_reference_visuals(system):
    anchor = chrono.ChBodyEasySphere(0.065, 1000.0, True, False)
    anchor.SetName("static ANCF cable fixed root")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.GetVisualShape(0).SetColor(color(0.05, 0.09, 0.12))
    system.AddBody(anchor)

    make_segment_body(
        system,
        "static ANCF cable undeformed reference line",
        vec(0.0, 0.0, -0.015),
        vec(LENGTH, 0.0, -0.015),
        color(0.52, 0.56, 0.60),
        2,
    )
    make_segment_body(
        system,
        "static ANCF cable gravity direction marker",
        vec(0.22, 0.10, 0.06),
        vec(0.22, -0.35, 0.06),
        color(0.10, 0.35, 0.95),
        5,
    )
    return anchor


def add_end_marker(system, end_pos):
    marker = chrono.ChBodyEasySphere(0.075, 1000.0, True, False)
    marker.SetName("static ANCF cable deformed free-end marker")
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(end_pos)
    marker.GetVisualShape(0).SetColor(color(0.95, 0.24, 0.08))
    system.AddBody(marker)
    return marker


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
    add_end_marker(system, end_pos)

    for i in range(len(nodes)):
        nodes[i].SetFixed(True)

    ux = end_pos.x - LENGTH
    result = {
        "node_count": len(nodes),
        "element_count": mesh.GetNumElements(),
        "end_pos": end_pos,
        "ux": ux,
        "uy": end_pos.y,
        "tip_deflection": norm(end_pos - vec(LENGTH, 0.0, 0.0)),
        "reference_ux": REFERENCE_UX,
        "reference_error": ux - REFERENCE_UX,
        "section_area": SECTION_AREA,
        "young_modulus": young_modulus(),
        "section_inertia": section_inertia(),
        "density": material_density(),
        "EA": EA,
        "EI": EI,
        "rhoA": RHO_A,
        "constraints": 2,
        "mesh_visuals": 2,
        "visible_bodies": system.GetNumBodies(),
    }
    return system, result


def simulate(_duration, _step):
    return build_system()


def print_state(system, result):
    p = result["end_pos"]
    print(
        f"static_ancf_cable: nodes={result['node_count']} elements={result['element_count']} "
        f"end_pos=({p.x:+.12f},{p.y:+.12f},{p.z:+.12f}) ux={result['ux']:+.12f} "
        f"uy={result['uy']:+.12f} tip_deflection={result['tip_deflection']:+.12f} "
        f"reference_ux={result['reference_ux']:+.12f} reference_error={result['reference_error']:+.3e} "
        f"area={result['section_area']:.4e} young={result['young_modulus']:.4e} "
        f"inertia={result['section_inertia']:.4e} density={result['density']:.4e} "
        f"EA={result['EA']:.4e} EI={result['EI']:.4e} rhoA={result['rhoA']:.4e} "
        f"gravity=(+0.000,-9.810,+0.000) automatic_gravity=True "
        f"constraints={result['constraints']} mesh_visuals={result['mesh_visuals']} "
        f"visible_bodies={result['visible_bodies']} all_created_bodies_visible=True"
    )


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
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
