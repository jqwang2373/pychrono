import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"


STEP = 0.001
CRANK_RAD = 0.4
ROD_LENGTH = 1.5
CRANK_SPEED = chrono.CH_PI
CRANK_CENTER = chrono.ChVector3d(-1, 0.5, 0)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def dyn_norm(v):
    if hasattr(v, "Size"):
        return math.sqrt(sum(v.GetItem(i) * v.GetItem(i) for i in range(v.Size())))
    return norm(v)


def build_system():
    system = chrono.ChSystemNSC()

    floor = chrono.ChBodyEasyBox(3, 1, 3, 1000)
    floor.SetName("fixed truss")
    floor.SetPos(vec(0, -0.5, 0))
    floor.SetFixed(True)
    system.Add(floor)

    crank = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, CRANK_RAD, 0.1, 1000)
    crank.SetName("motorized crank")
    crank.SetPos(CRANK_CENTER + vec(0, 0, -0.1))
    crank.SetRot(chrono.Q_ROTATE_Y_TO_Z)
    system.Add(crank)

    rod = chrono.ChBodyEasyBox(ROD_LENGTH, 0.1, 0.1, 1000)
    rod.SetName("connecting rod")
    rod.SetPos(CRANK_CENTER + vec(CRANK_RAD + ROD_LENGTH / 2.0, 0, 0))
    system.Add(rod)

    piston = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.2, 0.3, 1000)
    piston.SetName("sliding piston")
    piston.SetPos(CRANK_CENTER + vec(CRANK_RAD + ROD_LENGTH, 0, 0))
    piston.SetRot(chrono.Q_ROTATE_Y_TO_X)
    system.Add(piston)

    motor = chrono.ChLinkMotorRotationSpeed()
    motor.Initialize(crank, floor, chrono.ChFramed(CRANK_CENTER))
    motor.SetMotorFunction(chrono.ChFunctionConst(CRANK_SPEED))
    system.Add(motor)

    joint_a = chrono.ChLinkLockRevolute()
    joint_a.Initialize(rod, crank, chrono.ChFramed(CRANK_CENTER + vec(CRANK_RAD, 0, 0)))
    system.Add(joint_a)

    joint_b = chrono.ChLinkLockRevolute()
    joint_b.Initialize(piston, rod, chrono.ChFramed(CRANK_CENTER + vec(CRANK_RAD + ROD_LENGTH, 0, 0)))
    system.Add(joint_b)

    joint_c = chrono.ChLinkLockPrismatic()
    joint_c.Initialize(piston, floor, chrono.ChFramed(CRANK_CENTER + vec(CRANK_RAD + ROD_LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.Add(joint_c)
    return system, {"floor": floor, "crank": crank, "rod": rod, "piston": piston, "motor": motor, "joint_a": joint_a, "joint_b": joint_b, "joint_c": joint_c}


def run_no_vis(duration, step):
    system, items = build_system()
    min_piston_x = items["piston"].GetPos().x
    max_piston_x = items["piston"].GetPos().x
    max_prismatic_violation = 0.0
    samples = 0
    angle_samples = []
    piston_samples = []
    speed_samples = []
    while system.GetChTime() < duration - 1e-14:
        angle_samples.append(items["motor"].GetMotorAngle())
        piston_samples.append(items["piston"].GetPos().x)
        speed_samples.append(items["piston"].GetPosDt().x)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        samples += 1
        piston_x = items["piston"].GetPos().x
        min_piston_x = min(min_piston_x, piston_x)
        max_piston_x = max(max_piston_x, piston_x)
        max_prismatic_violation = max(max_prismatic_violation, dyn_norm(items["joint_c"].GetConstraintViolation()))

    angle = items["motor"].GetMotorAngle()
    piston = items["piston"]
    print(
        f"t={system.GetChTime():.4f} motor_angle={angle:+.6f} motor_speed={CRANK_SPEED:+.6f} "
        f"piston_x={piston.GetPos().x:+.6f} piston_vx={piston.GetPosDt().x:+.6f} piston_travel={max_piston_x-min_piston_x:+.6f} "
        f"min_piston_x={min_piston_x:+.6f} max_piston_x={max_piston_x:+.6f} samples={samples} plotted_samples={len(angle_samples)} "
        f"prismatic_violation={dyn_norm(items['joint_c'].GetConstraintViolation()):+.3e} max_prismatic_violation={max_prismatic_violation:+.3e} "
        f"joints=(motor,revoluteA,revoluteB,prismaticC) crank_radius={CRANK_RAD:+.6f} rod_length={ROD_LENGTH:+.6f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 768)
    vis.SetWindowTitle("PyChrono slider crank plot diagnostics")
    vis.Initialize()
    vis.AddLogo(chrono.GetChronoDataFile("logo_pychrono_alpha.png"))
    vis.AddSkyBox()
    vis.AddCamera(vec(1, 1, 3), vec(0, 1, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
