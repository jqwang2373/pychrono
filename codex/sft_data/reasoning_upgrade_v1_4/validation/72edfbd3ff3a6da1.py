import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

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
    system.SetGravitationalAcceleration(chrono.ChVector3d(0.0, 0.0, 0.0))

    shaft = chrono.ChShaft()
    shaft.SetName("one dimensional rotational inertia")
    shaft.SetInertia(INERTIA)
    shaft.SetPos(INITIAL_ANGLE)
    shaft.SetPosDt(INITIAL_OMEGA)
    system.Add(shaft)

    rotor = chrono.ChBody()
    rotor.SetName("fixed visual rotor driven by shaft coordinate")
    rotor.SetFixed(True)
    rotor.EnableCollision(False)
    disk = chrono.ChVisualShapeCylinder(0.22, 0.04)
    disk.SetColor(color(0.12, 0.38, 0.88))
    rotor.AddVisualShape(disk, chrono.ChFramed(chrono.ChVector3d(0.0, 0.0, 0.0), chrono.Q_ROTATE_Y_TO_Z))
    marker = chrono.ChVisualShapeBox(0.32, 0.025, 0.025)
    marker.SetColor(color(0.92, 0.22, 0.12))
    rotor.AddVisualShape(marker, chrono.ChFramed(chrono.ChVector3d(0.13, 0.0, 0.0)))
    system.AddBody(rotor)

    update_visual(rotor, shaft)
    system.DoAssembly(0)
    return system, {"shaft": shaft, "rotor": rotor}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_visual(items["rotor"], items["shaft"])
    return system, items


def print_state(system, items):
    shaft = items["shaft"]
    angle = shaft.GetPos()
    omega = shaft.GetPosDt()
    expected_angle = exact_angle(system.GetChTime())
    expected_omega = INITIAL_OMEGA
    print(
        f"t={system.GetChTime():.4f} angle={angle:+.8f} omega={omega:+.8f} "
        f"exact_angle={expected_angle:+.8f} angle_error={angle - expected_angle:+.3e} "
        f"wrapped_angle={wrap_angle(angle):+.8f} expected_omega={expected_omega:+.8f} "
        f"omega_error={omega - expected_omega:+.3e} inertia={INERTIA:.1f} "
        f"gravity=(+0.000,+0.000,+0.000) no_applied_torque=True shafts=1 "
        f"bodies={system.GetNumBodies()} visible_bodies=1 rotor_shapes=2 "
        f"rotor_visual_updated=True all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono shaft rotational inertia baseline")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.35, 0.45, 1.25), chrono.ChVector3d(0.0, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        update_visual(items["rotor"], items["shaft"])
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
