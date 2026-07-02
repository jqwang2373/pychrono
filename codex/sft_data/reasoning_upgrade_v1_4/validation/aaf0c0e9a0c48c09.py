import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea

STEP = 0.01
CHAIN_COUNT = 6
CABLE_DIAMETER = 0.015
CABLE_YOUNG = 0.01e9


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_section():
    section = fea.ChBeamSectionCable()
    section.SetDiameter(CABLE_DIAMETER)
    section.SetYoungModulus(CABLE_YOUNG)
    section.SetRayleighDamping(0.0)
    return section


def build_system(chain_count=CHAIN_COUNT):
    system = chrono.ChSystemSMC()
    mesh = fea.ChMesh()
    system.Add(mesh)

    section = make_section()
    truss = chrono.ChBody()
    truss.SetFixed(True)
    truss.SetName("fixed support for Model3 cable chains")
    truss.AddVisualShape(chrono.ChVisualShapeBox(0.05, 0.05, chain_count * 0.12), chrono.ChFramed(vec(0, 0, -0.25), chrono.QUNIT))
    system.Add(truss)

    chain_data = []
    keepalive = [section]
    for j in range(chain_count):
        builder_left = fea.ChBuilderCableANCF()
        builder_left.BuildBeam(mesh, section, 1 + j, vec(0, 0, -0.1 * j), vec(0.1 + 0.1 * j, 0, -0.1 * j))
        left_nodes = builder_left.GetLastBeamNodes()
        root = left_nodes[0]
        body_a_node = left_nodes[-1]
        body_a_node.SetForce(vec(0, -0.2, 0))

        root_hinge = fea.ChLinkNodeFrame()
        root_hinge.Initialize(root, truss)
        root_hinge.AddVisualShape(chrono.ChVisualShapeSphere(0.02))
        system.Add(root_hinge)

        body_a = chrono.ChBodyEasyBox(0.2, 0.04, 0.04, 1000.0, True, False)
        body_a.SetName(f"intermediate cable body {j}")
        body_a.SetPos(body_a_node.GetPos() + vec(0.1, 0, 0))
        body_a.GetVisualShape(0).SetColor(color(0.85, 0.35, 0.10))
        system.Add(body_a)

        link_a_pos = fea.ChLinkNodeFrame()
        link_a_pos.Initialize(body_a_node, body_a)
        system.Add(link_a_pos)

        link_a_slope = fea.ChLinkNodeSlopeFrame()
        link_a_slope.Initialize(body_a_node, body_a)
        link_a_slope.SetDirectionInAbsoluteCoords(vec(1, 0, 0))
        system.Add(link_a_slope)

        builder_right = fea.ChBuilderCableANCF()
        builder_right.BuildBeam(
            mesh,
            section,
            1 + (chain_count - j),
            vec(body_a.GetPos().x + 0.1, 0, -0.1 * j),
            vec(body_a.GetPos().x + 0.1 + 0.1 * (chain_count - j), 0, -0.1 * j),
        )
        right_nodes = builder_right.GetLastBeamNodes()
        body_b_node = right_nodes[-1]

        link_body_to_right_pos = fea.ChLinkNodeFrame()
        link_body_to_right_pos.Initialize(right_nodes[0], body_a)
        system.Add(link_body_to_right_pos)

        link_body_to_right_slope = fea.ChLinkNodeSlopeFrame()
        link_body_to_right_slope.Initialize(right_nodes[0], body_a)
        link_body_to_right_slope.SetDirectionInAbsoluteCoords(vec(1, 0, 0))
        system.Add(link_body_to_right_slope)

        body_b = chrono.ChBodyEasyBox(0.2, 0.04, 0.04, 1000.0, True, False)
        body_b.SetName(f"end cable body {j}")
        body_b.SetPos(body_b_node.GetPos() + vec(0.1, 0, 0))
        body_b.GetVisualShape(0).SetColor(color(0.20, 0.42, 0.85))
        system.Add(body_b)

        link_b_pos = fea.ChLinkNodeFrame()
        link_b_pos.Initialize(body_b_node, body_b)
        system.Add(link_b_pos)

        link_b_slope = fea.ChLinkNodeSlopeFrame()
        link_b_slope.Initialize(body_b_node, body_b)
        link_b_slope.SetDirectionInAbsoluteCoords(vec(1, 0, 0))
        system.Add(link_b_slope)

        chain_data.append(
            {
                "index": j,
                "root": root,
                "body_a_node": body_a_node,
                "body_b_node": body_b_node,
                "body_a": body_a,
                "body_b": body_b,
                "left_elements": 1 + j,
                "right_elements": 1 + (chain_count - j),
            }
        )
        keepalive.extend([builder_left, builder_right, left_nodes, right_nodes])

    mesh.SetAutomaticGravity(False)
    cable_vis = chrono.ChVisualShapeFEA()
    cable_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_ELEM_BEAM_MZ)
    cable_vis.SetColormapRange(-0.4, 0.4)
    cable_vis.SetSmoothFaces(True)
    mesh.AddVisualShapeFEA(cable_vis)

    dot_vis = chrono.ChVisualShapeFEA()
    dot_vis.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_DOT_POS)
    dot_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    dot_vis.SetSymbolsThickness(0.006)
    dot_vis.SetSymbolsScale(0.01)
    dot_vis.SetZbufferHide(False)
    mesh.AddVisualShapeFEA(dot_vis)

    solver = chrono.ChSolverSparseQR()
    system.SetSolver(solver)
    solver.UseSparsityPatternLearner(True)
    solver.LockSparsityPattern(True)
    solver.SetVerbose(False)

    stepper = chrono.ChTimestepperEulerImplicitLinearized(system)
    system.SetTimestepper(stepper)

    return system, {"mesh": mesh, "chains": chain_data, "truss": truss, "keepalive": keepalive}


def run_no_vis(duration, step, chain_count):
    system, items = build_system(chain_count)
    max_end_body_y = max(chain["body_b"].GetPos().y for chain in items["chains"])
    min_root_gap = 1.0e9
    max_tip_gap = 0.0

    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        for chain in items["chains"]:
            body_a_anchor = chain["body_a"].TransformPointLocalToParent(vec(-0.1, 0, 0))
            body_b_anchor = chain["body_b"].TransformPointLocalToParent(vec(-0.1, 0, 0))
            min_root_gap = min(min_root_gap, norm(chain["root"].GetPos() - vec(0, 0, -0.1 * chain["index"])))
            max_tip_gap = max(max_tip_gap, norm(chain["body_a_node"].GetPos() - body_a_anchor), norm(chain["body_b_node"].GetPos() - body_b_anchor))
            max_end_body_y = max(max_end_body_y, chain["body_b"].GetPos().y)

    last = items["chains"][-1]
    pos = last["body_b"].GetPos()
    total_left = sum(chain["left_elements"] for chain in items["chains"])
    total_right = sum(chain["right_elements"] for chain in items["chains"])
    print(
        f"t={system.GetChTime():.4f} chains={len(items['chains'])} nodes={items['mesh'].GetNumNodes()} elements={items['mesh'].GetNumElements()} "
        f"left_elements={total_left} right_elements={total_right} end_body_last=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"max_end_body_y={max_end_body_y:+.6f} min_root_gap={min_root_gap:+.3e} max_node_body_gap={max_tip_gap:+.3e} "
        f"diameter={CABLE_DIAMETER:.3f} young={CABLE_YOUNG:.3e} solver=SparseQR"
    )


def run_visual(duration, step, chain_count):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system(chain_count)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono FEA cable Model3 multichain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 0.6, -1), vec(0.5, 0, -0.25))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--chains", type=int, default=CHAIN_COUNT)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.chains)
    else:
        run_visual(args.duration, args.step, args.chains)


if __name__ == "__main__":
    main()
