import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea


STEP = 0.002
GRID_X = 6
GRID_Z = 6
LENGTH_X = 1.0
LENGTH_Z = 1.0
DENSITY = 100.0
YOUNG = 6.0e4
POISSON = 0.0
THICKNESS = 0.01


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def node_index(ix, iz):
    return iz * (GRID_X + 1) + ix


def build_system():
    system = chrono.ChSystemSMC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    mesh = fea.ChMesh()
    system.Add(mesh)

    elasticity = fea.ChElasticityKirchhoffIsothropic(YOUNG, POISSON)
    material = fea.ChMaterialShellKirchhoff(elasticity)
    material.SetDensity(DENSITY)

    nodes = []
    fixed_count = 0
    for iz in range(GRID_Z + 1):
        for ix in range(GRID_X + 1):
            node = fea.ChNodeFEAxyz(vec(ix * LENGTH_X / GRID_X, 0, iz * LENGTH_Z / GRID_Z))
            if ix == 0:
                node.SetFixed(True)
                fixed_count += 1
            mesh.AddNode(node)
            nodes.append(node)

    for iz in range(GRID_Z):
        for ix in range(GRID_X):
            elem_a = fea.ChElementShellBST()
            b1 = nodes[node_index(ix + 1, iz + 1)]
            b2 = nodes[node_index(ix - 1, iz + 1)] if ix > 0 else None
            b3 = nodes[node_index(ix + 1, iz - 1)] if iz > 0 else None
            elem_a.SetNodes(nodes[node_index(ix, iz)], nodes[node_index(ix + 1, iz)], nodes[node_index(ix, iz + 1)], b1, b2, b3)
            elem_a.AddLayer(THICKNESS, 0.0, material)
            mesh.AddElement(elem_a)

            elem_b = fea.ChElementShellBST()
            b1 = nodes[node_index(ix, iz)]
            b2 = nodes[node_index(ix + 2, iz)] if ix < GRID_X - 1 else None
            b3 = nodes[node_index(ix, iz + 2)] if iz < GRID_Z - 1 else None
            elem_b.SetNodes(nodes[node_index(ix + 1, iz + 1)], nodes[node_index(ix, iz + 1)], nodes[node_index(ix + 1, iz)], b1, b2, b3)
            elem_b.AddLayer(THICKNESS, 0.0, material)
            mesh.AddElement(elem_b)

    shell_vis = chrono.ChVisualShapeFEA()
    shell_vis.SetShellResolution(2)
    shell_vis.SetWireframe(False)
    mesh.AddVisualShapeFEA(shell_vis)

    dot_vis = chrono.ChVisualShapeFEA()
    dot_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    dot_vis.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_DOT_POS)
    dot_vis.SetSymbolsThickness(0.01)
    mesh.AddVisualShapeFEA(dot_vis)

    solver = chrono.ChSolverMINRES()
    system.SetSolver(solver)
    solver.SetMaxIterations(300)
    solver.SetTolerance(1e-10)
    solver.EnableDiagonalPreconditioner(True)

    stepper = chrono.ChTimestepperEulerImplicitLinearized(system)
    system.SetTimestepper(stepper)

    tip = nodes[node_index(GRID_X, GRID_Z)]
    return system, {"mesh": mesh, "nodes": nodes, "tip": tip, "fixed_count": fixed_count}


def run_no_vis(duration, step):
    system, items = build_system()
    p0 = items["tip"].GetPos()
    start_tip = vec(p0.x, p0.y, p0.z)
    max_tip_disp = 0.0
    min_tip_y = start_tip.y
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        tip_now = items["tip"].GetPos()
        max_tip_disp = max(max_tip_disp, norm(tip_now - start_tip))
        min_tip_y = min(min_tip_y, tip_now.y)

    tip = items["tip"].GetPos()
    print(
        f"t={system.GetChTime():.4f} nodes={items['mesh'].GetNumNodes()} elements={items['mesh'].GetNumElements()} "
        f"fixed_nodes={items['fixed_count']} tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f}) "
        f"tip_disp={norm(tip - start_tip):+.6e} max_tip_disp={max_tip_disp:+.6e} min_tip_y={min_tip_y:+.6f} "
        f"element=ChElementShellBST grid=({GRID_X}x{GRID_Z}) triangles={2 * GRID_X * GRID_Z} thickness={THICKNESS:.3f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono BST triangular shell grid")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, 0.35, 1.4), vec(0.5, -0.2, 0.5))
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
