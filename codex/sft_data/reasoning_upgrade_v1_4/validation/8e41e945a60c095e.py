import argparse

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

REST_LENGTH = 1.0
INITIAL_LENGTH = 1.05
STIFFNESS = 100.0
DAMPING = 1.0
MASS = 1.0
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def add_anchor(system):
    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("visible fixed spring anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.06, 0.06, 0.06))
    system.AddBody(anchor)
    return anchor


def add_mass(system):
    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("one kilogram TSDA spring mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(INITIAL_LENGTH, 0.0, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.36, 0.88))
    system.AddBody(mass)
    return mass


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    anchor = add_anchor(system)
    mass = add_mass(system)

    spring = chrono.ChLinkTSDA()
    spring.SetName("linear TSDA coil spring")
    spring.Initialize(mass, anchor, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(REST_LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    coil = chrono.ChVisualShapeSpring(0.045, 90, 12)
    coil.SetColor(color(0.86, 0.18, 0.10))
    spring.AddVisualShape(coil)
    system.AddLink(spring)
    system.DoAssembly(0)
    return system, {"anchor": anchor, "mass": mass, "spring": spring}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    spring = items["spring"]
    length = spring.GetLength()
    extension = length - REST_LENGTH
    vx = mass.GetPosDt().x
    spring_force = spring.GetForce()
    analytic_force = -(STIFFNESS * extension + DAMPING * vx)
    print(
        f"t={system.GetChTime():.4f} x={mass.GetPos().x:+.8f} vx={vx:+.8f} "
        f"spring_length={length:+.8f} extension={extension:+.8f} "
        f"spring_force={spring_force:+.8f} analytic_force={analytic_force:+.8f} "
        f"force_error={spring_force - analytic_force:+.3e} rest_length={REST_LENGTH:.3f} "
        f"k={STIFFNESS:.1f} c={DAMPING:.1f} mass={MASS:.1f} "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links={system.GetNumLinks()} "
        f"spring=ChLinkTSDA visual=ChVisualShapeSpring all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono linear TSDA spring-mass oscillator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, 0.55, 1.75), vec(0.55, 0.0, 0.0))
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
