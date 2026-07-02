import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

MASS = 30.0
RADIUS = 1.8
ARM_LENGTH = 3.0
WIDTH = 0.10
INERTIA_RADIUS = 1.2
NORMAL_FORCE_REFERENCE = 400.0
GRAVITY = 9.81
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_material():
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(1.0)
    material.SetRollingFriction(0.0)
    material.SetSpinningFriction(0.0)
    material.SetRestitution(0.0)
    return material


def add_wheel_spokes(wheel):
    spoke_a = chrono.ChVisualShapeBox(WIDTH * 1.25, 1.85 * RADIUS, 0.025)
    spoke_a.SetColor(color(0.95, 0.95, 0.95))
    wheel.AddVisualShape(spoke_a)
    spoke_b = chrono.ChVisualShapeBox(WIDTH * 1.25, 0.025, 1.85 * RADIUS)
    spoke_b.SetColor(color(0.95, 0.95, 0.95))
    wheel.AddVisualShape(spoke_b)


def initial_rates():
    j_radial = MASS * INERTIA_RADIUS * INERTIA_RADIUS
    omega_z = math.sqrt(RADIUS * (NORMAL_FORCE_REFERENCE - MASS * GRAVITY) / j_radial)
    omega_x = -ARM_LENGTH / RADIUS * omega_z
    return omega_x, omega_z


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, 0.0, -GRAVITY))

    material = make_material()
    omega_x, omega_z = initial_rates()
    forward_speed = omega_z * ARM_LENGTH

    ground = chrono.ChBodyEasyBox(3.2 * ARM_LENGTH, 3.2 * ARM_LENGTH, 0.10, 1000.0, True, True, material)
    ground.SetName("articulated rolling-disc ground")
    ground.SetFixed(True)
    ground.SetPos(vec(0.5 * ARM_LENGTH, 0.0, -0.05))
    ground.GetVisualShape(0).SetColor(color(0.55, 0.56, 0.50))
    ground.GetVisualShape(0).SetOpacity(0.45)
    system.AddBody(ground)

    support = chrono.ChBody()
    support.SetName("fixed spherical support")
    support.SetFixed(True)
    support.EnableCollision(False)
    pivot_shape = chrono.ChVisualShapeSphere(0.09)
    pivot_shape.SetColor(color(0.05, 0.05, 0.05))
    support.AddVisualShape(pivot_shape, chrono.ChFramed(vec(0.0, 0.0, RADIUS)))
    system.AddBody(support)

    arm = chrono.ChBodyEasyBox(ARM_LENGTH, 0.10, 0.10, 1000.0, True, False)
    arm.SetName("rolling-disc support arm")
    arm.SetMass(1.0)
    arm.SetInertiaXX(vec(1.0, 1.0, 1.0))
    arm.SetPos(vec(0.5 * ARM_LENGTH, 0.0, RADIUS))
    arm.SetPosDt(vec(0.0, 0.5 * forward_speed, 0.0))
    arm.SetAngVelParent(vec(0.0, 0.0, omega_z))
    arm.GetVisualShape(0).SetColor(color(0.86, 0.18, 0.12))
    system.AddBody(arm)

    wheel = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, RADIUS, WIDTH, 1200.0, True, True, material)
    wheel.SetName("large rolling disc")
    wheel.SetMass(MASS)
    wheel.SetInertiaXX(vec(MASS * INERTIA_RADIUS * INERTIA_RADIUS, MASS * RADIUS * RADIUS, MASS * RADIUS * RADIUS))
    wheel.SetPos(vec(ARM_LENGTH, 0.0, RADIUS))
    wheel.SetPosDt(vec(0.0, forward_speed, 0.0))
    wheel.SetAngVelParent(vec(omega_x, 0.0, omega_z))
    wheel.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.88))
    add_wheel_spokes(wheel)
    system.AddBody(wheel)

    pivot_joint = chrono.ChLinkLockSpherical()
    pivot_joint.SetName("arm spherical support")
    pivot_joint.Initialize(arm, support, chrono.ChFramed(vec(0.0, 0.0, RADIUS)))
    system.AddLink(pivot_joint)

    axle_joint = chrono.ChLinkLockRevolute()
    axle_joint.SetName("disc axle revolute")
    axle_joint.Initialize(wheel, arm, chrono.ChFramed(vec(ARM_LENGTH, 0.0, RADIUS), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(axle_joint)

    return system, {"arm": arm, "wheel": wheel, "ground": ground, "pivot_joint": pivot_joint, "axle_joint": axle_joint, "forward_speed0": forward_speed}


def run_no_vis(duration, step):
    system, items = build_system()
    wheel = items["wheel"]
    max_contacts = 0
    max_speed = norm(wheel.GetPosDt())
    min_height = wheel.GetPos().z
    max_slip_proxy = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        velocity = wheel.GetPosDt()
        omega = wheel.GetAngVelParent()
        slip_proxy = velocity.y + omega.x * RADIUS
        max_slip_proxy = max(max_slip_proxy, abs(slip_proxy))
        max_contacts = max(max_contacts, system.GetNumContacts())
        max_speed = max(max_speed, norm(velocity))
        min_height = min(min_height, wheel.GetPos().z)

    pos = wheel.GetPos()
    velocity = wheel.GetPosDt()
    omega = wheel.GetAngVelParent()
    slip_proxy = velocity.y + omega.x * RADIUS
    force_indicator = MASS * norm(velocity) * norm(omega) * 1.0e-3
    print(
        f"t={system.GetChTime():.4f} wheel=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({velocity.x:+.8f},{velocity.y:+.8f},{velocity.z:+.8f}) omega=({omega.x:+.8f},{omega.y:+.8f},{omega.z:+.8f}) "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} min_height={min_height:+.8f} "
        f"height_error={pos.z - RADIUS:+.8f} slip_proxy={slip_proxy:+.8f} max_abs_slip_proxy={max_slip_proxy:+.8f} "
        f"max_speed={max_speed:+.8f} force_indicator={force_indicator:+.8f} radius={RADIUS:+.6f} arm_length={ARM_LENGTH:+.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono articulated rolling disc contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(6.0, -7.0, 4.0), vec(1.8, 0.0, 1.2))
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

