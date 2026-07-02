import argparse

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

STIFFNESS = 500.0
DAMPING_Y = 5.0
INITIAL_VY = 1000.0
MASS = 1.0
STEP = 0.0001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def diagonal_matrix(values):
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for index, value in enumerate(values):
        matrix.SetItem(index, index, float(value))
    return matrix


def add_visible_ground(system):
    ground = chrono.ChBody()
    ground.SetName("visible fixed bushing frame")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    anchor = chrono.ChVisualShapeSphere(0.045)
    anchor.SetColor(color(0.05, 0.05, 0.05))
    ground.AddVisualShape(anchor, chrono.ChFramed(vec(0.0, 0.0, 0.0)))
    rail = chrono.ChVisualShapeBox(0.10, 0.70, 0.025)
    rail.SetColor(color(0.45, 0.45, 0.48))
    rail.SetOpacity(0.45)
    ground.AddVisualShape(rail, chrono.ChFramed(vec(0.0, 0.35, -0.14)))
    system.AddBody(ground)
    return ground


def add_box(system):
    body = chrono.ChBodyEasyBox(0.12, 0.12, 0.12, 1000.0, True, False)
    body.SetName("high speed bushing box")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(1.0, 1.0, 1.0))
    body.SetPos(vec(0.0, 0.0, 0.0))
    body.SetPosDt(vec(0.0, INITIAL_VY, 0.0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    ground = add_visible_ground(system)
    body = add_box(system)

    stiffness = diagonal_matrix([STIFFNESS, STIFFNESS, STIFFNESS, 0.0, 0.0, 0.0])
    damping = diagonal_matrix([0.0, DAMPING_Y, 0.0, 0.0, 0.0, 0.0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName("translational bushing spring damper")
    bushing.Initialize(ground, body, chrono.ChFramed(vec(0.0, 0.0, 0.0)), stiffness, damping)
    system.AddLink(bushing)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.SetName("zero force coil visual")
    visual_spring.Initialize(body, ground, True, vec(0.12, 0.0, 0.0), vec(0.12, 0.0, 0.0))
    visual_spring.SetRestLength(visual_spring.GetLength())
    visual_spring.SetSpringCoefficient(0.0)
    visual_spring.SetDampingCoefficient(0.0)
    coil = chrono.ChVisualShapeSpring(0.16, 140, 18)
    coil.SetColor(color(0.85, 0.18, 0.12))
    visual_spring.AddVisualShape(coil)
    system.AddLink(visual_spring)
    system.DoAssembly(0)
    return system, {"ground": ground, "body": body, "bushing": bushing, "visual_spring": visual_spring}


def simulate(duration, step):
    system, items = build_system()
    max_y = items["body"].GetPos().y
    max_speed_y = abs(items["body"].GetPosDt().y)
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_y = max(max_y, items["body"].GetPos().y)
        max_speed_y = max(max_speed_y, abs(items["body"].GetPosDt().y))
    return system, items, max_y, max_speed_y


def print_state(system, items, max_y, max_speed_y):
    body = items["body"]
    bushing = items["bushing"]
    visual_spring = items["visual_spring"]
    pos = body.GetPos()
    vel = body.GetPosDt()
    reported_ground_force_y = bushing.GetForce().y
    model_body_force_y = -(STIFFNESS * pos.y + DAMPING_Y * vel.y)
    reported_body_force_y = -reported_ground_force_y
    energy_proxy = 0.5 * MASS * vel.y * vel.y + 0.5 * STIFFNESS * pos.y * pos.y
    print(
        f"t={system.GetChTime():.4f} y={pos.y:+.8f} vy={vel.y:+.8f} "
        f"reported_ground_force_y={reported_ground_force_y:+.8f} reported_body_force_y={reported_body_force_y:+.8f} "
        f"model_body_force_y={model_body_force_y:+.8f} force_error_y={reported_body_force_y - model_body_force_y:+.3e} "
        f"energy_proxy={energy_proxy:+.8f} max_y={max_y:+.8f} max_abs_vy={max_speed_y:+.8f} "
        f"k={STIFFNESS:.1f} damping_y={DAMPING_Y:.1f} initial_vy={INITIAL_VY:.1f} mass={MASS:.1f} "
        f"visual_spring_length={visual_spring.GetLength():+.6f} visual_spring_force={visual_spring.GetForce():+.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links={system.GetNumLinks()} "
        f"bushing=ChLinkBushing visual_spring=zero_force_ChLinkTSDA all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono rigid-body bushing launch")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.4, 1.3, 2.6), vec(0.1, 0.6, 0.0))
    vis.AddTypicalLights()
    max_y = items["body"].GetPos().y
    max_speed_y = abs(items["body"].GetPosDt().y)
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_y = max(max_y, items["body"].GetPos().y)
        max_speed_y = max(max_speed_y, abs(items["body"].GetPosDt().y))
    print_state(system, items, max_y, max_speed_y)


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
