import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea


STEP = 0.005
PLATE_X = 1.0
PLATE_Y = 0.10
THICKNESS = 0.01
DIV_X = 10
DIV_Y = 2
RHO = 500.0
YOUNG = 2.1e7
POISSON = 0.30


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def cast_ancf_node(node):
    base = fea.CastToChNodeFEAbase(node)
    return fea.CastToChNodeFEAxyzD(base)


def build_system():
    system = chrono.ChSystemSMC()
    system.SetGravitationalAcceleration(vec(0, 0, -9.8))

    mesh = fea.ChMesh()
    system.Add(mesh)

    nx = DIV_X + 1
    ny = DIV_Y + 1
    dx = PLATE_X / DIV_X
    dy = PLATE_Y / DIV_Y

    nodes = []
    fixed_count = 0
    for iy in range(ny):
        for ix in range(nx):
            node = fea.ChNodeFEAxyzD(vec(ix * dx, iy * dy, 0), vec(0, 0, 1))
            node.SetMass(0.0)
            if ix == 0:
                node.SetFixed(True)
                fixed_count += 1
            mesh.AddNode(node)
            nodes.append(node)

    e_vec = vec(YOUNG, YOUNG, YOUNG)
    nu_vec = vec(POISSON, POISSON, POISSON)
    g_vec = vec(YOUNG / (2.0 * (1.0 + POISSON)), YOUNG / (2.0 * (1.0 + POISSON)), YOUNG / (2.0 * (1.0 + POISSON)))
    material = fea.ChMaterialShellANCF(RHO, e_vec, nu_vec, g_vec)

    for iy in range(DIV_Y):
        for ix in range(DIV_X):
            n0 = iy * nx + ix
            n1 = iy * nx + ix + 1
            n2 = (iy + 1) * nx + ix + 1
            n3 = (iy + 1) * nx + ix
            element = fea.ChElementShellANCF_3423()
            element.SetNodes(
                cast_ancf_node(nodes[n0]),
                cast_ancf_node(nodes[n1]),
                cast_ancf_node(nodes[n2]),
                cast_ancf_node(nodes[n3]),
            )
            element.SetDimensions(dx, dy)
            element.AddLayer(THICKNESS, 0.0, material)
            element.SetAlphaDamp(0.0)
            mesh.AddElement(element)

    speed_vis = chrono.ChVisualShapeFEA()
    speed_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NODE_SPEED_NORM)
    speed_vis.SetColormapRange(0.0, 5.0)
    speed_vis.SetShrinkElements(True, 0.85)
    speed_vis.SetSmoothFaces(True)
    mesh.AddVisualShapeFEA(speed_vis)

    ref_vis = chrono.ChVisualShapeFEA()
    ref_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_SURFACE)
    ref_vis.SetWireframe(True)
    ref_vis.SetDrawInUndeformedReference(True)
    mesh.AddVisualShapeFEA(ref_vis)

    node_vis = chrono.ChVisualShapeFEA()
    node_vis.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_DOT_POS)
    node_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    node_vis.SetSymbolsThickness(0.01)
    mesh.AddVisualShapeFEA(node_vis)

    solver = chrono.ChSolverMINRES()
    system.SetSolver(solver)
    solver.SetMaxIterations(200)
    solver.SetTolerance(1e-10)
    solver.EnableDiagonalPreconditioner(True)

    stepper = chrono.ChTimestepperHHT(system)
    system.SetTimestepper(stepper)
    stepper.SetAlpha(-0.2)
    stepper.SetMaxIters(8)
    stepper.SetAbsTolerances(1e-2)
    stepper.SetStepControl(True)
    stepper.SetMinStepSize(1e-4)

    tip = nodes[-1]
    return system, {"mesh": mesh, "nodes": nodes, "tip": tip, "fixed_count": fixed_count}


def run_no_vis(duration, step):
    system, items = build_system()
    p0 = items["tip"].GetPos()
    start_tip = vec(p0.x, p0.y, p0.z)
    max_tip_disp = 0.0
    min_tip_z = start_tip.z
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        tip_now = items["tip"].GetPos()
        max_tip_disp = max(max_tip_disp, norm(tip_now - start_tip))
        min_tip_z = min(min_tip_z, tip_now.z)

    tip = items["tip"].GetPos()
    print(
        f"t={system.GetChTime():.4f} nodes={items['mesh'].GetNumNodes()} elements={items['mesh'].GetNumElements()} "
        f"fixed_nodes={items['fixed_count']} tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f}) "
        f"tip_disp={norm(tip - start_tip):+.6e} max_tip_disp={max_tip_disp:+.6e} min_tip_z={min_tip_z:+.6f} "
        f"element=ChElementShellANCF_3423 grid=({DIV_X}x{DIV_Y}) thickness={THICKNESS:.3f} gravity=(0,0,-9.8)"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono ANCF shell plate")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(-0.35, -1.2, 0.25), vec(0.55, 0.05, -0.1))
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
