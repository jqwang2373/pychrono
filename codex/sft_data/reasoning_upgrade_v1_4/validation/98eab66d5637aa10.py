import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
WIDTH = 0.055
MASS = 1.0
INERTIA = 1.0
OMEGA = 0.5
STEP = 1.0e-3


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def desired_angle(sign, time):
    return sign * 0.5 * math.pi * math.sin(OMEGA * math.pi * time)


def desired_angle_function(sign):
    return chrono.ChFunctionSine(sign * 0.5 * math.pi, 0.5 * OMEGA)


def yaw_z(body):
    q = body.GetRot()
    return math.atan2(2.0 * (q.e0 * q.e3 + q.e1 * q.e2), 1.0 - 2.0 * (q.e2 * q.e2 + q.e3 * q.e3))


def make_link(name, center, tint):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000, True, False)
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, INERTIA))
    body.SetPos(center)
    body.GetVisualShape(0).SetColor(tint)
    for x, marker_color in ((-0.5 * LENGTH, color(0.05, 0.05, 0.05)), (0.5 * LENGTH, color(0.96, 0.82, 0.08))):
        marker = chrono.ChVisualShapeSphere(0.045)
        marker.SetColor(marker_color)
        body.AddVisualShape(marker, chrono.ChFramed(vec(x, 0, 0)))
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("controlled double pendulum ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    plate = chrono.ChBodyEasyBox(2.4, 2.4, 0.025, 1000, True, False)
    plate.SetName("double pendulum reference plate")
    plate.SetFixed(True)
    plate.SetPos(vec(0.45, -0.75, -0.11))
    plate.GetVisualShape(0).SetColor(color(0.80, 0.80, 0.76))
    plate.GetVisualShape(0).SetOpacity(0.28)
    system.AddBody(plate)

    support = chrono.ChBodyEasySphere(0.055, 1000, True, False)
    support.SetName("absolute-angle support marker")
    support.SetFixed(True)
    support.SetPos(vec(-0.5, 0, 0))
    support.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(support)

    link0 = make_link("controlled double pendulum link 1", vec(0, 0, 0), color(0.10, 0.35, 0.90))
    link1 = make_link("controlled double pendulum link 2", vec(1, 0, 0), color(0.88, 0.16, 0.10))
    system.AddBody(link0)
    system.AddBody(link1)

    motor0 = chrono.ChLinkMotorRotationAngle()
    motor0.SetName("absolute angle motor")
    motor0.Initialize(link0, ground, chrono.ChFramed(vec(-0.5, 0, 0), chrono.QUNIT))
    motor0.SetAngleFunction(desired_angle_function(+1.0))
    system.AddLink(motor0)

    motor1 = chrono.ChLinkMotorRotationAngle()
    motor1.SetName("relative angle motor")
    motor1.Initialize(link1, link0, chrono.ChFramed(vec(0.5, 0, 0), chrono.QUNIT))
    motor1.SetAngleFunction(desired_angle_function(-1.0))
    system.AddLink(motor1)
    return system, link0, link1, (motor0, motor1)


def tip_position(link1):
    return link1.TransformPointLocalToParent(vec(0.5 * LENGTH, 0, 0))


def simulate(duration, step):
    system, link0, link1, motors = build_system()
    max_abs_phi0_error = 0.0
    max_abs_rel_error = 0.0
    max_tip_speed = 0.0
    min_tip_y = tip_position(link1).y
    previous_tip = tip_position(link1)
    previous_time = system.GetChTime()
    while system.GetChTime() < duration - 1.0e-14:
        phi0 = yaw_z(link0)
        rel = yaw_z(link1) - phi0
        max_abs_phi0_error = max(max_abs_phi0_error, abs(phi0 - desired_angle(+1.0, system.GetChTime())))
        max_abs_rel_error = max(max_abs_rel_error, abs(rel - desired_angle(-1.0, system.GetChTime())))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        tip = tip_position(link1)
        dt = max(1.0e-12, system.GetChTime() - previous_time)
        speed = (tip - previous_tip).Length() / dt
        max_tip_speed = max(max_tip_speed, speed)
        min_tip_y = min(min_tip_y, tip.y)
        previous_tip = tip
        previous_time = system.GetChTime()
    return system, link0, link1, motors, max_abs_phi0_error, max_abs_rel_error, max_tip_speed, min_tip_y


def print_state(system, link0, link1, motors, max_abs_phi0_error, max_abs_rel_error, max_tip_speed, min_tip_y):
    phi0 = yaw_z(link0)
    phi1 = yaw_z(link1)
    rel = phi1 - phi0
    desired0 = desired_angle(+1.0, system.GetChTime())
    desired_rel = desired_angle(-1.0, system.GetChTime())
    tip = tip_position(link1)
    print(
        f"t={system.GetChTime():.4f} phi0={phi0:+.8f} rel={rel:+.8f} desired=({desired0:+.8f},{desired_rel:+.8f}) "
        f"errors=({phi0 - desired0:+.3e},{rel - desired_rel:+.3e}) max_errors=({max_abs_phi0_error:+.3e},{max_abs_rel_error:+.3e}) "
        f"tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) min_tip_y={min_tip_y:+.8f} max_tip_speed={max_tip_speed:+.8f} "
        f"omega={OMEGA:.3f} length={LENGTH:.3f} bodies={system.GetNumBodies()} "
        f"visible_bodies=4 links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, link0, link1, motors = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono controlled double pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.7, 0.8, 3.3), vec(0.45, -0.75, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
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

