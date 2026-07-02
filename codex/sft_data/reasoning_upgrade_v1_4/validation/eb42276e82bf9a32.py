import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "nl2api_precise"


RAD_A = 2.0
RAD_B = 4.0
RAD_C = 2.0 * RAD_B + RAD_A
RAD_D = 5.0
RAD_E = 2.0
MOTOR_SPEED = 6.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def axis_z_speed(body):
    return body.GetAngVelParent().z


def yaw_z(body):
    q = body.GetRot()
    return math.atan2(2.0 * (q.e0 * q.e3 + q.e1 * q.e2), 1.0 - 2.0 * (q.e2 * q.e2 + q.e3 * q.e3))


class MutableSegment:
    def __init__(self, system, name, tint):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetThickness(5)
        self.shape.SetColor(tint)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, start, end):
        self.shape.SetLineGeometry(chrono.ChLineSegment(start, end))
        self.body.UpdateVisualModel()


def make_cylinder(system, name, axis, radius, width, pos, rot, tint):
    body = chrono.ChBodyEasyCylinder(axis, radius, width, 1000.0, True, False)
    body.SetName(name)
    body.SetPos(pos)
    body.SetRot(rot)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    truss = chrono.ChBodyEasyBox(20, 10, 2, 1000.0, True, False)
    truss.SetName("gear train fixed truss")
    truss.SetFixed(True)
    truss.SetPos(vec(0, 0, 3))
    truss.GetVisualShape(0).SetColor(color(0.58, 0.58, 0.62))
    truss.GetVisualShape(0).SetOpacity(0.22)
    system.AddBody(truss)

    train = chrono.ChBodyEasyBox(8, 1.5, 1.0, 1000.0, True, False)
    train.SetName("epicyclic carrier bar")
    train.SetPos(vec(3, 0, 0))
    train.GetVisualShape(0).SetColor(color(0.20, 0.45, 0.84))
    train.GetVisualShape(0).SetOpacity(0.65)
    system.AddBody(train)
    carrier_joint = chrono.ChLinkLockRevolute()
    carrier_joint.SetName("carrier revolute joint")
    carrier_joint.Initialize(truss, train, chrono.ChFramed(vec(0, 0, 0), chrono.QUNIT))
    system.AddLink(carrier_joint)

    gear_a = make_cylinder(system, "driven gear A", chrono.ChAxis_Y, RAD_A, 0.5, vec(0, 0, -1), chrono.QuatFromAngleX(math.pi / 2), color(0.92, 0.30, 0.20))
    gear_b = make_cylinder(system, "planet gear B", chrono.ChAxis_Y, RAD_B, 0.4, vec(RAD_A + RAD_B, 0, -1), chrono.QuatFromAngleX(math.pi / 2), color(0.12, 0.54, 0.84))
    gear_d = make_cylinder(system, "side bevel gear D", chrono.ChAxis_Y, RAD_D, 0.8, vec(-10, 0, -9), chrono.QuatFromAngleZ(math.pi / 2), color(0.84, 0.62, 0.12))
    pulley_e = make_cylinder(system, "side pulley E", chrono.ChAxis_Y, RAD_E, 0.8, vec(-10, -11, -9), chrono.QuatFromAngleZ(math.pi / 2), color(0.12, 0.64, 0.32))

    gear_b_joint = chrono.ChLinkLockRevolute()
    gear_b_joint.SetName("planet gear revolute joint")
    gear_b_joint.Initialize(gear_b, train, chrono.ChFramed(vec(RAD_A + RAD_B, 0, 0), chrono.QUNIT))
    system.AddLink(gear_b_joint)

    joint_d = chrono.ChLinkLockRevolute()
    joint_d.SetName("side gear D revolute joint")
    joint_d.Initialize(gear_d, truss, chrono.ChFramed(vec(-10, 0, -9), chrono.QuatFromAngleY(math.pi / 2)))
    system.AddLink(joint_d)

    joint_e = chrono.ChLinkLockRevolute()
    joint_e.SetName("side pulley E revolute joint")
    joint_e.Initialize(pulley_e, truss, chrono.ChFramed(vec(-10, -11, -9), chrono.QuatFromAngleY(math.pi / 2)))
    system.AddLink(joint_e)

    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("constant speed drive on gear A")
    motor.Initialize(gear_a, truss, chrono.ChFramed(vec(0, 0, 0), chrono.QUNIT))
    motor.SetSpeedFunction(chrono.ChFunctionConst(MOTOR_SPEED))
    system.AddLink(motor)

    gear_ab = chrono.ChLinkLockGear()
    gear_ab.SetName("external gear A-B")
    gear_ab.Initialize(gear_a, gear_b, chrono.ChFramed())
    gear_ab.SetFrameShaft1(chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleX(-math.pi / 2)))
    gear_ab.SetFrameShaft2(chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleX(-math.pi / 2)))
    gear_ab.SetTransmissionRatio(RAD_A / RAD_B)
    gear_ab.SetEnforcePhase(True)
    system.AddLink(gear_ab)

    gear_bc = chrono.ChLinkLockGear()
    gear_bc.SetName("internal ring gear B-C")
    gear_bc.Initialize(gear_b, truss, chrono.ChFramed())
    gear_bc.SetFrameShaft1(chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleX(-math.pi / 2)))
    gear_bc.SetFrameShaft2(chrono.ChFramed(vec(0, 0, -4), chrono.QUNIT))
    gear_bc.SetTransmissionRatio(RAD_B / RAD_C)
    gear_bc.SetEpicyclic(True)
    system.AddLink(gear_bc)

    gear_ad = chrono.ChLinkLockGear()
    gear_ad.SetName("bevel gear A-D")
    gear_ad.Initialize(gear_a, gear_d, chrono.ChFramed())
    gear_ad.SetFrameShaft1(chrono.ChFramed(vec(0, -7, 0), chrono.QuatFromAngleX(-math.pi / 2)))
    gear_ad.SetFrameShaft2(chrono.ChFramed(vec(0, -7, 0), chrono.QuatFromAngleX(-math.pi / 2)))
    gear_ad.SetTransmissionRatio(1.0)
    system.AddLink(gear_ad)

    pulley_de = chrono.ChLinkLockPulley()
    pulley_de.SetName("synchronous belt D-E")
    pulley_de.Initialize(gear_d, pulley_e, chrono.ChFramed())
    pulley_de.SetFrameShaft1(chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleX(-math.pi / 2)))
    pulley_de.SetFrameShaft2(chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleX(-math.pi / 2)))
    pulley_de.SetRadius1(RAD_D)
    pulley_de.SetRadius2(RAD_E)
    pulley_de.SetEnforcePhase(True)
    system.AddLink(pulley_de)

    belt_top = MutableSegment(system, "synchronous belt top span", color(0.02, 0.02, 0.02))
    belt_bottom = MutableSegment(system, "synchronous belt bottom span", color(0.02, 0.02, 0.02))
    system.SetTimestepperType(chrono.ChTimestepper.Type_EULER_IMPLICIT_PROJECTED)
    items = {
        "truss": truss,
        "train": train,
        "gear_a": gear_a,
        "gear_b": gear_b,
        "gear_d": gear_d,
        "pulley_e": pulley_e,
        "motor": motor,
        "gear_ab": gear_ab,
        "gear_bc": gear_bc,
        "gear_ad": gear_ad,
        "pulley_de": pulley_de,
        "belt_top": belt_top,
        "belt_bottom": belt_bottom,
    }
    update_visuals(items)
    return system, items


def update_visuals(items):
    pulley = items["pulley_de"]
    items["belt_top"].update(pulley.GetBeltUpPos1(), pulley.GetBeltUpPos2())
    items["belt_bottom"].update(pulley.GetBeltBottomPos1(), pulley.GetBeltBottomPos2())


def simulate(duration, step):
    system, items = build_system()
    max_carrier_speed = 0.0
    max_belt_speed = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(items)
        max_carrier_speed = max(max_carrier_speed, items["train"].GetAngVelParent().Length())
        max_belt_speed = max(max_belt_speed, abs(axis_z_speed(items["gear_d"]) * RAD_D), abs(axis_z_speed(items["pulley_e"]) * RAD_E))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(items)
    max_carrier_speed = max(max_carrier_speed, items["train"].GetAngVelParent().Length())
    max_belt_speed = max(max_belt_speed, abs(axis_z_speed(items["gear_d"]) * RAD_D), abs(axis_z_speed(items["pulley_e"]) * RAD_E))
    return system, items, max_carrier_speed, max_belt_speed


def print_state(system, items, max_carrier_speed, max_belt_speed):
    wa = axis_z_speed(items["gear_a"])
    wb = axis_z_speed(items["gear_b"])
    wd = axis_z_speed(items["gear_d"])
    we = axis_z_speed(items["pulley_e"])
    carrier = yaw_z(items["train"])
    belt_up = (items["pulley_de"].GetBeltUpPos2() - items["pulley_de"].GetBeltUpPos1()).Length()
    belt_bottom = (items["pulley_de"].GetBeltBottomPos2() - items["pulley_de"].GetBeltBottomPos1()).Length()
    print(
        f"t={system.GetChTime():.4f} omega=({wa:+.8f},{wb:+.8f},{wd:+.8f},{we:+.8f}) "
        f"ratios=(AB_target={RAD_A / RAD_B:.6f},BC_target={RAD_B / RAD_C:.6f},DE_radii={RAD_D:.3f}/{RAD_E:.3f}) "
        f"carrier_angle={carrier:+.8f} carrier_speed={items['train'].GetAngVelParent().Length():+.8f} "
        f"max_carrier_speed={max_carrier_speed:+.8f} belt_spans=({belt_up:.8f},{belt_bottom:.8f}) "
        f"max_belt_speed={max_belt_speed:+.8f} motor_speed={MOTOR_SPEED:.3f} bodies={system.GetNumBodies()} "
        f"visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, items = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono gear and pulley constraints")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(12, 15, -20), vec(0, 0, -2))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

