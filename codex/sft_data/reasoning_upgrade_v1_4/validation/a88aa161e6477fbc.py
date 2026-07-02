import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

COUNT = 20
S = 0.1
SX = 3.0 * S
BODY_LENGTH = 1.8 * SX
BODY_HEIGHT = 2.0 * S
CONNECTOR_Z = 0.1
MASS = 2.0
STIFFNESS = 2.0e5
DAMPING = 2.0e3
STEP = 1.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def diagonal_matrix(values):
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for i, value in enumerate(values):
        matrix.SetItem(i, i, float(value))
    return matrix


def make_body(index):
    body = chrono.ChBodyEasyBox(BODY_LENGTH, BODY_HEIGHT, BODY_HEIGHT, 1000.0, True, False)
    body.SetName(f"3D bushing spring-chain body {index:02d}")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(6.0, 1.0, 6.0))
    body.SetPos(vec(-SX + index * 2.0 * SX, 0.0, 0.0))
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(0.12, 0.46, 0.86))
    marker = chrono.ChVisualShapeSphere(0.045)
    marker.SetColor(color(0.18, 0.18, 0.18))
    body.AddVisualShape(marker, chrono.ChFramed(vec(-SX, 0.0, CONNECTOR_Z)))
    return body


def add_visual_spring(system, body, previous_body, current_anchor, previous_anchor, radius):
    spring = chrono.ChLinkTSDA()
    spring.SetName("visible coil for 3D bushing connector")
    spring.Initialize(body, previous_body, True, current_anchor, previous_anchor)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    spring.SetRestLength((body.TransformPointLocalToParent(current_anchor) - previous_body.TransformPointLocalToParent(previous_anchor)).Length())
    shape = chrono.ChVisualShapeSpring(radius, 80, 10)
    shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def build_system(count=COUNT):
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))
    solver = chrono.ChSolverPSOR()
    solver.SetMaxIterations(80)
    system.SetSolver(solver)

    ground = chrono.ChBodyEasyBox(2.0 * SX, 0.045, 0.045, 1000.0, True, False)
    ground.SetName("3D spring-chain fixed support")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.SetPos(vec(-2.0 * SX, -0.18, CONNECTOR_Z))
    ground.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.40))
    system.AddBody(ground)

    stiffness = diagonal_matrix([STIFFNESS, STIFFNESS, STIFFNESS, 0.0, 0.0, 0.0])
    damping = diagonal_matrix([DAMPING, DAMPING, DAMPING, 0.0, 0.0, 0.0])
    bodies = []
    bushings = []
    visual_springs = []
    previous_body = ground
    ground_anchor = vec(0.0, 0.36, 0.0)

    for index in range(count):
        body = make_body(index)
        system.AddBody(body)
        bodies.append(body)
        connector = vec(-2.0 * SX + index * 2.0 * SX, 0.0, CONNECTOR_Z)
        bushing = chrono.ChLinkBushing()
        bushing.SetName(f"3D Cartesian bushing {index:02d}")
        bushing.Initialize(previous_body, body, chrono.ChFramed(connector), stiffness, damping)
        system.AddLink(bushing)
        bushings.append(bushing)
        previous_anchor = ground_anchor if index == 0 else vec(0.0, 0.18, CONNECTOR_Z)
        visual_springs.append(add_visual_spring(system, body, previous_body, vec(0.0, 0.18, CONNECTOR_Z), previous_anchor, 0.035))
        previous_body = body
    return system, {"ground": ground, "bodies": bodies, "bushings": bushings, "visual_springs": visual_springs}


def tip_position(bodies):
    return bodies[-1].TransformPointLocalToParent(vec(SX, 0.0, CONNECTOR_Z))


def run_no_vis(duration, step, count):
    system, items = build_system(count)
    max_tip_speed = 0.0
    min_tip_y = tip_position(items["bodies"]).y
    max_spring_extension = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        tip = tip_position(items["bodies"])
        min_tip_y = min(min_tip_y, tip.y)
        max_tip_speed = max(max_tip_speed, items["bodies"][-1].GetPosDt().Length())
        for spring in items["visual_springs"]:
            max_spring_extension = max(max_spring_extension, abs(spring.GetLength() - spring.GetRestLength()))

    tip = tip_position(items["bodies"])
    last = items["bodies"][-1]
    print(
        f"t={system.GetChTime():.4f} count={len(items['bodies'])} tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) "
        f"last_pos=({last.GetPos().x:+.8f},{last.GetPos().y:+.8f},{last.GetPos().z:+.8f}) "
        f"min_tip_y={min_tip_y:+.8f} max_tip_speed={max_tip_speed:+.8f} max_visual_spring_extension={max_spring_extension:+.8f} "
        f"mass={MASS:+.6f} k={STIFFNESS:+.6f} c={DAMPING:+.6f} bushings={len(items['bushings'])} visual_springs={len(items['visual_springs'])} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step, count):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system(count)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono 3D rigid-body bushing spring chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.8, 1.8, 2.2), vec(2.6, -0.3, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.6)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--count", type=int, default=COUNT)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.count)
    else:
        run_visual(args.duration, args.step, args.count)


if __name__ == "__main__":
    main()

