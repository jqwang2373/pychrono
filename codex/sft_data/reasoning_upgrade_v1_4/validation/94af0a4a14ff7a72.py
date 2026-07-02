import argparse

import pychrono as chrono

RECORD_VARIANT = "nl2api_precise"


ANCHOR = chrono.ChVector3d(1, 1, 0)
MASS = 5.0
STIFFNESS = 5000.0
DAMPING_Y = 250.0
LOAD_Y = -5.0
STEP = 0.001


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

    mass = chrono.ChBodyEasySphere(0.055, 1000, True, False)
    mass.SetName("cartesian bushing mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(ANCHOR)
    mass.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    system.AddBody(mass)

    stiffness = diagonal_matrix([STIFFNESS, STIFFNESS, STIFFNESS, 0, 0, 0])
    damping = diagonal_matrix([0, DAMPING_Y, 0, 0, 0, 0])
    bushing = chrono.ChLinkBushing()
    bushing.Initialize(ground, mass, chrono.ChFramed(ANCHOR), stiffness, damping)
    system.AddLink(bushing)

    force = chrono.ChForce()
    force.SetF_y(chrono.ChFunctionConst(LOAD_Y))
    mass.AddForce(force)

    anchor = chrono.ChBodyEasySphere(0.035, 1000, True, False)
    anchor.SetName("bushing anchor marker")
    anchor.SetFixed(True)
    anchor.SetPos(ANCHOR)
    anchor.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    system.AddBody(anchor)

    rail = chrono.ChBodyEasyBox(0.02, 0.72, 0.02, 1000, True, False)
    rail.SetName("cartesian y reference")
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(ANCHOR.x - 0.12, ANCHOR.y - 0.05, ANCHOR.z))
    rail.GetVisualShape(0).SetColor(color(0.48, 0.48, 0.48))
    system.AddBody(rail)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.Initialize(
        mass,
        ground,
        True,
        chrono.ChVector3d(0.14, 0, 0),
        chrono.ChVector3d(ANCHOR.x + 0.14, ANCHOR.y + 0.30, ANCHOR.z),
    )
    visual_spring.SetRestLength(0.30)
    visual_spring.SetSpringCoefficient(0.0)
    visual_spring.SetDampingCoefficient(0.0)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 70, 9)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    visual_spring.AddVisualShape(spring_shape)
    system.AddLink(visual_spring)
    return system, mass, bushing, visual_spring


def simulate(duration, step):
    system, mass, bushing, visual_spring = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, mass, bushing, visual_spring


def print_state(system, mass, bushing, visual_spring):
    displacement = mass.GetPos() - ANCHOR
    velocity = mass.GetPosDt()
    bushing_force = bushing.GetForce()
    static_y = LOAD_Y / STIFFNESS
    print(
        f"t={system.GetChTime():.4f} disp=({displacement.x:+.8f},{displacement.y:+.8f},{displacement.z:+.8f}) "
        f"vel=({velocity.x:+.8f},{velocity.y:+.8f},{velocity.z:+.8f}) "
        f"static_y=F/k={static_y:+.8f} bushing_force=({bushing_force.x:+.6f},{bushing_force.y:+.6f},{bushing_force.z:+.6f}) "
        f"kxyz=({STIFFNESS:.1f},{STIFFNESS:.1f},{STIFFNESS:.1f}) damping_y={DAMPING_Y:.1f} load_y={LOAD_Y:+.1f} "
        f"visual_spring_length={visual_spring.GetLength():+.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links=2 all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, mass, bushing, visual_spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Cartesian bushing spring-damper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.0, 1.25, 1.45), chrono.ChVector3d(1.0, 0.92, 0))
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

