import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

OFFSET = 0.1
STEP = 0.001
MASS = 5.0
SPHERE_RADIUS = 0.055
GRAVITY = chrono.ChVector3d(0.0, 0.0, 0.0)


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def command_at(t):
    tau = min(max(float(t), 0.0), 1.0)
    return 0.5 * (1.0 - math.cos(0.5 * math.pi * tau)) * OFFSET


def command_speed_at(t):
    tau = float(t)
    if tau < 0.0 or tau > 1.0:
        return 0.0
    return 0.25 * math.pi * OFFSET * math.sin(0.5 * math.pi * tau)


def make_command_function():
    func = chrono.ChFunctionInterp()
    for i in range(101):
        t = i / 100.0
        func.AddPoint(t, command_at(t))
    func.SetExtrapolate(True)
    return func


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(GRAVITY)

    rail = chrono.ChBodyEasyBox(0.18, 0.012, 0.012, 1000.0, True, False)
    rail.SetName("fixed x motor reference rail")
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(0.05, -0.11, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    mass = chrono.ChBodyEasySphere(SPHERE_RADIUS, 1000.0, True, False)
    mass.SetName("x-position driven 5 kg mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(0.0, 0.0, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    motor = chrono.ChLinkMotorLinearPosition()
    motor.Initialize(mass, rail, chrono.ChFramed(chrono.ChVector3d(0.0, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    motor.SetMotionFunction(make_command_function())
    system.AddLink(motor)
    return system, {"rail": rail, "mass": mass, "motor": motor}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    t = system.GetChTime()
    mass = items["mass"]
    coordinate = mass.GetPos().x
    body_speed_x = mass.GetPosDt().x
    command = command_at(t)
    command_speed = command_speed_at(t)
    print(
        f"t={t:.4f} coordinate={coordinate:+.8f} command={command:+.8f} "
        f"tracking_error={coordinate - command:+.3e} body_speed_x={body_speed_x:+.8f} "
        f"command_speed={command_speed:+.8f} speed_error={body_speed_x - command_speed:+.3e} "
        f"offset_amplitude={OFFSET:.3f} mass={MASS:.1f} bodies={system.GetNumBodies()} "
        f"visible_bodies=2 links={system.GetNumLinks()} gravity=(+0.000,+0.000,+0.000) "
        f"motor=ChLinkMotorLinearPosition function=ChFunctionInterp axis=x all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono x-position motor offset")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.08, 0.25, 0.55), chrono.ChVector3d(0.04, 0.0, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    print_state(system, items)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
