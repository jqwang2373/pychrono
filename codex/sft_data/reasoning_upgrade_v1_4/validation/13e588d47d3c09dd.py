import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea

STEP = 0.002
DX = 0.50
DY = 0.25
DZ = 0.05


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def build_system():
    system = chrono.ChSystemSMC()
    mesh = fea.ChMesh()

    material = fea.ChContinuumElastic()
    material.SetRayleighDampingBeta(0.0)
    material.SetRayleighDampingAlpha(0.0)
    material.SetDensity(500.0)
    material.SetYoungModulus(2.1e5)
    material.SetShearModulus(2.1e5 / (2.0 + 2.0 * 0.3))
    material.SetPoissonRatio(0.3)

    coords = [
        vec(0, 0, 0),
        vec(DX, 0, 0),
        vec(DX, DY, 0),
        vec(0, DY, 0),
        vec(0, 0, DZ),
        vec(DX, 0, DZ),
        vec(DX, DY, DZ),
        vec(0, DY, DZ),
    ]
    nodes = []
    fixed_count = 0
    for p in coords:
        node = fea.ChNodeFEAxyz(p)
        node.SetMass(0.0)
        if abs(p.x) < 1e-12:
            node.SetFixed(True)
            fixed_count += 1
        mesh.AddNode(node)
        nodes.append(node)

    element = fea.ChElementHexaANCF_3813()
    element.SetInertFlexVec(vec(DX, DY, DZ))
    element.SetNodes(nodes[0], nodes[1], nodes[2], nodes[3], nodes[4], nodes[5], nodes[6], nodes[7])
    element.SetMaterial(material)
    element.SetElemNum(0)
    element.SetMooneyRivlin(False)
    element.SetStockAlpha(0, 0, 0, 0, 0, 0, 0, 0, 0)
    mesh.AddElement(element)

    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    system.Add(mesh)

    ref_vis = chrono.ChVisualShapeFEA()
    ref_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_SURFACE)
    ref_vis.SetWireframe(True)
    ref_vis.SetDrawInUndeformedReference(True)
    mesh.AddVisualShapeFEA(ref_vis)

    surface_vis = chrono.ChVisualShapeFEA()
    surface_vis.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_DOT_POS)
    surface_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_SURFACE)
    surface_vis.SetSymbolsThickness(0.015)
    mesh.AddVisualShapeFEA(surface_vis)

    solver = chrono.ChSolverMINRES()
    system.SetSolver(solver)
    solver.SetMaxIterations(300)
    solver.SetTolerance(1e-10)
    solver.EnableDiagonalPreconditioner(True)

    stepper = chrono.ChTimestepperHHT(system)
    system.SetTimestepper(stepper)
    stepper.SetAlpha(-0.2)
    stepper.SetMaxIters(50)
    stepper.SetAbsTolerances(1e-2)
    return system, {"mesh": mesh, "nodes": nodes, "tip": nodes[6], "fixed_count": fixed_count}


def run_no_vis(duration, step):
    system, items = build_system()
    p0 = items["tip"].GetPos()
    start_tip = vec(p0.x, p0.y, p0.z)
    max_tip_disp = 0.0
    min_tip_z = start_tip.z
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        disp = norm(items["tip"].GetPos() - start_tip)
        max_tip_disp = max(max_tip_disp, disp)
        min_tip_z = min(min_tip_z, items["tip"].GetPos().z)

    tip = items["tip"].GetPos()
    print(
        f"t={system.GetChTime():.4f} nodes={items['mesh'].GetNumNodes()} elements={items['mesh'].GetNumElements()} fixed_nodes={items['fixed_count']} "
        f"tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f}) tip_disp={norm(tip - start_tip):+.6e} "
        f"max_tip_disp={max_tip_disp:+.6e} min_tip_z={min_tip_z:+.6f} "
        f"element=ChElementHexaANCF_3813 gravity=(0,0,-9.81) dimensions=({DX:.2f},{DY:.2f},{DZ:.2f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono FEA hexa ANCF plate")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.8, 0.4, 0.35), vec(0.25, 0.1, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.02)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
