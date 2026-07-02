import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"


STEP = 0.001
HALF_LENGTH = 2.0
BEND_ANGLE = math.pi / 6.0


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
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    hl = HALF_LENGTH
    angle = BEND_ANGLE
    cosa = math.cos(angle)
    sina = math.sin(angle)
    rot = chrono.QuatFromAngleX(angle)

    ground = chrono.ChBody()
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.Add(ground)
    ground.AddVisualShape(chrono.ChVisualShapeCylinder(0.3, 0.4), chrono.ChFramed(vec(0, 0, -hl), chrono.QUNIT))
    seg = chrono.ChLineSegment(vec(0, -(hl - 0.2) * sina, (hl - 0.2) * cosa), vec(0, -(hl + 0.2) * sina, (hl + 0.2) * cosa))
    ground.AddVisualShape(chrono.ChVisualShapeCylinder(0.3, seg.GetLength()), seg.GetFrame())

    shaft_1 = chrono.ChBody()
    shaft_1.SetName("input shaft")
    shaft_1.SetMass(1)
    shaft_1.SetInertiaXX(vec(1, 1, 0.2))
    shaft_1.SetPos(vec(0, 0, -hl))
    shaft_1.EnableCollision(False)
    shaft_1.AddVisualShape(chrono.ChVisualShapeBox(0.3, 0.3, 1.8 * hl))
    cross_1 = chrono.ChVisualShapeCylinder(0.05, 0.4)
    cross_1.SetColor(chrono.ChColor(0.9, 0.4, 0.1))
    shaft_1.AddVisualShape(cross_1, chrono.ChFramed(vec(0, 0, hl), chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddBody(shaft_1)

    shaft_2 = chrono.ChBody()
    shaft_2.SetName("output shaft")
    shaft_2.SetMass(1)
    shaft_2.SetInertiaXX(vec(1, 1, 0.2))
    shaft_2.SetPos(vec(0, -hl * sina, hl * cosa))
    shaft_2.SetRot(rot)
    shaft_2.EnableCollision(False)
    shaft_2.AddVisualShape(chrono.ChVisualShapeBox(0.3, 0.3, 1.8 * hl))
    cross_2 = chrono.ChVisualShapeCylinder(0.05, 0.4)
    cross_2.SetColor(chrono.ChColor(0.2, 0.4, 0.8))
    shaft_2.AddVisualShape(cross_2, chrono.ChFramed(vec(0, 0, -hl), chrono.QuatFromAngleX(chrono.CH_PI_2)))
    system.AddBody(shaft_2)

    motor = chrono.ChLinkMotorRotationAngle()
    motor.Initialize(ground, shaft_1, chrono.ChFramed(vec(0, 0, -hl), chrono.QUNIT))
    motor.SetAngleFunction(chrono.ChFunctionRamp(0, 1))
    system.AddLink(motor)

    cyljoint = chrono.ChLinkLockCylindrical()
    cyljoint.Initialize(ground, shaft_2, chrono.ChFramed(vec(0, -hl * sina, hl * cosa), rot))
    system.AddLink(cyljoint)

    ujoint = chrono.ChLinkUniversal()
    ujoint.Initialize(shaft_1, shaft_2, chrono.ChFramed(vec(0, 0, 0), rot))
    system.AddLink(ujoint)
    return system, {"shaft_1": shaft_1, "shaft_2": shaft_2, "motor": motor, "cyljoint": cyljoint, "ujoint": ujoint}


def run_no_vis(duration, step):
    system, items = build_system()
    max_universal_violation = 0.0
    max_cyl_violation = 0.0
    max_speed_delta = 0.0
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        omega_1 = items["shaft_1"].GetAngVelLocal().z
        omega_2 = items["shaft_2"].GetAngVelLocal().z
        max_speed_delta = max(max_speed_delta, abs(omega_1 - omega_2))
        max_universal_violation = max(max_universal_violation, dyn_norm(items["ujoint"].GetConstraintViolation()))
        max_cyl_violation = max(max_cyl_violation, dyn_norm(items["cyljoint"].GetConstraintViolation()))

    omega_1 = items["shaft_1"].GetAngVelLocal().z
    omega_2 = items["shaft_2"].GetAngVelLocal().z
    print(
        f"t={system.GetChTime():.4f} bend_angle_deg={BEND_ANGLE*180.0/math.pi:+.6f} motor_angle={items['motor'].GetMotorAngle():+.6f} "
        f"omega_local_z=({omega_1:+.6f},{omega_2:+.6f}) speed_delta={abs(omega_1-omega_2):+.6e} max_speed_delta={max_speed_delta:+.6e} "
        f"universal_constraints={items['ujoint'].GetNumConstraintsBilateral()} universal_violation={dyn_norm(items['ujoint'].GetConstraintViolation()):+.3e} "
        f"max_universal_violation={max_universal_violation:+.3e} cylindrical_violation={dyn_norm(items['cyljoint'].GetConstraintViolation()):+.3e} max_cylindrical_violation={max_cyl_violation:+.3e} "
        f"links=(ChLinkMotorRotationAngle,ChLinkLockCylindrical,ChLinkUniversal) ramp_rate=1.0"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 768)
    vis.SetWindowTitle("PyChrono universal joint shafts")
    vis.Initialize()
    vis.AddLogo(chrono.GetChronoDataFile("logo_pychrono_alpha.png"))
    vis.AddSkyBox()
    vis.AddCamera(vec(3, 1, -1.5))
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
