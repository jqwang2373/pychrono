import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea


RECT_THICKNESS = 0.10
RECT_LENGTH = 10.0
RECT_WIDTH = 1.0
DIV_LENGTH = 12
DIV_WIDTH = 1
YOUNG = 1.2e6
POISSON = 0.0
TIP_LOAD_Y = 4.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def build_system(load_scale=1.0):
    system = chrono.ChSystemSMC()
    mesh = fea.ChMesh()
    mesh.SetAutomaticGravity(False)
    system.Add(mesh)

    elasticity = fea.ChElasticityReissnerIsothropic(YOUNG, POISSON, 1.0, 0.01)
    material = fea.ChMaterialShellReissner(elasticity)
    material.SetDensity(0.0)

    node_array = [None] * ((DIV_LENGTH + 1) * (DIV_WIDTH + 1))
    start_nodes = []
    end_nodes = []
    for il in range(DIV_LENGTH + 1):
        for iw in range(DIV_WIDTH + 1):
            pos = vec(RECT_LENGTH * il / DIV_LENGTH, 0, RECT_WIDTH * iw / DIV_WIDTH)
            node = fea.ChNodeFEAxyzrot(chrono.ChFramed(pos, chrono.QUNIT))
            for i in range(3):
                node.GetInertia()[i, i] = 0.0
            node.SetMass(0.0)
            mesh.AddNode(node)
            node_array[il * (DIV_WIDTH + 1) + iw] = node
            if il == 0:
                node.SetFixed(True)
                start_nodes.append(node)
            if il == DIV_LENGTH:
                node.SetForce(vec(0, TIP_LOAD_Y * load_scale / (DIV_WIDTH + 1), 0))
                end_nodes.append(node)

            if il > 0 and iw > 0:
                element = fea.ChElementShellReissner4()
                element.SetNodes(
                    node_array[(il - 1) * (DIV_WIDTH + 1) + (iw - 1)],
                    node_array[il * (DIV_WIDTH + 1) + (iw - 1)],
                    node_array[il * (DIV_WIDTH + 1) + iw],
                    node_array[(il - 1) * (DIV_WIDTH + 1) + iw],
                )
                element.AddLayer(RECT_THICKNESS, 0.0, material)
                mesh.AddElement(element)

    surface = chrono.ChVisualShapeFEA()
    surface.SetSmoothFaces(True)
    surface.SetWireframe(True)
    mesh.AddVisualShapeFEA(surface)

    frames = chrono.ChVisualShapeFEA()
    frames.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    frames.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_CSYS)
    frames.SetSymbolsThickness(0.12)
    frames.SetZbufferHide(False)
    mesh.AddVisualShapeFEA(frames)

    solver = chrono.ChSolverSparseQR()
    system.SetSolver(solver)
    solver.UseSparsityPatternLearner(True)
    solver.LockSparsityPattern(True)
    solver.SetVerbose(False)

    stepper = chrono.ChTimestepperEulerImplicit(system)
    system.SetTimestepper(stepper)
    stepper.SetMaxIters(5)
    stepper.SetAbsTolerances(1e-12, 1e-12)

    return system, {"mesh": mesh, "start_nodes": start_nodes, "end_nodes": end_nodes}


def average_position(nodes):
    total = vec(0, 0, 0)
    for node in nodes:
        total += node.GetPos()
    return total * (1.0 / len(nodes))


def run_no_vis(load_scale, nonlinear_iters):
    system, items = build_system(load_scale)
    start_tip = average_position(items["end_nodes"])
    system.Setup()
    system.Update(True)
    system.DoStaticLinear()
    tip = average_position(items["end_nodes"])
    tip_disp = tip - start_tip
    print(
        f"t={system.GetChTime():.4f} nodes={items['mesh'].GetNumNodes()} elements={items['mesh'].GetNumElements()} "
        f"fixed_nodes={len(items['start_nodes'])} loaded_nodes={len(items['end_nodes'])} "
        f"tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f}) tip_disp=({tip_disp.x:+.6e},{tip_disp.y:+.6e},{tip_disp.z:+.6e}) "
        f"tip_disp_norm={norm(tip_disp):+.6e} load_y={TIP_LOAD_Y * load_scale:+.6f} "
        f"element=ChElementShellReissner4 grid=({DIV_LENGTH}x{DIV_WIDTH}) thickness={RECT_THICKNESS:.3f} static_solve=DoStaticLinear"
    )


def run_visual(load_scale, nonlinear_iters):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system(load_scale)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono Reissner shell cantilever")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 6.0, -10.0), vec(5.0, 0, 0.5))
    vis.AddTypicalLights()
    while vis.Run():
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStaticNonlinear(nonlinear_iters)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=0.1)
    parser.add_argument("--load-scale", type=float, default=1.0)
    parser.add_argument("--nonlinear-iters", type=int, default=3)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.load_scale, args.nonlinear_iters)
    else:
        run_visual(args.load_scale, args.nonlinear_iters)


if __name__ == "__main__":
    main()
