import argparse

import pychrono as chrono

RECORD_VARIANT = "precise"


STIFFNESS = 500.0
DAMPING_Y = 5.0
INITIAL_VY = 1000.0
STEP = 0.0001
MASS = 1.0


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def diagonal_matrix(values):
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for i, value in enumerate(values):
        matrix.SetItem(i, i, float(value))
    return matrix


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    body = chrono.ChBodyEasyBox(0.12, 0.12, 0.12, 1000, True, False)
    body.SetName("bushing-launched rigid body")
    body.SetMass(MASS)
    body.SetInertiaXX(chrono.ChVector3d(1, 1, 1))
    body.SetPosDt(chrono.ChVector3d(0, INITIAL_VY, 0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(body)

    stiffness = diagonal_matrix([STIFFNESS, STIFFNESS, STIFFNESS, 0, 0, 0])
    damping = diagonal_matrix([0, DAMPING_Y, 0, 0, 0, 0])
    bushing = chrono.ChLinkBushing()
    bushing.Initialize(ground, body, chrono.ChFramed(chrono.ChVector3d(0, 0, 0)), stiffness, damping)
    system.AddLink(bushing)

    anchor = chrono.ChBodyEasySphere(0.035, 1000, True, False)
    anchor.SetName("bushing origin marker")
    anchor.SetFixed(True)
    anchor.GetVisualShape(0).SetColor(color(0.1, 0.1, 0.1))
    system.AddBody(anchor)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.Initialize(body, ground, True, chrono.ChVector3d(0.12, 0, 0), chrono.ChVector3d(0.12, 0, 0))
    visual_spring.SetSpringCoefficient(0.0)
    visual_spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeSpring(0.16, 140, 18)
    shape.SetColor(color(0.85, 0.18, 0.12))
    visual_spring.AddVisualShape(shape)
    system.AddLink(visual_spring)
    return system, body, bushing, visual_spring


def simulate(duration, step):
    system, body, bushing, visual_spring = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, body, bushing, visual_spring


def print_state(system, body, bushing, visual_spring):
    pos = body.GetPos()
    vel = body.GetPosDt()
    force = bushing.GetForce()
    energy_proxy = 0.5 * MASS * vel.y * vel.y + 0.5 * STIFFNESS * pos.y * pos.y
    print(
        f"t={system.GetChTime():.4f} y={pos.y:+.8f} vy={vel.y:+.8f} "
        f"bushing_force_y={force.y:+.8f} energy_proxy={energy_proxy:+.8f} "
        f"k={STIFFNESS:.1f} damping_y={DAMPING_Y:.1f} initial_vy={INITIAL_VY:.1f} "
        f"visual_spring_length={visual_spring.GetLength():+.6f} bodies={system.GetNumBodies()} links=2"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, body, bushing, visual_spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono rigid-body bushing launch")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.4, 1.3, 2.6), chrono.ChVector3d(0.1, 0.6, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
