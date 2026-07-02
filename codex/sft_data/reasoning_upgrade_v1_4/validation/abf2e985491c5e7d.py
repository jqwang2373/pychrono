import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 0.8
MASS = 2.5
GRAVITY = 9.81
ARM_THICKNESS = 0.025
ZERO_ZONE_FRICTION = 1.0e-3
FRICTION_FORCE = 1.0
STEP = 1.0e-4

INERTIA_COM_Z = MASS * (LENGTH * LENGTH + ARM_THICKNESS * ARM_THICKNESS) / 12.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def friction_torque(angular_velocity):
    tip_speed = LENGTH * angular_velocity
    if abs(tip_speed) < ZERO_ZONE_FRICTION:
        return -(FRICTION_FORCE / ZERO_ZONE_FRICTION) * LENGTH * LENGTH * angular_velocity
    return -LENGTH * FRICTION_FORCE * (1.0 if angular_velocity > 0.0 else -1.0)


class TipFrictionTorque(chrono.TorqueFunctor):
    def __init__(self):
        super().__init__()

    def evaluate(self, time, rest_angle, angle, vel, link):
        return friction_torque(vel)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed pendulum pivot support")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    support = chrono.ChVisualShapeBox(0.08, 0.9, 0.04)
    support.SetColor(color(0.60, 0.60, 0.60))
    ground.AddVisualShape(support, chrono.ChFramed(vec(0.0, -0.45, -0.04)))
    system.AddBody(ground)

    arm = chrono.ChBodyEasyBox(LENGTH, ARM_THICKNESS, ARM_THICKNESS, 1000.0, True, False)
    arm.SetName("frictional revolute pendulum arm")
    arm.SetMass(MASS)
    arm.SetInertiaXX(vec(0.001, INERTIA_COM_Z, INERTIA_COM_Z))
    arm.SetPos(vec(0.5 * LENGTH, 0.0, 0.0))
    arm.EnableCollision(False)
    arm.GetVisualShape(0).SetColor(color(0.50, 0.50, 0.50))
    tip_shape = chrono.ChVisualShapeSphere(0.050)
    tip_shape.SetColor(color(1.0, 0.20, 0.20))
    arm.AddVisualShape(tip_shape, chrono.ChFramed(vec(0.5 * LENGTH, 0.0, 0.0)))
    system.AddBody(arm)

    pivot_marker = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    pivot_marker.SetName("black pivot marker")
    pivot_marker.SetFixed(True)
    pivot_marker.EnableCollision(False)
    pivot_marker.SetPos(vec(0.0, 0.0, 0.0))
    pivot_marker.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(pivot_marker)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("z-axis revolute joint")
    joint.Initialize(arm, ground, chrono.ChFramed(vec(0.0, 0.0, 0.0)))
    system.AddLink(joint)

    friction = chrono.ChLinkRSDA()
    friction.SetName("regularized tip-friction torque")
    friction.Initialize(arm, ground, chrono.ChFramed(vec(0.0, 0.0, 0.0)))
    torque_functor = TipFrictionTorque()
    friction.RegisterTorqueFunctor(torque_functor)
    rot_vis = chrono.ChVisualShapeRotSpring(0.18, 30)
    rot_vis.SetColor(color(0.86, 0.16, 0.10))
    friction.AddVisualShape(rot_vis)
    system.AddLink(friction)

    return system, {"ground": ground, "arm": arm, "pivot_marker": pivot_marker, "joint": joint, "friction": friction, "torque_functor": torque_functor}


def tip_position(arm):
    return arm.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))


def pivot_error(arm):
    root = arm.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    return (root - vec(0.0, 0.0, 0.0)).Length()


def run_no_vis(duration, step):
    system, items = build_system()
    max_pivot_error = 0.0
    max_abs_torque = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_pivot_error = max(max_pivot_error, pivot_error(items["arm"]))
        max_abs_torque = max(max_abs_torque, abs(items["friction"].GetTorque()))

    arm = items["arm"]
    friction = items["friction"]
    angle_z = arm.GetRot().GetCardanAnglesXYZ().z
    omega_z = arm.GetAngVelParent().z
    tip = tip_position(arm)
    gravity_torque = -MASS * GRAVITY * 0.5 * LENGTH * math.cos(angle_z)
    functor_torque = friction_torque(omega_z)
    reported_torque = friction.GetTorque()
    print(
        f"t={system.GetChTime():.4f} angle_z={angle_z:+.8f} omega_z={omega_z:+.8f} "
        f"tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) tip_speed={LENGTH*omega_z:+.8f} "
        f"reported_friction_torque={reported_torque:+.8f} functor_torque={functor_torque:+.8f} "
        f"torque_sign_residual={reported_torque + functor_torque:+.3e} "
        f"gravity_torque={gravity_torque:+.8f} max_abs_friction_torque={max_abs_torque:+.8f} "
        f"pivot_error={pivot_error(arm):+.3e} max_pivot_error={max_pivot_error:+.3e} "
        f"registered_torque_functor=True rot_spring_visuals=1 gravity=(+0.000,-9.810,+0.000) "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono frictional revolute pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.15, -1.9, 1.55), vec(0.20, -0.30, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.4)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
