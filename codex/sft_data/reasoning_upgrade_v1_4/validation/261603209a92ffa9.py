import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3
CRANK_CENTER = chrono.ChVector3d(-1.0, 0.5, 0.0)
CRANK_RADIUS = 0.4
CRANK_THICKNESS = 0.1
ROD_LENGTH = 1.5
ANGULAR_SPEED = math.pi


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def set_color(body, tint):
    if body.GetVisualShape(0):
        body.GetVisualShape(0).SetColor(tint)


def build_system():
    system = chrono.ChSystemNSC()

    floor = chrono.ChBodyEasyBox(3.0, 1.0, 3.0, 1000.0, True, False)
    floor.SetName("fixed engine truss")
    floor.SetPos(vec(0, -0.5, 0))
    floor.SetFixed(True)
    set_color(floor, color(0.42, 0.42, 0.42))
    system.Add(floor)

    crank = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, CRANK_RADIUS, CRANK_THICKNESS, 1000.0, True, False)
    crank.SetName("motorized crank wheel")
    crank.SetPos(CRANK_CENTER + vec(0, 0, -0.1))
    crank.SetRot(chrono.Q_ROTATE_Y_TO_Z)
    set_color(crank, color(0.85, 0.18, 0.08))
    system.Add(crank)

    rod = chrono.ChBodyEasyBox(ROD_LENGTH, 0.10, 0.10, 1000.0, True, False)
    rod.SetName("connecting rod")
    rod.SetPos(CRANK_CENTER + vec(CRANK_RADIUS + ROD_LENGTH / 2.0, 0, 0))
    set_color(rod, color(0.08, 0.30, 0.78))
    system.Add(rod)

    piston = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.20, 0.30, 1000.0, True, False)
    piston.SetName("sliding piston")
    piston.SetPos(CRANK_CENTER + vec(CRANK_RADIUS + ROD_LENGTH, 0, 0))
    piston.SetRot(chrono.Q_ROTATE_Y_TO_X)
    set_color(piston, color(0.92, 0.68, 0.08))
    system.Add(piston)

    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("constant speed crank motor")
    motor.Initialize(crank, floor, chrono.ChFramed(CRANK_CENTER))
    motor.SetSpeedFunction(chrono.ChFunctionConst(ANGULAR_SPEED))
    system.Add(motor)

    crank_rod = chrono.ChLinkLockRevolute()
    crank_rod.SetName("crank pin revolute")
    crank_rod.Initialize(rod, crank, chrono.ChFramed(CRANK_CENTER + vec(CRANK_RADIUS, 0, 0)))
    system.Add(crank_rod)

    rod_piston = chrono.ChLinkLockRevolute()
    rod_piston.SetName("rod piston wrist pin")
    rod_piston.Initialize(piston, rod, chrono.ChFramed(CRANK_CENTER + vec(CRANK_RADIUS + ROD_LENGTH, 0, 0)))
    system.Add(rod_piston)

    piston_guide = chrono.ChLinkLockPrismatic()
    piston_guide.SetName("piston prismatic guide")
    piston_guide.Initialize(
        piston,
        floor,
        chrono.ChFramed(CRANK_CENTER + vec(CRANK_RADIUS + ROD_LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X),
    )
    system.Add(piston_guide)

    guide = chrono.ChBodyEasyBox(2.2, 0.08, 0.08, 1000.0, True, False)
    guide.SetName("piston guide rail visual")
    guide.SetFixed(True)
    guide.SetPos(CRANK_CENTER + vec(CRANK_RADIUS + ROD_LENGTH * 0.65, -0.28, 0))
    set_color(guide, color(0.18, 0.18, 0.18))
    system.Add(guide)

    return system, {
        "floor": floor,
        "crank": crank,
        "rod": rod,
        "piston": piston,
        "motor": motor,
        "crank_rod": crank_rod,
        "rod_piston": rod_piston,
        "piston_guide": piston_guide,
    }


def analytic_piston_x(theta):
    y = CRANK_RADIUS * math.sin(theta)
    along_rod = math.sqrt(max(0.0, ROD_LENGTH * ROD_LENGTH - y * y))
    return CRANK_CENTER.x + CRANK_RADIUS * math.cos(theta) + along_rod


def run_no_vis(duration, step):
    system, items = build_system()
    min_x = items["piston"].GetPos().x
    max_x = min_x
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        x = items["piston"].GetPos().x
        min_x = min(min_x, x)
        max_x = max(max_x, x)

    theta = items["motor"].GetMotorAngle()
    piston_x = items["piston"].GetPos().x
    piston_vx = items["piston"].GetPosDt().x
    expected_x = analytic_piston_x(theta)
    print(
        f"t={system.GetChTime():.4f} crank_angle={theta:+.6f} "
        f"piston_x={piston_x:+.6f} piston_vx={piston_vx:+.6f} "
        f"travel=({min_x:+.6f},{max_x:+.6f}) expected_x={expected_x:+.6f} "
        f"kinematic_error={piston_x - expected_x:+.3e} motor_speed={items['motor'].GetMotorAngleDt():+.6f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono slider-crank mechanism")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.2, 1.4, 3.5), vec(0, 0.55, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "constant speed crank", CRANK_CENTER + vec(-0.55, 0.65, 0), color(0.85, 0.18, 0.08))
        chronoirr.drawLabel3D(vis, "sliding piston", items["piston"].GetPos() + vec(-0.45, 0.38, 0), color(0.08, 0.08, 0.08))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

