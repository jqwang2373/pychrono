import argparse

import pychrono as chrono

RECORD_VARIANT = "precise"


MASS = 5.0
STIFFNESS = 5000.0
DAMPING = 80.0
LOAD = 1.0
STEP = 0.001


class NonlinearCoordinateSpring(chrono.ForceFunctor):
    def __init__(self):
        super().__init__()

    def evaluate(self, time, rest_length, length, vel, link):
        u = length - rest_length
        return -(0.1 * STIFFNESS * u + STIFFNESS * u**3 + DAMPING * vel)


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def nonlinear_force(u, v):
    return -(0.1 * STIFFNESS * u + STIFFNESS * u**3 + DAMPING * v)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.055, 1000, True, False)
    mass.SetName("nonlinear coordinate mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(0, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.Initialize(mass, ground, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(0.0)
    spring._force_functor = NonlinearCoordinateSpring()
    spring.RegisterForceFunctor(spring._force_functor)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 80, 10)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    force = chrono.ChForce()
    force.SetF_x(chrono.ChFunctionConst(LOAD))
    mass.AddForce(force)

    rail = chrono.ChBodyEasyBox(0.22, 0.012, 0.012, 1000, True, False)
    rail.SetName("x guide rail")
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(0.07, -0.13, 0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0.13, 0), chrono.ChVector3d(0, 0.38, 0))
    visual_spring.SetRestLength(0.25)
    visual_spring.SetSpringCoefficient(0.0)
    visual_spring.SetDampingCoefficient(0.0)
    visual_shape = chrono.ChVisualShapeSpring(0.045, 90, 10)
    visual_shape.SetColor(color(0.85, 0.18, 0.12))
    visual_spring.AddVisualShape(visual_shape)
    system.AddLink(visual_spring)
    return system, mass, slider, spring, visual_spring


def simulate(duration, step):
    system, mass, slider, spring, visual_spring = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, mass, slider, spring, visual_spring


def print_state(system, mass, slider, spring, visual_spring):
    x = mass.GetPos().x
    vx = mass.GetPosDt().x
    analytic = nonlinear_force(x, vx)
    print(
        f"t={system.GetChTime():.4f} x={x:+.8f} vx={vx:+.8f} spring_length={spring.GetLength():+.8f} "
        f"spring_force={spring.GetForce():+.8f} analytic_force={analytic:+.8f} load={LOAD:+.1f} "
        f"k_linear={0.1 * STIFFNESS:.1f} k_cubic={STIFFNESS:.1f} damping={DAMPING:.1f} "
        f"visual_spring_length={visual_spring.GetLength():+.6f} bodies={system.GetNumBodies()} links=3"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, mass, slider, spring, visual_spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono nonlinear coordinate spring")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.10, 0.28, 0.62), chrono.ChVector3d(0.05, 0, 0))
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
