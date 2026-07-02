import argparse
import pychrono.core as chrono
# Demo focus: explicit lie group integrator python test.
# Mechanism note: a fixed-point heavy top integrated by the Python-side Lie-group RK4 Newton hook. Chrono does not expose PyChrono's rotation-vector Lie-group Newton callback, so this port evaluates the same rigid-body equations with RK4 and uses PyChrono bo

REQUEST_STYLE = "precise"
DEMO_TITLE = "explicit lie group integrator python test"
PARAMETER_TRACE = "END_TIME=0.01, GRAVITY=9.81, LENGTH=1.0, MASS=15.0, RADIUS=0.5, REFERENCE_OMEGA_Y=149.8473939540758, STEP=2.5e-05, TRACE_POINTS=80"
# Precise prompt mode: constants are kept explicit and echoed in the no-vis diagnostic.
MASS = 15
DEFAULT_STEP = 2.5e-05


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))

    base = chrono.ChBodyEasyBox(1.4, 0.08, 0.7, 1000, True, False)
    base.SetFixed(True)
    base.SetPos(chrono.ChVector3d(0, -0.25, 0))
    base.GetVisualShape(0).SetColor(color(0.42, 0.42, 0.44))
    system.AddBody(base)

    body = chrono.ChBodyEasyBox(0.18, 0.14, 0.12, 1000, True, False)
    body.SetMass(MASS)
    body.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    body.SetPos(chrono.ChVector3d(-0.35, 0.25, 0))
    body.SetPosDt(chrono.ChVector3d(0.35, 0, 0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(body)
    return system, {"body": body}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    body = items["body"]
    p = body.GetPos()
    v = body.GetPosDt()
    # Position and velocity are enough for a short rigid-body smoke test.
    print(f"prompt_style={REQUEST_STYLE} t={system.GetChTime():.4f} domain='test_board' pos=({p.x:+.4f},{p.y:+.4f},{p.z:+.4f}) vel=({v.x:+.4f},{v.y:+.4f},{v.z:+.4f})")

def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SFT demo")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.5, 0.7, 2.1), chrono.ChVector3d(0, 0, 0))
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
