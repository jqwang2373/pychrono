import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea

STEP = 2.0e-3
BEAM_LENGTH = 6.0
BEAM_RO = 0.050
BEAM_RI = 0.045
ROTOR_SPEED = 60.0


class RotorSpeedRamp(chrono.ChFunction):
    def __init__(self):
        super().__init__()

    def GetVal(self, x):
        a1 = 0.8
        a2 = 1.2
        t1 = 0.5
        t2 = 1.0
        t3 = 1.25
        if x < t1:
            return a1 * ROTOR_SPEED * (1.0 - math.cos(math.pi * x / t1)) / 2.0
        if x <= t2:
            return a1 * ROTOR_SPEED
        if x <= t3:
            return a1 * ROTOR_SPEED + (a2 - a1) * ROTOR_SPEED * (1.0 - math.cos(math.pi * (x - t2) / (t3 - t2))) / 2.0
        return a2 * ROTOR_SPEED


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


def make_hollow_rotor_section():
    area = math.pi * (BEAM_RO**2 - BEAM_RI**2)
    second_moment = (math.pi / 4.0) * (BEAM_RO**4 - BEAM_RI**4)
    polar_moment = (math.pi / 2.0) * (BEAM_RO**4 - BEAM_RI**4)

    inertia = fea.ChInertiaCosseratSimple()
    inertia.SetDensity(7800.0)
    inertia.SetArea(area)
    inertia.SetIyy(second_moment)
    inertia.SetIzz(second_moment)

    elasticity = fea.ChElasticityCosseratSimple()
    elasticity.SetYoungModulus(210.0e9)
    elasticity.SetShearModulusFromPoisson(0.3)
    elasticity.SetIyy(second_moment)
    elasticity.SetIzz(second_moment)
    elasticity.SetJ(polar_moment)

    section = fea.ChBeamSectionCosserat(inertia, elasticity)
    section.SetCircular(True)
    section.SetDrawCircularRadius(BEAM_RO)
    return section


def build_system():
    system = chrono.ChSystemSMC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    mesh = fea.ChMesh()
    mesh.SetAutomaticGravity(True, 2)
    system.Add(mesh)

    builder = fea.ChBuilderBeamIGA()
    builder.BuildBeam(mesh, make_hollow_rotor_section(), 20, vec(0, 0, 0), vec(BEAM_LENGTH, 0, 0), chrono.VECT_Y, 1)
    nodes = builder.GetLastBeamNodes()
    first_node = nodes[0]
    last_node = nodes[-1]
    mid_node = nodes[int(math.floor(nodes.size() / 2.0))]

    flywheel = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.24, 0.10, 7800.0)
    flywheel.SetName("eccentric flywheel attached to IGA shaft midpoint")
    flywheel.SetCoordsys(chrono.ChCoordsysd(mid_node.GetPos() + vec(0, 0.05, 0), chrono.QuatFromAngleAxis(math.pi / 2.0, chrono.VECT_Z)))
    flywheel.GetVisualShape(0).SetColor(color(0.22, 0.42, 0.82))
    system.Add(flywheel)

    flywheel_fix = chrono.ChLinkMateFix()
    flywheel_fix.Initialize(mid_node, flywheel)
    system.Add(flywheel_fix)

    truss = chrono.ChBody()
    truss.SetFixed(True)
    truss.SetName("fixed bearing and motor stator")
    truss.AddVisualShape(chrono.ChVisualShapeBox(0.10, 0.10, 0.10), chrono.ChFramed(vec(BEAM_LENGTH, 0, 0), chrono.QUNIT))
    system.Add(truss)

    bearing = chrono.ChLinkMateGeneric(False, True, True, False, True, True)
    bearing.Initialize(last_node, truss, chrono.ChFramed(last_node.GetPos()))
    system.Add(bearing)

    speed_fun = RotorSpeedRamp()
    motor = chrono.ChLinkMotorRotationSpeed()
    motor.Initialize(first_node, truss, chrono.ChFramed(first_node.GetPos(), chrono.QuatFromAngleAxis(math.pi / 2.0, chrono.VECT_Y)))
    motor.SetMotorFunction(speed_fun)
    system.Add(motor)

    shaft_vis = chrono.ChVisualShapeFEA()
    shaft_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_SURFACE)
    shaft_vis.SetSmoothFaces(True)
    mesh.AddVisualShapeFEA(shaft_vis)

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
    solver.SetTolerance(1.0e-10)
    solver.EnableDiagonalPreconditioner(True)

    return system, {
        "mesh": mesh,
        "nodes": nodes,
        "first_node": first_node,
        "last_node": last_node,
        "mid_node": mid_node,
        "flywheel": flywheel,
        "flywheel_fix": flywheel_fix,
        "bearing": bearing,
        "motor": motor,
        "speed_fun": speed_fun,
    }


def run_no_vis(duration, step):
    system, items = build_system()
    p0 = items["mid_node"].GetPos()
    initial_mid = vec(p0.x, p0.y, p0.z)
    max_mid_displacement = 0.0
    max_bearing_violation = 0.0
    max_flywheel_gap = 0.0

    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        mid = items["mid_node"].GetPos()
        expected_flywheel_center = items["mid_node"].TransformPointLocalToParent(vec(0, 0.05, 0))
        max_mid_displacement = max(max_mid_displacement, norm(mid - initial_mid))
        max_bearing_violation = max(max_bearing_violation, constraint_norm(items["bearing"]))
        max_flywheel_gap = max(max_flywheel_gap, norm(items["flywheel"].GetPos() - expected_flywheel_center))

    mid = items["mid_node"].GetPos()
    last = items["last_node"].GetPos()
    flywheel_pos = items["flywheel"].GetPos()
    print(
        f"t={system.GetChTime():.4f} nodes={items['mesh'].GetNumNodes()} elements={items['mesh'].GetNumElements()} "
        f"shaft_length={BEAM_LENGTH:.3f} hollow_ro={BEAM_RO:.3f} hollow_ri={BEAM_RI:.3f} "
        f"motor_speed={items['motor'].GetMotorAngleDt():+.6f} command_speed={items['speed_fun'].GetVal(system.GetChTime()):+.6f} "
        f"mid=({mid.x:+.6f},{mid.y:+.6f},{mid.z:+.6f}) flywheel=({flywheel_pos.x:+.6f},{flywheel_pos.y:+.6f},{flywheel_pos.z:+.6f}) "
        f"last=({last.x:+.6f},{last.y:+.6f},{last.z:+.6f}) max_mid_displacement={max_mid_displacement:+.3e} "
        f"max_flywheel_gap={max_flywheel_gap:+.3e} max_bearing_violation={max_bearing_violation:+.3e}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono IGA Jeffcott rotor")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 1, 4), vec(BEAM_LENGTH / 2.0, 0, 0))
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
