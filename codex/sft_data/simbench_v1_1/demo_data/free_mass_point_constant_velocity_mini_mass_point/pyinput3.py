import argparse

import pychrono as chrono

RECORD_VARIANT = "precise"


STEP = 0.001
INITIAL_POS = chrono.ChVector3d(1.5, 1.0, 0)
INITIAL_VEL = chrono.ChVector3d(0.5, 0, 0)
MASS = 1.0


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def exact_position(t):
    return chrono.ChVector3d(
        INITIAL_POS.x + INITIAL_VEL.x * t,
        INITIAL_POS.y + INITIAL_VEL.y * t,
        INITIAL_POS.z + INITIAL_VEL.z * t,
    )


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    mass = chrono.ChBodyEasySphere(0.06, 1000, True, False)
    mass.SetName("free mass point")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(INITIAL_POS)
    mass.SetPosDt(INITIAL_VEL)
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    rail = chrono.ChBodyEasyBox(1.25, 0.015, 0.015, 1000, True, False)
    rail.SetName("constant-velocity reference")
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(1.6, 0.88, 0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)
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
    exact = exact_position(t)
    error = pos - exact
    speed = vel.Length()
    print(
        f"t={t:.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) exact_x={exact.x:+.8f} "
        f"x_error={error.x:+.3e} speed={speed:+.8f} mass={MASS:.1f} bodies={system.GetNumBodies()} links=0"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, mass = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono free mass point")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.7, 1.35, 1.4), chrono.ChVector3d(1.7, 1.0, 0))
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
