import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea

STEP = 1.0e-3
CABLE_LENGTH = 0.10
CABLE_DIAMETER = 0.015
END_FORCE = chrono.ChVector3d(0.0, 3.0, 0.0)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def build_system():
    system = chrono.ChSystemSMC()
    mesh = fea.ChMesh()
    system.Add(mesh)

    section = fea.ChBeamSectionCable()
    section.SetDiameter(CABLE_DIAMETER)
    section.SetYoungModulus(0.01e9)
    section.SetRayleighDamping(0.0)

    node_a = fea.ChNodeFEAxyzD(vec(0, 0, -0.2), vec(1, 0, 0))
    node_b = fea.ChNodeFEAxyzD(vec(CABLE_LENGTH, 0, -0.2), vec(1, 0, 0))
    node_a.SetFixed(True)
    node_b.SetForce(END_FORCE)
    mesh.AddNode(node_a)
    mesh.AddNode(node_b)

    element = fea.ChElementCableANCF()
    element.SetNodes(node_a, node_b)
    element.SetSection(section)
    mesh.AddElement(element)

    end_body = chrono.ChBodyEasyBox(0.10, 0.02, 0.02, 1000.0, True, False)
    end_body.SetName("rigid body attached to ANCF cable tip")
    end_body.SetPos(node_b.GetPos() + vec(0.05, 0, 0))
    end_body.GetVisualShape(0).SetColor(color(0.85, 0.32, 0.08))
    system.Add(end_body)

    pos_link = fea.ChLinkNodeFrame()
    pos_link.SetName("tip node to rigid body position link")
    pos_link.Initialize(node_b, end_body)
    system.Add(pos_link)

    slope_link = fea.ChLinkNodeSlopeFrame()
    slope_link.SetName("tip node slope to rigid body link")
    slope_link.Initialize(node_b, end_body)
    slope_link.SetDirectionInAbsoluteCoords(vec(1, 0, 0))
    system.Add(slope_link)

    cable_vis = chrono.ChVisualShapeFEA()
    cable_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_ELEM_BEAM_MY)
    cable_vis.SetColormapRange(-0.05, 0.05)
    cable_vis.SetSmoothFaces(True)
    mesh.AddVisualShapeFEA(cable_vis)

    glyph_vis = chrono.ChVisualShapeFEA()
    glyph_vis.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_DOT_POS)
    glyph_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    glyph_vis.SetSymbolsThickness(0.008)
    mesh.AddVisualShapeFEA(glyph_vis)

    solver = chrono.ChSolverMINRES()
    system.SetSolver(solver)
    solver.SetMaxIterations(120)
    solver.SetTolerance(1e-12)
    solver.EnableDiagonalPreconditioner(True)

    return system, {"mesh": mesh, "node_a": node_a, "node_b": node_b, "body": end_body, "pos_link": pos_link, "slope_link": slope_link}


def run_no_vis(duration, step):
    system, items = build_system()
    max_tip_y = items["node_b"].GetPos().y
    max_gap = 0.0
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        tip = items["node_b"].GetPos()
        body_anchor = items["body"].TransformPointLocalToParent(vec(-0.05, 0, 0))
        max_tip_y = max(max_tip_y, tip.y)
        max_gap = max(max_gap, norm(tip - body_anchor))

    tip = items["node_b"].GetPos()
    root = items["node_a"].GetPos()
    body_anchor = items["body"].TransformPointLocalToParent(vec(-0.05, 0, 0))
    print(
        f"t={system.GetChTime():.4f} nodes={items['mesh'].GetNumNodes()} elements={items['mesh'].GetNumElements()} "
        f"tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f}) root=({root.x:+.6f},{root.y:+.6f},{root.z:+.6f}) "
        f"body_pos=({items['body'].GetPos().x:+.6f},{items['body'].GetPos().y:+.6f},{items['body'].GetPos().z:+.6f}) "
        f"tip_body_gap={norm(tip - body_anchor):+.3e} max_gap={max_gap:+.3e} max_tip_y={max_tip_y:+.6f} "
        f"end_force=({END_FORCE.x:+.1f},{END_FORCE.y:+.1f},{END_FORCE.z:+.1f}) cable_length={norm(tip - root):+.6f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono FEA ANCF cable with tip body")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.18, 0.08, -0.45), vec(0.06, 0, -0.2))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
