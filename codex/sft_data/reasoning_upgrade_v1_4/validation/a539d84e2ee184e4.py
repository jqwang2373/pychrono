import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea


STEP = 0.002
LENGTH = 5.0
WIDTH = 0.10
THICKNESS = 0.10
RHO = 8000.0
YOUNG = 4.0e8
POISSON = 0.0
FMAX_Z = -500.0
RAMP_TIME = 2.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def ramp_force_z(time):
    if time < RAMP_TIME:
        return 0.5 * FMAX_Z * (1.0 - math.cos(math.pi * time / RAMP_TIME))
    return FMAX_Z


def make_material():
    k1 = 10.0 * (1.0 + POISSON) / (12.0 + 11.0 * POISSON)
    return fea.ChMaterialBeamANCF(RHO, YOUNG, POISSON, k1, k1)


def populate_3243(mesh, material):
    num_elements = 8
    dx = LENGTH / num_elements
    root = fea.ChNodeFEAxyzDDD(vec(0, 0, 0))
    root.SetFixed(True)
    mesh.AddNode(root)
    node_a = root
    tip = root
    for i in range(1, num_elements + 1):
        node_b = fea.ChNodeFEAxyzDDD(vec(dx * i, 0, 0))
        mesh.AddNode(node_b)
        element = fea.ChElementBeamANCF_3243()
        element.SetNodes(node_a, node_b)
        element.SetDimensions(dx, THICKNESS, WIDTH)
        element.SetMaterial(material)
        element.SetAlphaDamp(0.0)
        mesh.AddElement(element)
        node_a = node_b
        tip = node_b
    return root, tip


def populate_3333(mesh, material):
    num_elements = 8
    num_nodes = 2 * num_elements + 1
    dx = LENGTH / (num_nodes - 1)
    dir_y = vec(0, 1, 0)
    dir_z = vec(0, 0, 1)
    root = fea.ChNodeFEAxyzDD(vec(0, 0, 0), dir_y, dir_z)
    root.SetFixed(True)
    mesh.AddNode(root)
    node_a = root
    tip = root
    for i in range(1, num_elements + 1):
        node_b = fea.ChNodeFEAxyzDD(vec(dx * (2 * i), 0, 0), dir_y, dir_z)
        node_c = fea.ChNodeFEAxyzDD(vec(dx * (2 * i - 1), 0, 0), dir_y, dir_z)
        mesh.AddNode(node_b)
        mesh.AddNode(node_c)
        element = fea.ChElementBeamANCF_3333()
        element.SetNodes(node_a, node_b, node_c)
        element.SetDimensions(2.0 * dx, THICKNESS, WIDTH)
        element.SetMaterial(material)
        element.SetAlphaDamp(0.0)
        mesh.AddElement(element)
        node_a = node_b
        tip = node_b
    return root, tip


def build_system(element_type):
    system = chrono.ChSystemSMC()
    system.SetGravitationalAcceleration(vec(0, 0, -9.8))

    mesh = fea.ChMesh()
    mesh.SetAutomaticGravity(False)
    system.Add(mesh)

    material = make_material()
    if element_type == "3333":
        root, tip = populate_3333(mesh, material)
        element_name = "ChElementBeamANCF_3333"
    else:
        root, tip = populate_3243(mesh, material)
        element_name = "ChElementBeamANCF_3243"

    surface = chrono.ChVisualShapeFEA()
    surface.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_SURFACE)
    surface.SetWireframe(True)
    surface.SetDrawInUndeformedReference(True)
    mesh.AddVisualShapeFEA(surface)

    dots = chrono.ChVisualShapeFEA()
    dots.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_DOT_POS)
    dots.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    dots.SetSymbolsThickness(0.035)
    mesh.AddVisualShapeFEA(dots)

    solver = chrono.ChSolverMINRES()
    system.SetSolver(solver)
    solver.SetMaxIterations(300)
    solver.SetTolerance(1e-10)
    solver.EnableDiagonalPreconditioner(True)

    stepper = chrono.ChTimestepperHHT(system)
    system.SetTimestepper(stepper)
    stepper.SetAlpha(-0.2)
    stepper.SetMaxIters(80)
    stepper.SetAbsTolerances(1e-5)

    return system, {"mesh": mesh, "root": root, "tip": tip, "element_name": element_name}


def apply_tip_load(items, time):
    fz = ramp_force_z(time)
    items["tip"].SetForce(vec(0, 0, fz))
    return fz


def run_no_vis(duration, step, element_type):
    system, items = build_system(element_type)
    p0 = items["tip"].GetPos()
    start_tip = vec(p0.x, p0.y, p0.z)
    max_tip_disp = 0.0
    last_force = 0.0
    while system.GetChTime() < duration - 1e-14:
        last_force = apply_tip_load(items, system.GetChTime())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_tip_disp = max(max_tip_disp, norm(items["tip"].GetPos() - start_tip))

    tip = items["tip"].GetPos()
    print(
        f"t={system.GetChTime():.4f} element={items['element_name']} nodes={items['mesh'].GetNumNodes()} "
        f"elements={items['mesh'].GetNumElements()} tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f}) "
        f"tip_disp={norm(tip - start_tip):+.6e} max_tip_disp={max_tip_disp:+.6e} "
        f"tip_force_z={last_force:+.6f} ramp_formula=0.5*Fmax*(1-cos(pi*t/tc)) "
        f"gravity_disabled_on_mesh=True length={LENGTH:.2f}"
    )


def run_visual(duration, step, element_type):
    import pychrono.irrlicht as chronoirr

    system, items = build_system(element_type)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle(f"PyChrono ANCF beam cantilever {items['element_name']}")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(-0.5, 0.7, 0.7), vec(1.8, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        apply_tip_load(items, system.GetChTime())
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--element-type", choices=["3243", "3333"], default="3243")
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.element_type)
    else:
        run_visual(args.duration, args.step, args.element_type)


if __name__ == "__main__":
    main()
