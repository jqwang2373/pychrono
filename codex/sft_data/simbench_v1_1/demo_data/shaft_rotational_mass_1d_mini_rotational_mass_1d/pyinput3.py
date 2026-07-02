import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "precise"


STEP = 0.001
INERTIA = 1.0
INITIAL_ANGLE = 1.5
INITIAL_OMEGA = 0.5


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def exact_angle(time):
    return INITIAL_ANGLE + INITIAL_OMEGA * time


def wrap_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def update_visual(rotor, shaft):
    rotor.SetRot(chrono.QuatFromAngleZ(shaft.GetPos()))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    shaft = chrono.ChShaft()
    shaft.SetInertia(INERTIA)
    shaft.SetPos(INITIAL_ANGLE)
    shaft.SetPosDt(INITIAL_OMEGA)
    system.Add(shaft)

    rotor = chrono.ChBody()
    rotor.SetName("shaft visual rotor")
    rotor.SetFixed(True)
    rotor.EnableCollision(False)
    disk = chrono.ChVisualShapeCylinder(0.22, 0.04)
    disk.SetColor(color(0.12, 0.38, 0.88))
    rotor.AddVisualShape(disk, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Y_TO_Z))
    marker = chrono.ChVisualShapeBox(0.32, 0.025, 0.025)
    marker.SetColor(color(0.92, 0.22, 0.12))
    rotor.AddVisualShape(marker, chrono.ChFramed(chrono.ChVector3d(0.13, 0, 0)))
    system.AddBody(rotor)
    update_visual(rotor, shaft)
    return system, shaft, rotor


def simulate(duration, step):
    system, shaft, rotor = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_visual(rotor, shaft)
    return system, shaft, rotor


def print_state(system, shaft, rotor):
    t = system.GetChTime()
    angle = shaft.GetPos()
    omega = shaft.GetPosDt()
    exact = exact_angle(t)
    print(
        f"t={t:.4f} angle={angle:+.8f} omega={omega:+.8f} exact_angle={exact:+.8f} "
        f"angle_error={angle - exact:+.3e} wrapped_angle={wrap_angle(angle):+.8f} "
        f"inertia={INERTIA:.1f} shafts=1 visual_bodies=1"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, shaft, rotor = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono shaft rotational mass")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.35, 0.45, 1.25), chrono.ChVector3d(0, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        update_visual(rotor, shaft)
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
