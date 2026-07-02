import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 2.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_stator_rotor(system, name, pos, tint):
    mat = chrono.ChContactMaterialNSC()
    stator = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.35, 0.12, 1000.0, True, False, mat)
    stator.SetName(name + " stator")
    stator.SetFixed(True)
    stator.SetPos(pos)
    stator.SetRot(chrono.QuatFromAngleAxis(chrono.CH_PI_2, chrono.VECT_X))
    stator.GetVisualShape(0).SetColor(color(0.42, 0.42, 0.42))
    system.Add(stator)

    rotor = chrono.ChBodyEasyBox(0.95, 0.10, 0.12, 1000.0, True, False, mat)
    rotor.SetName(name + " rotor")
    rotor.SetPos(pos + vec(0.48, 0, -0.14))
    rotor.GetVisualShape(0).SetColor(tint)
    system.Add(rotor)
    return stator, rotor


def make_slider_guide(system, name, pos, tint):
    mat = chrono.ChContactMaterialNSC()
    guide = chrono.ChBodyEasyBox(2.6, 0.18, 0.35, 1000.0, True, False, mat)
    guide.SetName(name + " guide")
    guide.SetFixed(True)
    guide.SetPos(pos)
    guide.GetVisualShape(0).SetColor(color(0.42, 0.42, 0.42))
    system.Add(guide)

    slider = chrono.ChBodyEasyBox(0.32, 0.22, 0.32, 1000.0, True, False, mat)
    slider.SetName(name + " slider")
    slider.SetPos(pos + vec(0, 0.28, 0))
    slider.GetVisualShape(0).SetColor(tint)
    system.Add(slider)
    return guide, slider


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    speed_stator, speed_rotor = make_stator_rotor(system, "rotation speed motor", vec(-2.0, 0.7, 0), color(0.82, 0.22, 0.18))
    speed_motor = chrono.ChLinkMotorRotationSpeed()
    speed_motor.SetName("constant rotation speed motor")
    speed_motor.Initialize(speed_rotor, speed_stator, chrono.ChFramed(vec(-2.0, 0.7, 0)))
    speed_fun = chrono.ChFunctionConst(chrono.CH_PI_2)
    speed_motor.SetSpeedFunction(speed_fun)
    system.AddLink(speed_motor)

    angle_stator, angle_rotor = make_stator_rotor(system, "rotation angle motor", vec(-0.6, 0.7, 0), color(0.95, 0.65, 0.14))
    angle_motor = chrono.ChLinkMotorRotationAngle()
    angle_motor.SetName("sine rotation angle motor")
    angle_motor.Initialize(angle_rotor, angle_stator, chrono.ChFramed(vec(-0.6, 0.7, 0)))
    angle_fun = chrono.ChFunctionSine(0.55, 0.5)
    angle_motor.SetAngleFunction(angle_fun)
    system.AddLink(angle_motor)

    pos_guide, pos_slider = make_slider_guide(system, "linear position motor", vec(-1.2, -0.45, 0), color(0.18, 0.58, 0.90))
    pos_motor = chrono.ChLinkMotorLinearPosition()
    pos_motor.SetName("sine linear position motor")
    pos_motor.Initialize(pos_slider, pos_guide, chrono.ChFramed(vec(-1.2, -0.45, 0), chrono.Q_ROTATE_Z_TO_X))
    pos_fun = chrono.ChFunctionSine(0.55, 0.5)
    pos_motor.SetMotionFunction(pos_fun)
    system.AddLink(pos_motor)

    vel_guide, vel_slider = make_slider_guide(system, "linear speed motor", vec(1.2, -0.45, 0), color(0.20, 0.72, 0.30))
    vel_motor = chrono.ChLinkMotorLinearSpeed()
    vel_motor.SetName("sine linear speed motor")
    vel_motor.Initialize(vel_slider, vel_guide, chrono.ChFramed(vec(1.2, -0.45, 0), chrono.Q_ROTATE_Z_TO_X))
    vel_fun = chrono.ChFunctionSine(1.15, 0.5, chrono.CH_PI_2)
    vel_motor.SetSpeedFunction(vel_fun)
    system.AddLink(vel_motor)

    return system, {
        "speed_motor": speed_motor,
        "speed_fun": speed_fun,
        "angle_motor": angle_motor,
        "angle_fun": angle_fun,
        "pos_motor": pos_motor,
        "pos_fun": pos_fun,
        "vel_motor": vel_motor,
        "vel_fun": vel_fun,
    }


def run_no_vis(duration, step):
    system, items = build_system()
    max_speed_error = 0.0
    max_angle_error = 0.0
    max_pos_error = 0.0
    max_vel_error = 0.0
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        t = system.GetChTime()
        max_speed_error = max(max_speed_error, abs(items["speed_motor"].GetMotorAngleDt() - items["speed_fun"].GetVal(t)))
        max_angle_error = max(max_angle_error, abs(items["angle_motor"].GetMotorAngle() - items["angle_fun"].GetVal(t)))
        max_pos_error = max(max_pos_error, abs(items["pos_motor"].GetMotorPos() - items["pos_fun"].GetVal(t)))
        max_vel_error = max(max_vel_error, abs(items["vel_motor"].GetMotorPosDt() - items["vel_fun"].GetVal(t)))

    t = system.GetChTime()
    print(
        f"t={t:.4f} rot_speed=({items['speed_motor'].GetMotorAngleDt():+.6f},{items['speed_fun'].GetVal(t):+.6f}) "
        f"rot_angle=({items['angle_motor'].GetMotorAngle():+.6f},{items['angle_fun'].GetVal(t):+.6f}) "
        f"lin_pos=({items['pos_motor'].GetMotorPos():+.6f},{items['pos_fun'].GetVal(t):+.6f}) "
        f"lin_speed=({items['vel_motor'].GetMotorPosDt():+.6f},{items['vel_fun'].GetVal(t):+.6f}) "
        f"max_errors=(speed {max_speed_error:.3e}, angle {max_angle_error:.3e}, pos {max_pos_error:.3e}, vel {max_vel_error:.3e})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono motor control gallery")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 2.2, -4.2), vec(0, 0, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "rot speed, rot angle, linear position, linear speed", vec(-2.6, 1.25, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
