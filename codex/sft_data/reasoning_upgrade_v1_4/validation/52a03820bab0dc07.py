import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3
HALF_LENGTH = 2.0
BEND_ANGLE = math.pi / 6.0
INPUT_SPEED = 1.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    sina = math.sin(BEND_ANGLE)
    cosa = math.cos(BEND_ANGLE)
    rot = chrono.QuatFromAngleX(BEND_ANGLE)

    ground = chrono.ChBody()
    ground.SetName("fixed universal joint supports")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.Add(ground)

    support_1 = chrono.ChVisualShapeCylinder(0.30, 0.40)
    support_1.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(support_1, chrono.ChFramed(vec(0, 0, -HALF_LENGTH), chrono.QUNIT))

    seg = chrono.ChLineSegment(
        vec(0, -(HALF_LENGTH - 0.2) * sina, (HALF_LENGTH - 0.2) * cosa),
        vec(0, -(HALF_LENGTH + 0.2) * sina, (HALF_LENGTH + 0.2) * cosa),
    )
    support_2 = chrono.ChVisualShapeCylinder(0.30, seg.GetLength())
    support_2.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(support_2, seg.GetFrame())

    shaft_1 = chrono.ChBody()
    shaft_1.SetName("input shaft")
    shaft_1.SetMass(1.0)
    shaft_1.SetInertiaXX(vec(1, 1, 0.2))
    shaft_1.SetPos(vec(0, 0, -HALF_LENGTH))
    shaft_1.SetRot(chrono.QUNIT)
    shaft_1.EnableCollision(False)
    box_1 = chrono.ChVisualShapeBox(0.30, 0.30, 1.8 * HALF_LENGTH)
    box_1.SetColor(color(0.75, 0.12, 0.05))
    shaft_1.AddVisualShape(box_1)
    cross_1 = chrono.ChVisualShapeCylinder(0.05, 0.45)
    cross_1.SetColor(color(0.95, 0.45, 0.08))
    shaft_1.AddVisualShape(cross_1, chrono.ChFramed(vec(0, 0, HALF_LENGTH), chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddBody(shaft_1)

    shaft_2 = chrono.ChBody()
    shaft_2.SetName("bent output shaft")
    shaft_2.SetMass(1.0)
    shaft_2.SetInertiaXX(vec(1, 1, 0.2))
    shaft_2.SetPos(vec(0, -HALF_LENGTH * sina, HALF_LENGTH * cosa))
    shaft_2.SetRot(rot)
    shaft_2.EnableCollision(False)
    box_2 = chrono.ChVisualShapeBox(0.30, 0.30, 1.8 * HALF_LENGTH)
    box_2.SetColor(color(0.06, 0.25, 0.78))
    shaft_2.AddVisualShape(box_2)
    cross_2 = chrono.ChVisualShapeCylinder(0.05, 0.45)
    cross_2.SetColor(color(0.12, 0.40, 0.92))
    shaft_2.AddVisualShape(cross_2, chrono.ChFramed(vec(0, 0, -HALF_LENGTH), chrono.QuatFromAngleX(chrono.CH_PI_2)))
    system.AddBody(shaft_2)

    motor = chrono.ChLinkMotorRotationAngle()
    motor.SetName("input shaft angle motor")
    motor.Initialize(ground, shaft_1, chrono.ChFramed(vec(0, 0, -HALF_LENGTH), chrono.QUNIT))
    motor.SetAngleFunction(chrono.ChFunctionRamp(0, INPUT_SPEED))
    system.AddLink(motor)

    cylindrical = chrono.ChLinkLockCylindrical()
    cylindrical.SetName("output shaft cylindrical support")
    cylindrical.Initialize(ground, shaft_2, chrono.ChFramed(vec(0, -HALF_LENGTH * sina, HALF_LENGTH * cosa), rot))
    system.AddLink(cylindrical)

    universal = chrono.ChLinkUniversal()
    universal.SetName("central universal joint")
    universal.Initialize(shaft_1, shaft_2, chrono.ChFramed(vec(0, 0, 0), rot))
    system.AddLink(universal)

    return system, {
        "shaft_1": shaft_1,
        "shaft_2": shaft_2,
        "motor": motor,
        "cylindrical": cylindrical,
        "universal": universal,
    }


def expected_universal_ratio(theta):
    s = math.sin(BEND_ANGLE)
    c = math.cos(BEND_ANGLE)
    denom = 1.0 - s * s * math.cos(theta) * math.cos(theta)
    return denom / max(1.0e-12, c)


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    theta = INPUT_SPEED * system.GetChTime()
    omega_1 = items["shaft_1"].GetAngVelLocal().z
    omega_2 = items["shaft_2"].GetAngVelLocal().z
    ratio = omega_2 / omega_1 if abs(omega_1) > 1.0e-12 else 0.0
    expected = expected_universal_ratio(theta)
    print(
        f"t={system.GetChTime():.4f} input_angle={theta:+.6f} bend_angle={BEND_ANGLE:+.6f} "
        f"omega1_z={omega_1:+.6f} omega2_z={omega_2:+.6f} ratio={ratio:+.6f} "
        f"expected_ratio={expected:+.6f} ratio_error={ratio - expected:+.3e}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono universal joint speed transfer")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(3.2, 1.4, -2.2), vec(0, -0.4, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "input shaft", items["shaft_1"].GetPos() + vec(0.2, 0.45, 0), color(0.75, 0.12, 0.05))
        chronoirr.drawLabel3D(vis, "bent output shaft", items["shaft_2"].GetPos() + vec(0.2, 0.45, 0), color(0.06, 0.25, 0.78))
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

