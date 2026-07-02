import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea

STEP = 1.0e-3
LENGTH = 1.0
HEIGHT = 0.25
CRANK_RADIUS = 0.05


class CrankAngleFunction(chrono.ChFunction):
    def __init__(self):
        super().__init__()

    def GetVal(self, x):
        if x > 0.4:
            return chrono.CH_PI
        return -chrono.CH_PI * (1.0 - math.cos(chrono.CH_PI * x / 0.4)) / 2.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def constraint_norm(link):
    violation = link.GetConstraintViolation()
    total = 0.0
    for i in range(violation.Size()):
        total += violation.GetItem(i) ** 2
    return math.sqrt(total)


def make_iga_section(width_y=0.10, width_z=0.01):
    inertia = fea.ChInertiaCosseratSimple()
    inertia.SetAsRectangularSection(width_y, width_z, 2700.0)

    elasticity = fea.ChElasticityCosseratSimple()
    elasticity.SetYoungModulus(73.0e9)
    elasticity.SetShearModulusFromPoisson(0.3)
    elasticity.SetAsRectangularSection(width_y, width_z)

    section = fea.ChBeamSectionCosserat(inertia, elasticity)
    section.SetDrawThickness(width_y, width_z)
    return section


def make_euler_section(diameter, damping=0.0):
    section = fea.ChBeamSectionEulerAdvanced()
    section.SetDensity(2700.0)
    section.SetYoungModulus(73.0e9)
    section.SetShearModulusFromPoisson(0.3)
    section.SetRayleighDamping(damping)
    section.SetAsCircularSection(diameter)
    return section


def build_system():
    system = chrono.ChSystemSMC()

    v_a = vec(0, 0, 0)
    v_c = vec(LENGTH, 0, 0)
    v_b = vec(LENGTH, -HEIGHT, 0)
    v_g = vec(LENGTH - CRANK_RADIUS, -HEIGHT, 0)
    tiny_offset = vec(0, 0, 1.0e-4)

    truss = chrono.ChBody()
    truss.SetFixed(True)
    truss.SetName("fixed truss for IGA beam root and motor stator")
    truss.AddVisualShape(chrono.ChVisualShapeBox(0.02, 0.20, 0.10), chrono.ChFramed(vec(-0.01, 0, 0), chrono.QUNIT))
    system.Add(truss)

    crank_body = chrono.ChBody()
    crank_body.SetName("rigid crank body driven by angle motor")
    crank_body.SetPos((v_b + v_g) * 0.5)
    crank_body.AddVisualShape(chrono.ChVisualShapeBox(CRANK_RADIUS, 0.02, 0.02))
    crank_body.GetVisualShape(0).SetColor(color(0.95, 0.55, 0.15))
    system.Add(crank_body)

    angle_fun = CrankAngleFunction()
    motor = chrono.ChLinkMotorRotationAngle()
    motor.Initialize(truss, crank_body, chrono.ChFramed(v_g))
    motor.SetAngleFunction(angle_fun)
    system.Add(motor)

    mesh = fea.ChMesh()

    iga_section = make_iga_section()
    iga_builder = fea.ChBuilderBeamIGA()
    iga_builder.BuildBeam(mesh, iga_section, 32, v_a, v_c, chrono.VECT_Y, 3)
    iga_nodes = iga_builder.GetLastBeamNodes()
    iga_nodes[0].SetFixed(True)
    node_tip = iga_nodes[-1]
    node_mid = iga_nodes[17]

    vertical_section = make_euler_section(0.024)
    vertical_builder = fea.ChBuilderBeamEuler()
    vertical_builder.BuildBeam(mesh, vertical_section, 3, v_c + tiny_offset, v_b + tiny_offset, vec(1, 0, 0))
    vertical_nodes = vertical_builder.GetLastBeamNodes()
    node_top = vertical_nodes[0]
    node_down = vertical_nodes[-1]

    constr_beam_to_beam = chrono.ChLinkMateGeneric()
    constr_beam_to_beam.Initialize(node_top, node_tip, False, node_top.Frame(), node_top.Frame())
    constr_beam_to_beam.SetConstrainedCoords(True, True, True, False, False, False)
    constr_beam_to_beam.AddVisualShape(chrono.ChVisualShapeSphere(0.01))
    system.Add(constr_beam_to_beam)

    crank_section = make_euler_section(0.048)
    crank_builder = fea.ChBuilderBeamEuler()
    crank_builder.BuildBeam(mesh, crank_section, 3, v_g + tiny_offset, v_b + tiny_offset, vec(0, 1, 0))
    crank_nodes = crank_builder.GetLastBeamNodes()
    node_crank_g = crank_nodes[0]
    node_crank_b = crank_nodes[-1]

    constr_crank_body = chrono.ChLinkMateGeneric()
    constr_crank_body.Initialize(node_crank_g, crank_body, False, node_crank_g.Frame(), node_crank_g.Frame())
    constr_crank_body.SetConstrainedCoords(True, True, True, True, True, True)
    system.Add(constr_crank_body)

    constr_crank_beam = chrono.ChLinkMateGeneric()
    constr_crank_beam.Initialize(node_down, node_crank_b, False, node_crank_b.Frame(), node_crank_b.Frame())
    constr_crank_beam.SetConstrainedCoords(True, True, True, True, True, False)
    constr_crank_beam.AddVisualShape(chrono.ChVisualShapeSphere(0.01))
    system.Add(constr_crank_beam)

    mesh.SetAutomaticGravity(False)
    system.Add(mesh)

    surface_vis = chrono.ChVisualShapeFEA()
    surface_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_ELEM_BEAM_MX)
    surface_vis.SetColormapRange(-500.0, 500.0)
    surface_vis.SetSmoothFaces(True)
    mesh.AddVisualShapeFEA(surface_vis)

    node_vis = chrono.ChVisualShapeFEA()
    node_vis.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_CSYS)
    node_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    node_vis.SetSymbolsThickness(0.006)
    node_vis.SetSymbolsScale(0.01)
    node_vis.SetZbufferHide(False)
    mesh.AddVisualShapeFEA(node_vis)

    solver = chrono.ChSolverMINRES()
    system.SetSolver(solver)
    solver.SetMaxIterations(250)
    solver.SetTolerance(1e-11)
    solver.EnableDiagonalPreconditioner(True)

    timestepper = chrono.ChTimestepperHHT(system)
    timestepper.SetStepControl(False)
    system.SetTimestepper(timestepper)

    return system, {
        "mesh": mesh,
        "angle_fun": angle_fun,
        "iga_section": iga_section,
        "vertical_section": vertical_section,
        "crank_section": crank_section,
        "iga_builder": iga_builder,
        "vertical_builder": vertical_builder,
        "crank_builder": crank_builder,
        "iga_nodes": iga_nodes,
        "vertical_nodes": vertical_nodes,
        "crank_nodes": crank_nodes,
        "motor": motor,
        "node_tip": node_tip,
        "node_mid": node_mid,
        "node_top": node_top,
        "node_down": node_down,
        "node_crank_b": node_crank_b,
        "constr_beam_to_beam": constr_beam_to_beam,
        "constr_crank_body": constr_crank_body,
        "constr_crank_beam": constr_crank_beam,
    }


def run_no_vis(duration, step):
    system, items = build_system()
    max_tip_deflection = 0.0
    max_tip_top_gap = 0.0
    max_constraint_norm = 0.0

    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        tip = items["node_tip"].GetPos()
        top = items["node_top"].GetPos()
        max_tip_deflection = max(max_tip_deflection, norm(tip - vec(LENGTH, 0, 0)))
        max_tip_top_gap = max(max_tip_top_gap, norm(tip - top))
        max_constraint_norm = max(
            max_constraint_norm,
            constraint_norm(items["constr_beam_to_beam"]),
            constraint_norm(items["constr_crank_body"]),
            constraint_norm(items["constr_crank_beam"]),
        )

    tip = items["node_tip"].GetPos()
    top = items["node_top"].GetPos()
    down = items["node_down"].GetPos()
    crank_b = items["node_crank_b"].GetPos()
    print(
        f"t={system.GetChTime():.4f} nodes={items['mesh'].GetNumNodes()} elements={items['mesh'].GetNumElements()} "
        f"motor_angle={items['motor'].GetMotorAngle():+.6f} command_angle={items['angle_fun'].GetVal(system.GetChTime()):+.6f} "
        f"tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f}) top=({top.x:+.6f},{top.y:+.6f},{top.z:+.6f}) "
        f"down=({down.x:+.6f},{down.y:+.6f},{down.z:+.6f}) crank_node=({crank_b.x:+.6f},{crank_b.y:+.6f},{crank_b.z:+.6f}) "
        f"tip_top_gap={norm(tip - top):+.3e} down_crank_gap={norm(down - crank_b):+.3e} "
        f"max_tip_deflection={max_tip_deflection:+.3e} max_tip_top_gap={max_tip_top_gap:+.3e} max_constraint_norm={max_constraint_norm:+.3e}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono FEA IGA/Euler beams with crank constraints")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, 0.6, -1.0), vec(0.6, -0.08, 0.0))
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
