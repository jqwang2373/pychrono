import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea

STEP = 1.0e-3
BEAM_LENGTH = 0.10
FORCE_NODE2 = chrono.ChVector3d(4.0, 2.0, 0.0)
TORQUE_NODE3 = chrono.ChVector3d(0.0, -0.04, 0.0)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def build_system():
    system = chrono.ChSystemSMC()
    mesh = fea.ChMesh()

    section = fea.ChBeamSectionEulerAdvanced()
    section.SetAsRectangularSection(0.012, 0.025)
    section.SetYoungModulus(0.01e9)
    section.SetShearModulus(0.01e9 * 0.3)
    section.SetRayleighDamping(0.0)

    node1 = fea.ChNodeFEAxyzrot(chrono.ChFramed(vec(0, 0, 0)))
    node2 = fea.ChNodeFEAxyzrot(chrono.ChFramed(vec(BEAM_LENGTH, 0, 0)))
    node3 = fea.ChNodeFEAxyzrot(chrono.ChFramed(vec(2 * BEAM_LENGTH, 0, 0)))
    for node in (node1, node2, node3):
        mesh.AddNode(node)

    elem1 = fea.ChElementBeamEuler()
    elem1.SetNodes(node1, node2)
    elem1.SetSection(section)
    mesh.AddElement(elem1)

    elem2 = fea.ChElementBeamEuler()
    elem2.SetNodes(node2, node3)
    elem2.SetSection(section)
    mesh.AddElement(elem2)

    node2.SetForce(FORCE_NODE2)
    node3.SetTorque(TORQUE_NODE3)
    mesh.SetAutomaticGravity(False)
    system.Add(mesh)

    truss = chrono.ChBody()
    truss.SetFixed(True)
    system.Add(truss)

    fixed_tip = chrono.ChLinkMateGeneric()
    fixed_tip.SetName("fully fixed beam end")
    fixed_tip.Initialize(node3, truss, False, node3.Frame(), node3.Frame())
    fixed_tip.SetConstrainedCoords(True, True, True, True, True, True)
    system.Add(fixed_tip)

    sliding_root = chrono.ChLinkMateGeneric()
    sliding_root.SetName("root y-z support")
    sliding_root.Initialize(node1, truss, False, node1.Frame(), node1.Frame())
    sliding_root.SetConstrainedCoords(False, True, True, False, False, False)
    system.Add(sliding_root)

    beam_vis = chrono.ChVisualShapeFEA()
    beam_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_ELEM_BEAM_MZ)
    beam_vis.SetColormapRange(-0.4, 0.4)
    beam_vis.SetSmoothFaces(True)
    mesh.AddVisualShapeFEA(beam_vis)

    node_vis = chrono.ChVisualShapeFEA()
    node_vis.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_CSYS)
    node_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    node_vis.SetSymbolsThickness(0.006)
    node_vis.SetSymbolsScale(0.01)
    node_vis.SetZbufferHide(False)
    mesh.AddVisualShapeFEA(node_vis)

    solver = chrono.ChSolverMINRES()
    system.SetSolver(solver)
    solver.SetMaxIterations(200)
    solver.SetTolerance(1e-12)
    solver.EnableDiagonalPreconditioner(True)
    return system, {"mesh": mesh, "node1": node1, "node2": node2, "node3": node3, "fixed_tip": fixed_tip, "sliding_root": sliding_root}


def run_no_vis(duration, step):
    system, items = build_system()
    max_mid_disp = 0.0
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_mid_disp = max(max_mid_disp, norm(items["node2"].GetPos() - vec(BEAM_LENGTH, 0, 0)))

    node1 = items["node1"].GetPos()
    node2 = items["node2"].GetPos()
    node3 = items["node3"].GetPos()
    print(
        f"t={system.GetChTime():.4f} nodes={items['mesh'].GetNumNodes()} elements={items['mesh'].GetNumElements()} "
        f"node1=({node1.x:+.6f},{node1.y:+.6f},{node1.z:+.6f}) node2=({node2.x:+.6f},{node2.y:+.6f},{node2.z:+.6f}) "
        f"node3=({node3.x:+.6f},{node3.y:+.6f},{node3.z:+.6f}) mid_disp={norm(node2 - vec(BEAM_LENGTH,0,0)):+.3e} "
        f"max_mid_disp={max_mid_disp:+.3e} applied_force=({FORCE_NODE2.x:+.1f},{FORCE_NODE2.y:+.1f},{FORCE_NODE2.z:+.1f}) "
        f"tip_torque=({TORQUE_NODE3.x:+.2f},{TORQUE_NODE3.y:+.2f},{TORQUE_NODE3.z:+.2f}) support_modes=(node3 xyz+rot, node1 yz)"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono FEA Euler beam")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.1, 0.08, 0.25), vec(0.1, 0, 0))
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
