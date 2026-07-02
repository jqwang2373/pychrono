import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3
RAD_A = 2.0
RAD_B = 4.0
RAD_C = 2.0 * RAD_B + RAD_A
RAD_D = 5.0
MOTOR_SPEED = 6.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_cylinder(system, name, radius, thickness, pos, rot, tint, mat):
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, radius, thickness, 1000.0, True, False, mat)
    body.SetName(name)
    body.SetPos(pos)
    body.SetRot(rot)
    body.GetVisualShape(0).SetColor(tint)
    system.Add(body)
    return body


def vector_norm(values):
    return math.sqrt(sum(float(values[i]) * float(values[i]) for i in range(values.Size())))


def axis_speed(body, axis):
    w = body.GetAngVelParent()
    return w.x * axis.x + w.y * axis.y + w.z * axis.z


def build_system():
    system = chrono.ChSystemNSC()
    system.SetTimestepperType(chrono.ChTimestepper.Type_EULER_IMPLICIT_PROJECTED)

    mat = chrono.ChContactMaterialNSC()

    truss = chrono.ChBodyEasyBox(20, 10, 2, 1000.0, True, False, mat)
    truss.SetName("fixed gear train truss")
    truss.SetFixed(True)
    truss.SetPos(vec(0, 0, 3))
    truss.GetVisualShape(0).SetColor(color(0.36, 0.36, 0.36))
    system.Add(truss)

    carrier = chrono.ChBodyEasyBox(8, 1.5, 1.0, 1000.0, True, False, mat)
    carrier.SetName("epicyclic carrier bar")
    carrier.SetPos(vec(3, 0, 0))
    carrier.GetVisualShape(0).SetColor(color(0.25, 0.55, 0.78))
    system.Add(carrier)

    carrier_revolute = chrono.ChLinkLockRevolute()
    carrier_revolute.SetName("carrier revolute on truss")
    carrier_revolute.Initialize(truss, carrier, chrono.ChFramed(vec(0, 0, 0), chrono.QUNIT))
    system.AddLink(carrier_revolute)

    gear_a = make_cylinder(
        system,
        "motorized gear A",
        RAD_A,
        0.5,
        vec(0, 0, -1),
        chrono.QuatFromAngleX(math.pi / 2),
        color(0.85, 0.25, 0.35),
        mat,
    )
    shaft_visual = chrono.ChVisualShapeCylinder(RAD_A * 0.4, 13.0)
    shaft_visual.SetColor(color(0.18, 0.18, 0.18))
    gear_a.AddVisualShape(shaft_visual, chrono.ChFramed(vec(0, 3.5, 0), chrono.QuatFromAngleX(chrono.CH_PI_2)))

    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("gear A speed motor")
    motor.Initialize(gear_a, truss, chrono.ChFramed(vec(0, 0, 0), chrono.QUNIT))
    motor.SetSpeedFunction(chrono.ChFunctionConst(MOTOR_SPEED))
    system.AddLink(motor)

    gear_b = make_cylinder(
        system,
        "planet gear B",
        RAD_B,
        0.4,
        vec(RAD_A + RAD_B, 0, -1),
        chrono.QuatFromAngleX(math.pi / 2),
        color(0.30, 0.55, 0.95),
        mat,
    )
    gear_b_revolute = chrono.ChLinkLockRevolute()
    gear_b_revolute.SetName("gear B revolute on carrier")
    gear_b_revolute.Initialize(gear_b, carrier, chrono.ChFramed(vec(RAD_A + RAD_B, 0, 0), chrono.QUNIT))
    system.AddLink(gear_b_revolute)

    gear_ab = chrono.ChLinkLockGear()
    gear_ab.SetName("external gear A to B")
    gear_ab.Initialize(gear_a, gear_b, chrono.ChFramed())
    gear_ab.SetFrameShaft1(chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleX(-math.pi / 2)))
    gear_ab.SetFrameShaft2(chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleX(-math.pi / 2)))
    gear_ab.SetTransmissionRatio(RAD_A / RAD_B)
    gear_ab.SetEnforcePhase(True)
    system.AddLink(gear_ab)

    gear_bc = chrono.ChLinkLockGear()
    gear_bc.SetName("internal gear B to fixed ring C")
    gear_bc.Initialize(gear_b, truss, chrono.ChFramed())
    gear_bc.SetFrameShaft1(chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleX(-math.pi / 2)))
    gear_bc.SetFrameShaft2(chrono.ChFramed(vec(0, 0, -4), chrono.QUNIT))
    gear_bc.SetTransmissionRatio(RAD_B / RAD_C)
    gear_bc.SetEpicyclic(True)
    system.AddLink(gear_bc)

    gear_d = make_cylinder(
        system,
        "bevel gear D and pulley sheave",
        RAD_D,
        0.8,
        vec(-10, 0, -9),
        chrono.QuatFromAngleZ(math.pi / 2),
        color(0.80, 0.65, 0.18),
        mat,
    )
    gear_d_revolute = chrono.ChLinkLockRevolute()
    gear_d_revolute.SetName("gear D revolute on truss")
    gear_d_revolute.Initialize(gear_d, truss, chrono.ChFramed(vec(-10, 0, -9), chrono.QuatFromAngleY(math.pi / 2)))
    system.AddLink(gear_d_revolute)

    gear_ad = chrono.ChLinkLockGear()
    gear_ad.SetName("bevel gear A to D")
    gear_ad.Initialize(gear_a, gear_d, chrono.ChFramed())
    gear_ad.SetFrameShaft1(chrono.ChFramed(vec(0, -7, 0), chrono.QuatFromAngleX(-math.pi / 2)))
    gear_ad.SetFrameShaft2(chrono.ChFramed(vec(0, -7, 0), chrono.QuatFromAngleX(-math.pi / 2)))
    gear_ad.SetTransmissionRatio(1.0)
    system.AddLink(gear_ad)

    return system, {
        "truss": truss,
        "carrier": carrier,
        "gear_a": gear_a,
        "gear_b": gear_b,
        "gear_d": gear_d,
        "motor": motor,
        "gear_ab": gear_ab,
        "gear_bc": gear_bc,
        "gear_ad": gear_ad,
    }


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    omega_a = items["motor"].GetMotorAngleDt()
    omega_carrier = axis_speed(items["carrier"], vec(0, 0, 1))
    omega_b = axis_speed(items["gear_b"], vec(0, 0, 1))
    omega_d = axis_speed(items["gear_d"], vec(1, 0, 0))
    gear_ab_c = vector_norm(items["gear_ab"].GetConstraintViolation())
    gear_bc_c = vector_norm(items["gear_bc"].GetConstraintViolation())
    gear_ad_c = vector_norm(items["gear_ad"].GetConstraintViolation())
    bevel_error = omega_d - omega_a
    print(
        f"t={system.GetChTime():.4f} motor_angle={items['motor'].GetMotorAngle():+.6f} omega_a={omega_a:+.6f} "
        f"omega_carrier={omega_carrier:+.6f} omega_b={omega_b:+.6f} omega_d={omega_d:+.6f} bevel_error={bevel_error:+.3e} "
        f"constraint_norms=(AB {gear_ab_c:.3e}, BC {gear_bc_c:.3e}, AD {gear_ad_c:.3e}) "
        f"ratios=(AB {items['gear_ab'].GetTransmissionRatio():.3f}, BC {items['gear_bc'].GetTransmissionRatio():.3f}, "
        f"AD {items['gear_ad'].GetTransmissionRatio():.3f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono gear constraints")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(12, 15, -20), vec(0, 0, -4))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "gear constraints, no tooth collision", vec(-5.0, 3.4, -2.0), color(0.05, 0.05, 0.05))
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

