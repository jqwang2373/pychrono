import argparse

import pychrono as chrono

RECORD_VARIANT = "precise"


STEP = 0.001
MASS = 1.0
INITIAL_POS = chrono.ChVector3d(1.5, 1.0, 0)
INITIAL_VEL = chrono.ChVector3d(0.5, 0, 0)


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def exact_x(t):
    return INITIAL_POS.x + INITIAL_VEL.x * t


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.06, 1000, True, False)
    mass.SetName("planar mass point")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(INITIAL_POS)
    mass.SetPosDt(INITIAL_VEL)
    mass.GetVisualShape(0).SetColor(color(0.12, 0.60, 0.25))
    system.AddBody(mass)

    planar = chrono.ChLinkLockPlanar()
    planar.Initialize(mass, ground, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Z_TO_Y))
    system.AddLink(planar)

    rail = chrono.ChBodyEasyBox(1.25, 0.015, 0.015, 1000, True, False)
    rail.SetName("xy-plane reference rail")
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(1.6, 0.88, 0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)
    return system, mass, planar


def simulate(duration, step):
    system, mass, planar = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, mass, planar


def print_state(system, mass, planar):
    t = system.GetChTime()
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    target_x = exact_x(t)
    print(
        f"t={t:.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) exact_x={target_x:+.8f} "
        f"x_error={pos.x - target_x:+.3e} z_plane_error={pos.z:+.3e} speed_xy={(vel.x * vel.x + vel.y * vel.y) ** 0.5:+.8f} "
        f"mass={MASS:.1f} bodies={system.GetNumBodies()} links=1"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, mass, planar = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono planar mass point")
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
