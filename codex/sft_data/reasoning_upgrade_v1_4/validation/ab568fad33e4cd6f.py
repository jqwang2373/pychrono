import argparse

import pychrono as chrono

RECORD_VARIANT = "precise"


STEP = 0.001
MASS = 1.0
INITIAL_X = 1.5
INITIAL_VX = 0.5


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def exact_x(time):
    return INITIAL_X + INITIAL_VX * time


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    mass = chrono.ChBodyEasyBox(0.12, 0.08, 0.08, 1000, True, False)
    mass.SetName("prismatic 1D mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(INITIAL_X, 0, 0))
    mass.SetPosDt(chrono.ChVector3d(INITIAL_VX, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.Initialize(mass, ground, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    rail = chrono.ChBodyEasyBox(1.25, 0.012, 0.012, 1000, True, False)
    rail.SetName("x rail")
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(1.6, -0.12, 0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)
    return system, mass, slider


def simulate(duration, step):
    system, mass, slider = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, mass, slider


def print_state(system, mass, slider):
    t = system.GetChTime()
    x = mass.GetPos().x
    vx = mass.GetPosDt().x
    exact = exact_x(t)
    print(
        f"t={t:.4f} x={x:+.8f} vx={vx:+.8f} exact_x={exact:+.8f} "
        f"x_error={x - exact:+.3e} y={mass.GetPos().y:+.3e} z={mass.GetPos().z:+.3e} "
        f"mass={MASS:.1f} bodies={system.GetNumBodies()} links=1"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, mass, slider = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono prismatic 1D mass")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.7, 0.3, 1.4), chrono.ChVector3d(1.7, 0, 0))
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
