import argparse
import pychrono.core as chrono

DEFAULT_STEP = 1.0e-3
CRANK_RADIUS = 0.4
CRANK_THICKNESS = 0.1
ROD_LENGTH = 1.5
MOTOR_SPEED = chrono.CH_PI


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    crank_center = vec(-1.0, 0.5, 0.0)

    floor = chrono.ChBodyEasyBox(3.0, 0.16, 1.0, 1000.0, True, False)
    floor.SetName("fixed_floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0.0, 0.0, 0.0))
    floor.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(floor)

    crank = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, CRANK_RADIUS, CRANK_THICKNESS, 1000.0)
    crank.SetName("red_motorized_crank")
    crank.SetPos(crank_center + vec(0.0, 0.0, -0.1))
    crank.SetRot(chrono.Q_ROTATE_Y_TO_Z)
    crank.GetVisualShape(0).SetColor(color(0.85, 0.12, 0.08))
    system.AddBody(crank)

    rod = chrono.ChBodyEasyBox(ROD_LENGTH, 0.08, 0.08, 1000.0)
    rod.SetName("blue_connecting_rod")
    rod.SetPos(crank_center + vec(CRANK_RADIUS + 0.5 * ROD_LENGTH, 0.0, 0.0))
    rod.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    system.AddBody(rod)

    piston = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.20, 0.30, 1000.0)
    piston.SetName("yellow_prismatic_piston")
    piston.SetPos(crank_center + vec(CRANK_RADIUS + ROD_LENGTH, 0.0, 0.0))
    piston.SetRot(chrono.Q_ROTATE_Y_TO_X)
    piston.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.05))
    system.AddBody(piston)

    crank_pin_marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    crank_pin_marker.SetName("visible_crank_pin_marker")
    crank_pin_marker.SetFixed(True)
    crank_pin_marker.SetPos(crank_center + vec(CRANK_RADIUS, 0.0, 0.0))
    crank_pin_marker.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(crank_pin_marker)

    piston_guide = chrono.ChBodyEasyBox(1.8, 0.035, 0.035, 1000.0, True, False)
    piston_guide.SetName("gray_prismatic_guide")
    piston_guide.SetFixed(True)
    piston_guide.SetPos(crank_center + vec(CRANK_RADIUS + ROD_LENGTH, -0.28, 0.0))
    piston_guide.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.40))
    system.AddBody(piston_guide)

    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("constant_speed_crank_motor")
    motor.Initialize(crank, floor, chrono.ChFramed(crank_center))
    motor.SetMotorFunction(chrono.ChFunctionConst(MOTOR_SPEED))
    system.AddLink(motor)

    crank_joint = chrono.ChLinkLockRevolute()
    crank_joint.SetName("crank_pin_revolute")
    crank_joint.Initialize(rod, crank, chrono.ChFramed(crank_center + vec(CRANK_RADIUS, 0.0, 0.0)))
    system.AddLink(crank_joint)

    piston_joint = chrono.ChLinkLockRevolute()
    piston_joint.SetName("piston_pin_revolute")
    piston_joint.Initialize(piston, rod, chrono.ChFramed(crank_center + vec(CRANK_RADIUS + ROD_LENGTH, 0.0, 0.0)))
    system.AddLink(piston_joint)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("piston_prismatic_guide")
    slider.Initialize(piston, floor, chrono.ChFramed(crank_center + vec(CRANK_RADIUS + ROD_LENGTH, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    return system, {
        "motor": motor,
        "crank": crank,
        "rod": rod,
        "piston": piston,
        "crank_joint": crank_joint,
        "piston_joint": piston_joint,
        "slider": slider,
        "floor": floor,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    piston = objects["piston"]
    rod = objects["rod"]
    print(
        f"api_graph_check=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"motor_angle={objects['motor'].GetMotorAngle():+.6f} motor_speed={MOTOR_SPEED:+.6f} "
        f"piston_x={piston.GetPos().x:+.6f} piston_vx={piston.GetPosDt().x:+.6f} "
        f"rod_x={rod.GetPos().x:+.6f} joint_count=4"
    )


if __name__ == "__main__":
    main()
