import argparse

import pychrono as chrono

RECORD_VARIANT = "precise"


MASS = 2.0
ACCELERATION_Z = -9.81
INITIAL_POS = chrono.ChVector3d(1, 0, 0)
STEP = 0.0001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, ACCELERATION_Z))

    mass = chrono.ChBodyEasySphere(0.06, 1000, True, False)
    mass.SetName("mass-proportional acceleration body")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(INITIAL_POS)
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    reference = chrono.ChBodyEasyBox(0.28, 0.02, 0.02, 1000, True, False)
    reference.SetName("initial position reference")
    reference.SetFixed(True)
    reference.SetPos(INITIAL_POS)
    reference.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(reference)
    return system, mass


def simulate(duration, step):
    system, mass = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, mass


def print_state(system, mass):
    t = system.GetChTime()
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    exact_z = 0.5 * ACCELERATION_Z * t * t
    exact_vz = ACCELERATION_Z * t
    force_z = MASS * ACCELERATION_Z
    print(
        f"t={t:.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) exact_z={exact_z:+.8f} "
        f"z_error={pos.z - exact_z:+.3e} exact_vz={exact_vz:+.8f} vz_error={vel.z - exact_vz:+.3e} "
        f"mass={MASS:.1f} acceleration_z={ACCELERATION_Z:+.3f} force_z=m*a={force_z:+.3f} bodies={system.GetNumBodies()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, mass = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono mass-proportional acceleration load")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.0, 1.2, 3.0), chrono.ChVector3d(1.0, 0, -1.7))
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
