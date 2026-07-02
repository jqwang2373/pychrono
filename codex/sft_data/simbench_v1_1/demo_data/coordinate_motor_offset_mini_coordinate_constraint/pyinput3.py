import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "precise"


OFFSET = 0.1
STEP = 0.001
MASS = 5.0


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def offset_at(t):
    tau = min(max(float(t), 0.0), 1.0)
    return 0.5 * (1.0 - math.cos(0.5 * math.pi * tau)) * OFFSET


def make_offset_function():
    func = chrono.ChFunctionInterp()
    for i in range(101):
        t = i / 100.0
        func.AddPoint(t, offset_at(t))
    func.SetExtrapolate(True)
    return func


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    rail = chrono.ChBodyEasyBox(0.18, 0.012, 0.012, 1000, True, False)
    rail.SetName("x guide rail")
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(0.05, -0.11, 0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    mass = chrono.ChBodyEasySphere(0.055, 1000, True, False)
    mass.SetName("position-driven mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(0, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    motor = chrono.ChLinkMotorLinearPosition()
    motor.Initialize(mass, ground, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    motor.SetMotionFunction(make_offset_function())
    system.AddLink(motor)
    return system, mass, motor


def simulate(duration, step):
    system, mass, motor = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, mass, motor


def print_state(system, mass, motor):
    t = system.GetChTime()
    coordinate = mass.GetPos().x
    command = offset_at(t)
    error = coordinate - command
    print(
        f"t={t:.4f} coordinate={coordinate:+.8f} command={command:+.8f} "
        f"tracking_error={error:+.3e} offset_amplitude={OFFSET:.3f} mass={MASS:.1f} "
        f"bodies={system.GetNumBodies()} links=1"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, mass, motor = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono coordinate motor offset")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.08, 0.25, 0.55), chrono.ChVector3d(0.04, 0, 0))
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
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
