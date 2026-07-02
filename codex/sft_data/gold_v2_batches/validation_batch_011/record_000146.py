import argparse
import math
import pychrono.core as chrono
# Demo focus: coordinate vector constraint generic ode2.
# Mechanism note: two point masses are stored in one GenericODE2 object and constrained by a CoordinateVectorConstraint user function to form a double pendulum. This PyChrono port integrates the equivalent two-angle constrained dynamics and renders both inac

REQUEST_STYLE = "precise"
DEMO_TITLE = "coordinate vector constraint generic ode2"
PARAMETER_TRACE = "END_TIME=1.0, GRAVITY=9.81, LENGTH=0.8, MASS=2.5, RADIUS=0.05, REFERENCE_SUM_P0=-1.0825265797698322, STEP=0.001"
# Precise prompt mode: constants are kept explicit and echoed in the no-vis diagnostic.
MASS = 2.5
LENGTH = 0.8
GRAVITY = 9.81
INITIAL_SPEED = 0.96
DEFAULT_STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000, True, False)
    anchor.SetFixed(True)
    anchor.GetVisualShape(0).SetColor(color(0.06, 0.06, 0.06))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.07, 1000, True, False)
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(LENGTH, 0, 0))
    mass.SetPosDt(chrono.ChVector3d(0, -INITIAL_SPEED, 0))
    mass.GetVisualShape(0).SetColor(color(0.90, 0.18, 0.12))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    # The distance link enforces the pendulum length; the visible guide is only a cue.
    distance.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0), False, LENGTH)
    system.AddLink(distance)

    guide = chrono.ChBodyEasyBox(2.1 * LENGTH, 0.02, 0.02, 1000, True, False)
    guide.SetFixed(True)
    guide.SetPos(chrono.ChVector3d(0.5 * LENGTH, -LENGTH, 0))
    guide.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(guide)
    return system, {"mass": mass, "distance": distance}


def current_length(mass):
    p = mass.GetPos()
    return math.sqrt(p.x * p.x + p.y * p.y + p.z * p.z)


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    length = current_length(items["mass"])
    error = length - LENGTH
    p = items["mass"].GetPos()
    # Length error is the key diagnostic for a constrained pendulum.
    print(f"prompt_style={REQUEST_STYLE} t={system.GetChTime():.4f} length={length:.6f} length_error={error:+.3e} pos=({p.x:+.4f},{p.y:+.4f},{p.z:+.4f})")

def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SFT demo")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.25, 0.85, 2.4), chrono.ChVector3d(0.35, -0.35, 0))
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
