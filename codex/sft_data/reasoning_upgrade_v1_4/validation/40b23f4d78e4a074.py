import argparse

import pychrono as chrono

RECORD_VARIANT = "precise"


LENGTH = 1.0
MASS = 50.0
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000, True, False)
    anchor.SetName("fixed anchor")
    anchor.SetFixed(True)
    anchor.SetPos(chrono.ChVector3d(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.07, 1000, True, False)
    mass.SetName("constrained 50 kg mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.02, 0.02, 0.02))
    mass.SetPos(chrono.ChVector3d(LENGTH, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.95, 0.20, 0.12))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    distance.Initialize(
        mass,
        ground,
        True,
        chrono.ChVector3d(0, 0, 0),
        chrono.ChVector3d(0, 0, 0),
        False,
        LENGTH,
    )
    system.AddLink(distance)

    reference = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, 0.008, LENGTH, 1000, True, False)
    reference.SetName("initial distance reference")
    reference.SetFixed(True)
    reference.SetPos(chrono.ChVector3d(0.5 * LENGTH, 0, -0.015))
    reference.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(reference)
    return system, mass, distance


def simulate(duration, step):
    system, mass, distance = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, mass, distance


def print_state(system, mass, distance):
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    current = distance.GetCurrentDistance()
    error = current - LENGTH
    radius = (pos - chrono.ChVector3d(0, 0, 0)).Length()
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"vel=({vel.x:+.6f},{vel.y:+.6f},{vel.z:+.6f}) distance={current:+.8f} "
        f"length_error={error:+.3e} radius={radius:+.8f} target_length={LENGTH:.3f} "
        f"mass={MASS:.1f} bodies={system.GetNumBodies()} links=1"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, mass, distance = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono distance-constrained mass")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.45, 0.35, 2.45), chrono.ChVector3d(0.45, -0.25, 0))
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
