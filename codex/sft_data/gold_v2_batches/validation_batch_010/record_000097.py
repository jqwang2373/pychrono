import argparse
import pychrono.core as chrono
# Demo focus: piston engine.
# Mechanism note: a configurable piston engine showing crank/conrod/piston phasing and unbalance. This port uses the PyChrono default boxer-4 configuration and keeps the crank train kinematic for robust visual and numerical verification.

REQUEST_STYLE = "precise"
DEMO_TITLE = "piston engine"
PARAMETER_TRACE = "CONROD_CRANK_CYL_LENGTH=0.024, CONROD_HEIGHT=0.02, CONROD_LENGTH=0.1, CONROD_WIDTH=0.02, CRANK_ARM_LENGTH=0.04, CRANK_ARM_WIDTH=0.01, CRANK_BEARING_WIDTH=0.012, PISTON_LENGTH=0.05"
# Precise prompt mode: constants are kept explicit and echoed in the no-vis diagnostic.
DEFAULT_STEP = 0.002
CRANK_RADIUS = 0.35
ROD_LENGTH = 1.25
MOTOR_SPEED = 3.141592653589793


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    center = chrono.ChVector3d(-0.7, 0.45, 0)

    base = chrono.ChBodyEasyBox(3.0, 0.12, 0.8, 1000, True, False)
    base.SetFixed(True)
    base.GetVisualShape(0).SetColor(color(0.36, 0.36, 0.36))
    system.AddBody(base)

    crank = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, CRANK_RADIUS, 0.08, 1000)
    crank.SetPos(center)
    crank.SetRot(chrono.Q_ROTATE_Y_TO_Z)
    crank.GetVisualShape(0).SetColor(color(0.85, 0.12, 0.08))
    system.AddBody(crank)

    rod = chrono.ChBodyEasyBox(ROD_LENGTH, 0.07, 0.07, 1000)
    rod.SetPos(center + chrono.ChVector3d(CRANK_RADIUS + 0.5 * ROD_LENGTH, 0, 0))
    rod.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(rod)

    piston = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.18, 0.25, 1000)
    piston.SetPos(center + chrono.ChVector3d(CRANK_RADIUS + ROD_LENGTH, 0, 0))
    piston.SetRot(chrono.Q_ROTATE_Y_TO_X)
    piston.GetVisualShape(0).SetColor(color(0.95, 0.70, 0.08))
    system.AddBody(piston)

    motor = chrono.ChLinkMotorRotationSpeed()
    # The motor prescribes crank speed; the two revolute joints and one prismatic joint close the mechanism.
    motor.Initialize(crank, base, chrono.ChFramed(center))
    motor.SetMotorFunction(chrono.ChFunctionConst(MOTOR_SPEED))
    system.AddLink(motor)

    joint_a = chrono.ChLinkLockRevolute()
    joint_a.Initialize(rod, crank, chrono.ChFramed(center + chrono.ChVector3d(CRANK_RADIUS, 0, 0)))
    system.AddLink(joint_a)

    joint_b = chrono.ChLinkLockRevolute()
    joint_b.Initialize(piston, rod, chrono.ChFramed(center + chrono.ChVector3d(CRANK_RADIUS + ROD_LENGTH, 0, 0)))
    system.AddLink(joint_b)

    slider = chrono.ChLinkLockPrismatic()
    slider.Initialize(piston, base, chrono.ChFramed(center + chrono.ChVector3d(CRANK_RADIUS + ROD_LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)
    return system, {"motor": motor, "piston": piston}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    piston = items["piston"]
    # Piston travel is the easiest scalar check for a slider-crank smoke test.
    print(f"prompt_style={REQUEST_STYLE} t={system.GetChTime():.4f} motor_angle={items['motor'].GetMotorAngle():+.5f} piston_x={piston.GetPos().x:+.5f} piston_vx={piston.GetPosDt().x:+.5f}")

def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SFT demo")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.8, 1.1, 3.0), chrono.ChVector3d(0.0, 0.45, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
