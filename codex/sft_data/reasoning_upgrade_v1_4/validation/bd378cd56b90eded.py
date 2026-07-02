import argparse

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"


STIFFNESS = 2000.0
DAMPING = 20.0
LOAD = 1.0
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBodyEasyBox(0.08, 0.08, 0.08, 1000, True, False)
    ground.SetFixed(True)
    ground.SetPos(chrono.ChVector3d(0, 0, 0))
    ground.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    system.AddBody(ground)

    rail = chrono.ChBodyEasyBox(0.75, 0.025, 0.025, 1000, True, False)
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(0.25, -0.13, 0))
    rail.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(rail)

    body = chrono.ChBodyEasyBox(0.12, 0.08, 0.08, 1000, True, False)
    body.SetMass(1.0)
    body.SetInertiaXX(chrono.ChVector3d(1, 1, 1))
    body.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(body)

    prismatic = chrono.ChLinkLockPrismatic()
    prismatic.Initialize(body, ground, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(prismatic)

    spring = chrono.ChLinkTSDA()
    spring.Initialize(body, ground, True, chrono.ChVector3d(0, 0.0, 0), chrono.ChVector3d(0, 0.0, 0))
    spring.SetRestLength(0.0)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 80, 10)
    spring_shape.SetColor(color(0.86, 0.18, 0.12))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    guide_spring = chrono.ChLinkTSDA()
    guide_spring.Initialize(body, ground, True, chrono.ChVector3d(0, 0.12, 0), chrono.ChVector3d(0, 0.36, 0))
    guide_spring.SetRestLength(0.24)
    guide_spring.SetSpringCoefficient(0.0)
    guide_spring.SetDampingCoefficient(0.0)
    guide_shape = chrono.ChVisualShapeSpring(0.045, 90, 10)
    guide_shape.SetColor(color(0.86, 0.18, 0.12))
    guide_spring.AddVisualShape(guide_shape)
    system.AddLink(guide_spring)

    force = chrono.ChForce()
    force.SetF_x(chrono.ChFunctionConst(LOAD))
    body.AddForce(force)
    return system, ground, rail, body, spring, guide_spring


def simulate(duration, step):
    system, ground, rail, body, spring, guide_spring = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, ground, rail, body, spring, guide_spring


def print_state(system, body, spring):
    x = body.GetPos().x
    vx = body.GetPosDt().x
    expected_static_x = LOAD / STIFFNESS
    print(
        f"t={system.GetChTime():.4f} x={x:+.8f} vx={vx:+.8f} spring_length={spring.GetLength():+.8f} "
        f"stretch={spring.GetLength():+.8f} spring_force={spring.GetForce():+.8f} "
        f"k={STIFFNESS:.1f} c={DAMPING:.1f} load={LOAD:.1f} static_x=F/k={expected_static_x:+.8f} "
        f"bodies={system.GetNumBodies()} physical_links=2 visual_links=1 total_links={system.GetNumLinks()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, ground, rail, body, spring, guide_spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono prismatic spring-damper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.18, 0.38, 0.55), chrono.ChVector3d(0.04, 0, 0))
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
        system, ground, rail, body, spring, guide_spring = simulate(args.duration, args.step)
        print_state(system, body, spring)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
