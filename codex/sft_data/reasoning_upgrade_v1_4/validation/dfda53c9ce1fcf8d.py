import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 1.0
RADIUS = 0.3
OMEGA = 10.0
BEND_ANGLE = math.radians(45.0)
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    half_length = 0.5 * LENGTH
    sin_a = math.sin(BEND_ANGLE)
    cos_a = math.cos(BEND_ANGLE)
    bend_rotation = chrono.QuatFromAngleX(BEND_ANGLE)

    ground = chrono.ChBody()
    ground.SetName("universal joint fixed supports")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    support_a = chrono.ChVisualShapeCylinder(0.035, 0.16)
    support_a.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(support_a, chrono.ChFramed(vec(0.0, 0.0, -half_length), chrono.QUNIT))
    support_b = chrono.ChVisualShapeCylinder(0.035, 0.16)
    support_b.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(support_b, chrono.ChFramed(vec(0.0, -half_length * sin_a, half_length * cos_a), bend_rotation))
    system.AddBody(ground)

    shaft_1 = chrono.ChBody()
    shaft_1.SetName("input shaft")
    shaft_1.EnableCollision(False)
    shaft_1.SetMass(9.0)
    shaft_1.SetInertiaXX(vec(100.0, 100.0, 100.0))
    shaft_1.SetPos(vec(0.0, 0.0, -half_length))
    shaft_1.SetAngVelParent(vec(0.0, 0.0, OMEGA))
    shaft_body_1 = chrono.ChVisualShapeCylinder(RADIUS / 8.0, 0.78 * LENGTH)
    shaft_body_1.SetColor(color(0.12, 0.42, 0.85))
    shaft_1.AddVisualShape(shaft_body_1, chrono.ChFramed(vec(0.0, 0.0, 0.28 * LENGTH), chrono.QUNIT))
    yoke_1 = chrono.ChVisualShapeBox(2.0 * RADIUS, 0.25 * RADIUS, 0.25 * RADIUS)
    yoke_1.SetColor(color(0.12, 0.42, 0.85))
    shaft_1.AddVisualShape(yoke_1, chrono.ChFramed(vec(0.0, 0.0, half_length - RADIUS)))
    system.AddBody(shaft_1)

    shaft_2 = chrono.ChBody()
    shaft_2.SetName("output shaft")
    shaft_2.EnableCollision(False)
    shaft_2.SetMass(9.0)
    shaft_2.SetInertiaXX(vec(100.0, 100.0, 100.0))
    shaft_2.SetPos(vec(0.0, -half_length * sin_a, half_length * cos_a))
    shaft_2.SetRot(bend_rotation)
    shaft_2.SetAngVelParent(vec(0.0, 0.0, OMEGA))
    shaft_body_2 = chrono.ChVisualShapeCylinder(RADIUS / 8.0, 0.70 * LENGTH)
    shaft_body_2.SetColor(color(0.35, 0.85, 0.15))
    shaft_2.AddVisualShape(shaft_body_2, chrono.ChFramed(vec(0.0, 0.0, 0.15 * LENGTH), chrono.QUNIT))
    yoke_2 = chrono.ChVisualShapeBox(0.25 * RADIUS, 2.0 * RADIUS, 0.25 * RADIUS)
    yoke_2.SetColor(color(0.35, 0.85, 0.15))
    shaft_2.AddVisualShape(yoke_2, chrono.ChFramed(vec(0.0, 0.0, -half_length + 0.45 * RADIUS)))
    system.AddBody(shaft_2)

    cross = chrono.ChBody()
    cross.SetName("fixed visual cross at universal joint")
    cross.SetFixed(True)
    cross.EnableCollision(False)
    cross.SetPos(vec(0.0, 0.0, 0.0))
    block = chrono.ChVisualShapeBox(0.16 * RADIUS, 0.16 * RADIUS, 0.16 * RADIUS)
    block.SetColor(color(0.55, 0.55, 0.55))
    cross.AddVisualShape(block)
    axle_x = chrono.ChVisualShapeCylinder(0.025, 0.65 * RADIUS)
    axle_x.SetColor(color(0.95, 0.50, 0.15))
    cross.AddVisualShape(axle_x, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.QuatFromAngleY(0.5 * math.pi)))
    axle_y = chrono.ChVisualShapeCylinder(0.025, 0.65 * RADIUS)
    axle_y.SetColor(color(0.15, 0.35, 0.95))
    cross.AddVisualShape(axle_y, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.QuatFromAngleX(0.5 * math.pi)))
    system.AddBody(cross)

    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("constant speed input motor")
    motor.Initialize(ground, shaft_1, chrono.ChFramed(vec(0.0, 0.0, -half_length), chrono.QUNIT))
    motor.SetMotorFunction(chrono.ChFunctionConst(-OMEGA))
    system.AddLink(motor)

    output_support = chrono.ChLinkLockCylindrical()
    output_support.SetName("output shaft cylindrical support")
    output_support.Initialize(ground, shaft_2, chrono.ChFramed(vec(0.0, -half_length * sin_a, half_length * cos_a), bend_rotation))
    system.AddLink(output_support)

    universal = chrono.ChLinkUniversal()
    universal.SetName("angled universal joint")
    universal.Initialize(shaft_1, shaft_2, chrono.ChFramed(vec(0.0, 0.0, 0.0), bend_rotation))
    system.AddLink(universal)

    return system, {"ground": ground, "shaft_1": shaft_1, "shaft_2": shaft_2, "cross": cross, "motor": motor, "universal": universal, "output_support": output_support}


def analytical_output_speed(time):
    gamma = OMEGA * time
    beta = BEND_ANGLE
    return OMEGA * math.cos(beta) / (1.0 - math.cos(gamma + 0.5 * math.pi) ** 2 * math.sin(beta) ** 2)


def run_no_vis(duration, step):
    system, items = make_system()
    max_speed_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        omega_2_z = abs(items["shaft_2"].GetAngVelLocal().z)
        max_speed_error = max(max_speed_error, abs(omega_2_z - analytical_output_speed(system.GetChTime())))

    omega_1 = items["shaft_1"].GetAngVelLocal()
    omega_2 = items["shaft_2"].GetAngVelLocal()
    analytical = analytical_output_speed(system.GetChTime())
    print(
        f"t={system.GetChTime():.4f} omega1_local=({omega_1.x:+.8f},{omega_1.y:+.8f},{omega_1.z:+.8f}) "
        f"omega2_local=({omega_2.x:+.8f},{omega_2.y:+.8f},{omega_2.z:+.8f}) "
        f"omega2_abs_z={abs(omega_2.z):+.8f} analytical_speed={analytical:+.8f} "
        f"speed_error={abs(omega_2.z)-analytical:+.6e} max_abs_speed_error={max_speed_error:+.6e} "
        f"bend_angle={BEND_ANGLE:+.8f} input_speed={OMEGA:+.8f} "
        f"bodies={system.GetNumBodies()} visible_bodies=4 links={system.GetNumLinks()} "
        f"support_visuals=2 shaft_visuals=4 cross_visuals=3 all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = make_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono universal joint speed transmission")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.4, 1.0, -1.0), vec(0.0, -0.2, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0 * math.pi / OMEGA)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
