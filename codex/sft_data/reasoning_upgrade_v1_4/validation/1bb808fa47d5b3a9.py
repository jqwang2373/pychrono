import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

STEP = 1.0e-3
SPRING_K = 40.0
DAMPING_C = 2.0
REST_ANGLE = math.pi / 6.0
INITIAL_OMEGA = 5.0
JOINT_ANGLE_X = math.pi / 6.0
OFFSET = chrono.ChVector3d(1.5, 0.0, 0.0)
JOINT_POS = chrono.ChVector3d(1.0, 0.0, 0.0)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


class LinearRsdaTorque(chrono.TorqueFunctor):
    def __init__(self):
        super().__init__()

    def evaluate(self, time, rest_angle, angle, vel, link):
        return -SPRING_K * (angle - REST_ANGLE) - DAMPING_C * vel


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    joint_rot = chrono.QuatFromAngleX(JOINT_ANGLE_X)
    joint_axis = joint_rot.GetAxisZ()

    ground = chrono.ChBody()
    ground.SetName("fixed tilted revolute support")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    seg = chrono.ChLineSegment(JOINT_POS + joint_axis * 0.25, JOINT_POS - joint_axis * 0.25)
    bearing = chrono.ChVisualShapeCylinder(0.10, seg.GetLength())
    bearing.SetColor(color(0.25, 0.25, 0.25))
    ground.AddVisualShape(bearing, seg.GetFrame())

    angular_velocity = joint_axis * INITIAL_OMEGA
    linear_velocity = angular_velocity % OFFSET

    body = chrono.ChBody()
    body.SetName("rotational spring pendulum body")
    body.SetPos(JOINT_POS + OFFSET)
    body.SetPosDt(linear_velocity)
    body.SetAngVelParent(angular_velocity)
    body.SetMass(1.0)
    body.SetInertiaXX(vec(1, 1, 1))
    body.SetFixed(False)
    body.EnableCollision(False)

    hub = chrono.ChVisualShapeSphere(0.30)
    hub.SetColor(color(0.84, 0.18, 0.06))
    body.AddVisualShape(hub)
    arm = chrono.ChVisualShapeCylinder(0.10, 1.50)
    arm.SetColor(color(0.62, 0.80, 0.82))
    body.AddVisualShape(arm, chrono.ChFramed(vec(-0.75, 0, 0), chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddBody(body)

    revolute = chrono.ChLinkLockRevolute()
    revolute.SetName("tilted revolute joint")
    revolute.Initialize(body, ground, chrono.ChFramed(JOINT_POS, joint_rot))
    system.AddLink(revolute)

    torque_functor = LinearRsdaTorque()
    spring = chrono.ChLinkRSDA()
    spring.SetName("rotational spring damper")
    spring.Initialize(body, ground, chrono.ChFramed(JOINT_POS, joint_rot))
    spring.RegisterTorqueFunctor(torque_functor)
    visual = chrono.ChVisualShapeRotSpring(0.50, 40)
    visual.SetColor(color(0.02, 0.02, 0.02))
    spring.AddVisualShape(visual)
    system.AddLink(spring)

    return system, {
        "ground": ground,
        "body": body,
        "revolute": revolute,
        "spring": spring,
        "joint_axis": joint_axis,
        "torque_functor": torque_functor,
    }


def torque_reference(angle, velocity):
    return -SPRING_K * (angle - REST_ANGLE) - DAMPING_C * velocity


def run_no_vis(duration, step):
    system, items = build_system()
    peak_torque = 0.0
    peak_angle = 0.0
    while system.GetChTime() < duration - 1e-14:
        peak_torque = max(peak_torque, abs(items["spring"].GetTorque()))
        peak_angle = max(peak_angle, abs(items["spring"].GetAngle()))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    spring = items["spring"]
    angle = spring.GetAngle()
    angular_speed = spring.GetVelocity()
    torque = spring.GetTorque()
    expected = torque_reference(angle, angular_speed)
    peak_torque = max(peak_torque, abs(torque))
    peak_angle = max(peak_angle, abs(angle))
    print(
        f"t={system.GetChTime():.4f} angle={angle:+.6f} rest_angle={REST_ANGLE:+.6f} "
        f"axis_speed={angular_speed:+.6f} torque={torque:+.6f} expected_torque={expected:+.6f} "
        f"torque_error={torque - expected:+.3e} peak_angle={peak_angle:+.6f} peak_torque={peak_torque:+.6f} "
        f"body_pos=({items['body'].GetPos().x:+.6f},{items['body'].GetPos().y:+.6f},{items['body'].GetPos().z:+.6f}) "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono rotational spring-damper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(3.2, 1.2, 3.2), vec(1.0, 0.0, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawAllCOGs(vis, 0.8)
        chronoirr.drawAllLinkframes(vis, 0.8)
        chronoirr.drawLabel3D(vis, "ChLinkRSDA torque functor", JOINT_POS + vec(-0.7, 0.55, 0), color(0.05, 0.05, 0.05))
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

