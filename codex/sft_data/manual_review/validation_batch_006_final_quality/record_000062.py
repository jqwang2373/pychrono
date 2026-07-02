import argparse

import pychrono as chrono

RECORD_VARIANT = "precise"


REST_LENGTH = 1.0
INITIAL_LENGTH = 1.05
STIFFNESS = 100.0
DAMPING = 1.0
MASS = 1.0
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.035, 1000, True, False)
    anchor.SetName("spring anchor")
    anchor.SetFixed(True)
    anchor.SetPos(chrono.ChVector3d(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.1, 0.1, 0.1))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.055, 1000, True, False)
    mass.SetName("linear TSDA mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(INITIAL_LENGTH, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(REST_LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    shape = chrono.ChVisualShapeSpring(0.045, 80, 12)
    shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return system, mass, spring


def simulate(duration, step):
    system, mass, spring = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, mass, spring


def print_state(system, mass, spring):
    length = spring.GetLength()
    extension = length - REST_LENGTH
    speed = mass.GetPosDt().x
    analytic_force = -(STIFFNESS * extension + DAMPING * speed)
    print(
        f"t={system.GetChTime():.4f} x={mass.GetPos().x:+.8f} vx={speed:+.8f} "
        f"spring_length={length:+.8f} extension={extension:+.8f} spring_force={spring.GetForce():+.8f} "
        f"analytic_force={analytic_force:+.8f} rest_length={REST_LENGTH:.3f} k={STIFFNESS:.1f} c={DAMPING:.1f} "
        f"bodies={system.GetNumBodies()} links=1"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, mass, spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono linear TSDA spring mass")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.55, 0.45, 1.8), chrono.ChVector3d(0.55, 0, 0))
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
