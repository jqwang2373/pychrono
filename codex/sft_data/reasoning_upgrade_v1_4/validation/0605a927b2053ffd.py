import argparse

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

ANCHOR = chrono.ChVector3d(1.0, 1.0, 0.0)
MASS = 5.0
STIFFNESS = 5000.0
DAMPING_Y = 250.0
LOAD_Y = -5.0
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def diagonal_matrix(values):
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for i, value in enumerate(values):
        matrix.SetItem(i, i, float(value))
    return matrix


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("visible fixed bushing anchor")
    anchor.SetFixed(True)
    anchor.SetPos(ANCHOR)
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("cartesian bushing mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(ANCHOR)
    mass.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    system.AddBody(mass)

    stiffness = diagonal_matrix([STIFFNESS, STIFFNESS, STIFFNESS, 0.0, 0.0, 0.0])
    damping = diagonal_matrix([0.0, DAMPING_Y, 0.0, 0.0, 0.0, 0.0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName("physical cartesian bushing")
    bushing.Initialize(anchor, mass, chrono.ChFramed(ANCHOR), stiffness, damping)
    system.AddLink(bushing)

    load = chrono.ChForce()
    load.SetF_y(chrono.ChFunctionConst(LOAD_Y))
    mass.AddForce(load)

    rail = chrono.ChBodyEasyBox(0.025, 0.72, 0.025, 1000.0, True, False)
    rail.SetName("visible y reference rail")
    rail.SetFixed(True)
    rail.SetPos(vec(ANCHOR.x - 0.13, ANCHOR.y - 0.06, ANCHOR.z))
    rail.GetVisualShape(0).SetColor(color(0.48, 0.48, 0.48))
    system.AddBody(rail)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.SetName("zero force coil visual")
    visual_spring.Initialize(
        mass,
        anchor,
        True,
        vec(0.14, 0.0, 0.0),
        vec(0.14, 0.30, 0.0),
    )
    visual_spring.SetRestLength(0.30)
    visual_spring.SetSpringCoefficient(0.0)
    visual_spring.SetDampingCoefficient(0.0)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 70, 9)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    visual_spring.AddVisualShape(spring_shape)
    system.AddLink(visual_spring)
    system.DoAssembly(0)
    return system, {"anchor": anchor, "mass": mass, "bushing": bushing, "visual_spring": visual_spring, "load": load, "rail": rail}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    bushing = items["bushing"]
    visual_spring = items["visual_spring"]
    displacement = mass.GetPos() - ANCHOR
    velocity = mass.GetPosDt()
    reported_force = bushing.GetForce()
    model_restoring_y = -STIFFNESS * displacement.y - DAMPING_Y * velocity.y
    static_y = LOAD_Y / STIFFNESS
    print(
        f"t={system.GetChTime():.4f} disp=({displacement.x:+.8f},{displacement.y:+.8f},{displacement.z:+.8f}) "
        f"vel=({velocity.x:+.8f},{velocity.y:+.8f},{velocity.z:+.8f}) "
        f"static_y=F/k={static_y:+.8f} static_error_y={displacement.y - static_y:+.3e} "
        f"bushing_force_reported=({reported_force.x:+.6f},{reported_force.y:+.6f},{reported_force.z:+.6f}) "
        f"model_restoring_y={model_restoring_y:+.6f} force_balance_y={model_restoring_y + LOAD_Y:+.6f} "
        f"kxyz=({STIFFNESS:.1f},{STIFFNESS:.1f},{STIFFNESS:.1f}) damping_y={DAMPING_Y:.1f} load_y={LOAD_Y:+.1f} "
        f"visual_spring_length={visual_spring.GetLength():+.6f} bodies={system.GetNumBodies()} visible_bodies=3 "
        f"links={system.GetNumLinks()} bushing=ChLinkBushing visual_spring=zero_force_ChLinkTSDA all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Cartesian bushing spring-damper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, 1.25, 1.45), vec(1.0, 0.92, 0.0))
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
