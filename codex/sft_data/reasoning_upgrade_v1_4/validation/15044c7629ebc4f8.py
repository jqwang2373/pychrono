import argparse
import math

import pychrono as chrono


RECORD_VARIANT = "nl2api_precise"

MIN_ANGLE = 0.0
MAX_ANGLE = 0.75 * math.pi
PENDULUM_MASS = 1.0
PENDULUM_LENGTH = 2.92
COM_RADIUS = 1.5
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def pendulum_angle(body):
    pos = body.GetPos()
    return math.atan2(-pos.y, pos.x)


def limit_violation(angle):
    if angle < MIN_ANGLE:
        return MIN_ANGLE - angle
    if angle > MAX_ANGLE:
        return angle - MAX_ANGLE
    return 0.0


def add_limit_rays(ground):
    for name, angle, tint in (
        ("minimum limit ray", MIN_ANGLE, color(0.10, 0.70, 0.18)),
        ("maximum limit ray", MAX_ANGLE, color(0.95, 0.55, 0.06)),
    ):
        ray = chrono.ChVisualShapeSegment()
        ray.SetColor(tint)
        ray.SetThickness(4)
        ray.SetLineGeometry(chrono.ChLineSegment(vec(0, 0, 0.035), vec(4.0 * math.cos(angle), -4.0 * math.sin(angle), 0.035)))
        ground.AddVisualShape(ray)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("limited revolute ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    joint_axis = chrono.ChVisualShapeCylinder(0.04, 0.4)
    joint_axis.SetColor(color(0.05, 0.05, 0.05))
    ground.AddVisualShape(joint_axis)
    add_limit_rays(ground)

    pendulum = chrono.ChBody()
    pendulum.SetName("limited revolute pendulum")
    pendulum.SetFixed(False)
    pendulum.EnableCollision(False)
    pendulum.SetMass(PENDULUM_MASS)
    pendulum.SetInertiaXX(vec(0.2, 1, 1))
    pendulum.SetPos(vec(COM_RADIUS, 0, 0))
    body = chrono.ChVisualShapeCylinder(0.20, PENDULUM_LENGTH)
    body.SetColor(color(0.60, 0.02, 0.02))
    pendulum.AddVisualShape(body, chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)))
    tip_marker = chrono.ChVisualShapeSphere(0.09)
    tip_marker.SetColor(color(0.95, 0.75, 0.08))
    pendulum.AddVisualShape(tip_marker, chrono.ChFramed(vec(0.5 * PENDULUM_LENGTH, 0, 0)))
    system.AddBody(pendulum)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("revolute joint with active Rz limits")
    joint.Initialize(ground, pendulum, chrono.ChFramed(chrono.VNULL, chrono.QUNIT))
    joint.LimitRz().SetActive(True)
    joint.LimitRz().SetMin(MIN_ANGLE)
    joint.LimitRz().SetMax(MAX_ANGLE)
    system.AddLink(joint)
    return system, ground, pendulum, joint


def simulate(duration, step):
    system, ground, pendulum, joint = build_system()
    min_seen = pendulum_angle(pendulum)
    max_seen = min_seen
    max_violation = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        angle = pendulum_angle(pendulum)
        min_seen = min(min_seen, angle)
        max_seen = max(max_seen, angle)
        max_violation = max(max_violation, limit_violation(angle))
        max_speed = max(max_speed, pendulum.GetPosDt().Length())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    angle = pendulum_angle(pendulum)
    min_seen = min(min_seen, angle)
    max_seen = max(max_seen, angle)
    max_violation = max(max_violation, limit_violation(angle))
    max_speed = max(max_speed, pendulum.GetPosDt().Length())
    return system, ground, pendulum, joint, min_seen, max_seen, max_violation, max_speed


def print_state(system, ground, pendulum, joint, min_seen, max_seen, max_violation, max_speed):
    angle = pendulum_angle(pendulum)
    pos = pendulum.GetPos()
    vel = pendulum.GetPosDt()
    print(
        f"t={system.GetChTime():.4f} angle={angle:+.8f} limits=({MIN_ANGLE:+.8f},{MAX_ANGLE:+.8f}) "
        f"range_seen=({min_seen:+.8f},{max_seen:+.8f}) violation={limit_violation(angle):.3e} "
        f"max_violation={max_violation:.3e} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"speed={vel.Length():+.8f} max_speed={max_speed:+.8f} mass={PENDULUM_MASS:.3f} "
        f"length={PENDULUM_LENGTH:.3f} bodies={system.GetNumBodies()} "
        f"visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, ground, pendulum, joint = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono revolute limit pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(-2, 1.5, 5), vec(0, -0.7, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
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

