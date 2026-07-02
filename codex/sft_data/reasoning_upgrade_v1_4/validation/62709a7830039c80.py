import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

R_WHEEL = 0.4
W_WHEEL = 0.1
RHO_WHEEL = 500.0
L_CAR = 3.0
W_CAR = 2.0
H_CAR = R_WHEEL
M_CAR = 500.0
R_STEERING = 5.0
DRIVE_TORQUE = -200.0
DRIVE_END = 4.0
STEP = 2.0e-3


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_material(friction=0.8, restitution=0.02):
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(friction)
    material.SetRestitution(restitution)
    material.SetKn(1.0e5)
    material.SetGn(1.0e3)
    material.SetKt(1.0e5)
    material.SetGt(1.0e3)
    return material


def axis_quat(axis):
    axis_v = vec(axis.x, axis.y, axis.z)
    axis_v.Normalize()
    z_axis = vec(0, 0, 1)
    dot = max(-1.0, min(1.0, z_axis.Dot(axis_v)))
    cross = z_axis.Cross(axis_v)
    if cross.Length() < 1.0e-12:
        return chrono.QUNIT if dot > 0 else chrono.QuatFromAngleX(math.pi)
    cross.Normalize()
    return chrono.QuatFromAngleAxis(math.acos(dot), cross)


def wheel_offset(index):
    dx = -0.5 * W_CAR
    dy = -0.5 * L_CAR
    if index > 1:
        dy *= -1.0
    if index == 1 or index == 3:
        dx *= -1.0
    return vec(dx, dy, 0.0)


def steering_angle(index):
    if index == 2:
        return math.atan(L_CAR / R_STEERING)
    if index == 3:
        return math.atan(L_CAR / (W_CAR + R_STEERING))
    return 0.0


def add_wheel_visuals(wheel, tint):
    wheel.GetVisualShape(0).SetColor(tint)
    hub_marker = chrono.ChVisualShapeSphere(0.105)
    hub_marker.SetColor(tint)
    wheel.AddVisualShape(hub_marker)
    for angle, stripe_color in (
        (0.0, color(0.98, 0.98, 0.95)),
        (0.5 * math.pi, color(0.04, 0.04, 0.05)),
    ):
        spoke = chrono.ChVisualShapeBox(1.12 * W_WHEEL, 1.45 * R_WHEEL, 0.025)
        spoke.SetColor(stripe_color)
        wheel.AddVisualShape(spoke, chrono.ChFramed(vec(0, 0, 0), chrono.QuatFromAngleX(angle)))
    hub = chrono.ChVisualShapeCylinder(0.09, 1.18 * W_WHEEL)
    hub.SetColor(color(0.04, 0.04, 0.05))
    wheel.AddVisualShape(hub, chrono.ChFramed(vec(0, 0, 0), chrono.Q_ROTATE_Z_TO_X))


def add_axle_marker(chassis, local_pos, steer_angle, index):
    axis = chrono.ChVisualShapeCylinder(0.020, 0.36)
    axis.SetColor(color(0.03, 0.03, 0.035))
    chassis.AddVisualShape(axis, chrono.ChFramed(local_pos, chrono.QuatFromAngleZ(steer_angle) * chrono.Q_ROTATE_Z_TO_X))
    marker = chrono.ChVisualShapeSphere(0.045)
    marker.SetColor(color(0.96, 0.72, 0.08) if index >= 2 else color(0.12, 0.12, 0.12))
    chassis.AddVisualShape(marker, chrono.ChFramed(local_pos))


def make_ground(system, material):
    ground = chrono.ChBodyEasyBox(30.0, 30.0, 0.04, 1000.0, True, True, material)
    ground.SetName("four-wheel car contact ground")
    ground.SetFixed(True)
    ground.SetPos(vec(0, 0, -0.02))
    ground.GetVisualShape(0).SetColor(color(0.74, 0.74, 0.72))
    ground.GetVisualShape(0).SetOpacity(0.45)
    system.AddBody(ground)
    return ground


def make_chassis(system):
    density = M_CAR / (W_CAR * L_CAR * H_CAR)
    chassis = chrono.ChBodyEasyBox(W_CAR - 1.1 * W_WHEEL, L_CAR, H_CAR, density, True, False)
    chassis.SetName("steered rolling-disc car chassis")
    chassis.SetMass(M_CAR)
    chassis.SetInertiaXX(
        vec(
            M_CAR / 12.0 * (L_CAR**2 + H_CAR**2),
            M_CAR / 12.0 * ((W_CAR - 1.1 * W_WHEEL) ** 2 + H_CAR**2),
            M_CAR / 12.0 * ((W_CAR - 1.1 * W_WHEEL) ** 2 + L_CAR**2),
        )
    )
    chassis.SetPos(vec(0, 0, R_WHEEL))
    chassis.GetVisualShape(0).SetColor(color(0.92, 0.30, 0.24))
    chassis.GetVisualShape(0).SetOpacity(0.30)
    for i in range(4):
        add_axle_marker(chassis, wheel_offset(i), steering_angle(i), i)
    system.AddBody(chassis)
    return chassis


def make_wheel(system, material, index):
    offset = wheel_offset(index)
    steer = steering_angle(index)
    wheel = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, R_WHEEL, W_WHEEL, RHO_WHEEL, True, True, material)
    wheel.SetName(f"steered car wheel {index + 1}")
    wheel.SetPos(vec(offset.x, offset.y, R_WHEEL))
    wheel.SetRot(chrono.QuatFromAngleZ(steer))
    add_wheel_visuals(
        wheel,
        [color(0.12, 0.32, 0.88), color(0.10, 0.58, 0.25), color(0.95, 0.56, 0.08), color(0.56, 0.24, 0.82)][index],
    )
    system.AddBody(wheel)
    return wheel


def add_wheel_joint(system, wheel, chassis, index):
    offset = wheel_offset(index)
    steer = steering_angle(index)
    axis = vec(math.cos(steer), math.sin(steer), 0.0)
    joint = chrono.ChLinkLockRevolute()
    joint.SetName(f"steered car axle joint {index + 1}")
    joint.Initialize(wheel, chassis, chrono.ChFramed(vec(offset.x, offset.y, R_WHEEL), axis_quat(axis)))
    system.AddLink(joint)
    return joint


def add_drive_torques(system, wheels):
    load_container = chrono.ChLoadContainer()
    system.Add(load_container)
    torques = []
    for index in (0, 1):
        torque = chrono.ChLoadBodyTorque(wheels[index], vec(DRIVE_TORQUE, 0, 0), True)
        load_container.Add(torque)
        torques.append(torque)
    return load_container, torques


def update_drive_torques(system, torques):
    value = DRIVE_TORQUE if system.GetChTime() < DRIVE_END else 0.0
    for torque in torques:
        torque.SetTorque(vec(value, 0, 0), True)
    return value


def build_system():
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    material = make_material(0.8, 0.02)
    ground = make_ground(system, material)
    chassis = make_chassis(system)
    wheels = [make_wheel(system, material, i) for i in range(4)]
    joints = [add_wheel_joint(system, wheel, chassis, i) for i, wheel in enumerate(wheels)]
    load_container, torques = add_drive_torques(system, wheels)
    return system, chassis, wheels, joints, ground, load_container, torques


def simulate(duration, step):
    system, chassis, wheels, joints, ground, load_container, torques = build_system()
    max_contacts = 0
    max_speed = 0.0
    max_axle_gap = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_drive_torques(system, torques)
        speed = norm(chassis.GetPosDt())
        max_speed = max(max_speed, speed)
        max_contacts = max(max_contacts, system.GetNumContacts())
        max_axle_gap = max(max_axle_gap, max_axle_closure(chassis, wheels))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_drive_torques(system, torques)
    max_contacts = max(max_contacts, system.GetNumContacts())
    max_speed = max(max_speed, norm(chassis.GetPosDt()))
    max_axle_gap = max(max_axle_gap, max_axle_closure(chassis, wheels))
    return system, chassis, wheels, joints, ground, load_container, torques, max_contacts, max_speed, max_axle_gap


def axle_gap(chassis, wheel, index):
    offset = wheel_offset(index)
    chassis_point = chassis.TransformPointLocalToParent(vec(offset.x, offset.y, 0.0))
    return norm(chassis_point - wheel.GetPos())


def max_axle_closure(chassis, wheels):
    return max(axle_gap(chassis, wheel, index) for index, wheel in enumerate(wheels))


def print_state(system, chassis, wheels, joints, ground, load_container, torques, max_contacts, max_speed, max_axle_gap):
    pos = chassis.GetPos()
    vel = chassis.GetPosDt()
    yaw = chassis.GetRot().GetCardanAnglesXYZ().z
    drive_value = DRIVE_TORQUE if system.GetChTime() < DRIVE_END else 0.0
    omegas = [wheel.GetAngVelLocal().x for wheel in wheels]
    steer = [steering_angle(i) for i in range(4)]
    gaps = [axle_gap(chassis, wheel, i) for i, wheel in enumerate(wheels)]
    print(
        f"t={system.GetChTime():.4f} car=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"vel=({vel.x:+.6f},{vel.y:+.6f},{vel.z:+.6f}) speed={norm(vel):+.6f} max_speed={max_speed:+.6f} yaw={yaw:+.6f} "
        f"drive_omega=({omegas[0]:+.6f},{omegas[1]:+.6f}) all_omega=({omegas[0]:+.3f},{omegas[1]:+.3f},{omegas[2]:+.3f},{omegas[3]:+.3f}) "
        f"steer=({steer[0]:+.5f},{steer[1]:+.5f},{steer[2]:+.5f},{steer[3]:+.5f}) drive_torque={drive_value:+.1f} "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} axle_gaps=({gaps[0]:.3e},{gaps[1]:.3e},{gaps[2]:.3e},{gaps[3]:.3e}) "
        f"max_axle_gap={max_axle_gap:.3e} mass={M_CAR:.1f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, chassis, wheels, joints, ground, load_container, torques = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono four-wheel steered rolling-disc car")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(4.6, -5.8, 5.6), vec(0.0, 0.0, 0.35))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_drive_torques(system, torques)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.5)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

