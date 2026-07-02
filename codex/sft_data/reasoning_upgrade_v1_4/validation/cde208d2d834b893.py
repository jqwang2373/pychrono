import argparse
import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea

STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def build_system():
    system = chrono.ChSystemSMC()
    mesh = fea.ChMesh()
    system.Add(mesh)

    node_a = fea.ChNodeFEAxyzrot(chrono.ChFramed(vec(0, 0, 0)))
    node_b = fea.ChNodeFEAxyzrot(chrono.ChFramed(vec(2, 0, 0)))
    node_a.SetMass(0.0)
    node_b.SetMass(0.0)
    mesh.AddNode(node_a)
    mesh.AddNode(node_b)

    section = fea.ChBeamSectionEulerAdvanced()
    section.SetAsRectangularSection(0.1, 0.2)
    section.SetYoungModulus(0.01e9)
    section.SetShearModulus(0.01e9 * 0.3)
    section.SetRayleighDamping(0.2)
    section.SetDensity(1500.0)

    beam = fea.ChElementBeamEuler()
    beam.SetNodes(node_a, node_b)
    beam.SetSection(section)
    mesh.AddElement(beam)

    truss = chrono.ChBody()
    truss.SetFixed(True)
    system.Add(truss)

    clamp = chrono.ChLinkMateGeneric()
    clamp.Initialize(node_a, truss, False, node_a.Frame(), node_a.Frame())
    clamp.SetConstrainedCoords(True, True, True, True, True, True)
    system.Add(clamp)

    load_container = chrono.ChLoadContainer()
    system.Add(load_container)

    end_wrench = fea.ChLoadBeamWrench(beam)
    end_wrench.GetLoader().SetApplication(1.0)
    end_wrench.GetLoader().SetForce(vec(0, -0.2, 0))
    load_container.Add(end_wrench)

    distributed = fea.ChLoadBeamWrenchDistributed(beam)
    distributed.GetLoader().SetForcePerUnit(vec(0, -0.1, 0))
    load_container.Add(distributed)

    gravity_load = chrono.ChLoad(chrono.ChLoaderGravity(beam))
    load_container.Add(gravity_load)
    mesh.SetAutomaticGravity(False)

    beam_vis = chrono.ChVisualShapeFEA()
    beam_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_ELEM_BEAM_MZ)
    beam_vis.SetColormapRange(-400, 200)
    beam_vis.SetSmoothFaces(True)
    mesh.AddVisualShapeFEA(beam_vis)

    solver = chrono.ChSolverMINRES()
    system.SetSolver(solver)
    solver.SetMaxIterations(150)
    solver.SetTolerance(1e-10)
    solver.EnableDiagonalPreconditioner(True)
    return system, {"mesh": mesh, "node_a": node_a, "node_b": node_b, "loads": load_container, "beam": beam}


def run_no_vis(duration, step):
    system, items = build_system()
    system.DoStaticLinear()
    node_b = items["node_b"].GetPos()
    print(
        f"t={system.GetChTime():.4f} nodes={items['mesh'].GetNumNodes()} elements={items['mesh'].GetNumElements()} loads=3 "
        f"beam_tip=({node_b.x:+.6f},{node_b.y:+.6f},{node_b.z:+.6f}) tip_deflection_y={node_b.y:+.6e} "
        f"end_wrench=(0,-0.2,0) distributed=(0,-0.1,0) gravity_loader=enabled static_solve=DoStaticLinear"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono FEA load container")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.5, 0.0, -3.0), vec(0.5, 0.0, 0.0))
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
