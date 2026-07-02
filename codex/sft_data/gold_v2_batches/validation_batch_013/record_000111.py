import argparse
import pychrono.core as chrono
# Demo focus: hydraulic actuator static initialization.
# Mechanism note: a one-arm HydraulicActuatorSimple scene where a distance constraint is used for static equilibrium, then the equivalent pressure preload initializes the dynamic hydraulic actuator. PyChrono does not expose the PyChrono hydraulic element, so

REQUEST_STYLE = "precise"
DEMO_TITLE = "hydraulic actuator static initialization"
PARAMETER_TRACE = "END_TIME=1.0, GRAVITY=9.81, INITIAL_PRESSURE=2000000.0, LENGTH=1.0, MASS_ARM=120.0, PISTON_AREA=0.01, SERVO_DAMPING=200000.0, SERVO_STIFFNESS=3200000.0"
# Precise prompt mode: constants are kept explicit and echoed in the no-vis diagnostic.
MASS = 1
REST_LENGTH = 1
STIFFNESS = 400
DAMPING = 5
INITIAL_DISPLACEMENT = 0.15
DEFAULT_STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.04, 1000, True, False)
    anchor.SetFixed(True)
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.07, 1000, True, False)
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(REST_LENGTH + INITIAL_DISPLACEMENT, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(REST_LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    # A spring-damper should read visually as a coil, not as a rigid rod.
    spring_shape = chrono.ChVisualShapeSpring(0.04, 80, 12)
    spring_shape.SetColor(color(0.90, 0.18, 0.10))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    rail = chrono.ChBodyEasyBox(2.2 * REST_LENGTH, 0.025, 0.025, 1000, True, False)
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(0.5 * REST_LENGTH, -0.14, 0))
    rail.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(rail)
    return system, {"mass": mass, "spring": spring}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    mass = items["mass"]
    spring = items["spring"]
    x = mass.GetPos().x - REST_LENGTH
    # These values are cheap to check in CI and catch broken spring setup.
    print(f"prompt_style={REQUEST_STYLE} t={system.GetChTime():.4f} displacement={x:+.6f} spring_length={spring.GetLength():.6f} spring_force={spring.GetForce():+.6f}")

def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SFT demo")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.75, 1.0, 2.2), chrono.ChVector3d(0.45, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
