import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

MASS = 1.0
INERTIA = 1.0
STIFFNESS = 5000.0
DAMPING_Y = STIFFNESS * 0.01
STEP = 1.0e-4


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def diagonal_matrix(values):
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for i, value in enumerate(values):
        matrix.SetItem(i, i, float(value))
    return matrix


def make_reference_frame(system):
    ground = chrono.ChBody()
    ground.SetName("six-dof bushing ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    rail = chrono.ChVisualShapeBox(0.18, 1.15, 0.025)
    rail.SetColor(color(0.48, 0.48, 0.50))
    rail.SetOpacity(0.45)
    ground.AddVisualShape(rail, chrono.ChFramed(vec(0.12, 0.50, -0.18)))
    target = chrono.ChVisualShapeSphere(0.045)
    target.SetColor(color(0.05, 0.05, 0.055))
    ground.AddVisualShape(target, chrono.ChFramed(vec(0, 1, 0)))
    system.AddBody(ground)
    return ground


def make_body(system):
    body = chrono.ChBodyEasyBox(0.09, 0.09, 0.20, 1000, True, False)
    body.SetName("launched rigid body with bushing")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(INERTIA, INERTIA, INERTIA))
    body.SetPos(vec(0, 0, 0))
    body.SetPosDt(vec(0, 10, 0))
    body.SetAngVelLocal(vec(2.0 * math.pi * 4.0, 0, 0))
    body.GetVisualShape(0).SetColor(color(0.95, 0.35, 0.30))
    marker = chrono.ChVisualShapeSphere(0.028)
    marker.SetColor(color(0.96, 0.78, 0.08))
    body.AddVisualShape(marker, chrono.ChFramed(vec(0.1, 0.1, 0.1)))
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    ground = make_reference_frame(system)
    body = make_body(system)

    stiffness = diagonal_matrix([STIFFNESS, STIFFNESS, STIFFNESS, STIFFNESS, STIFFNESS, STIFFNESS])
    damping = diagonal_matrix([0, DAMPING_Y, 0, STIFFNESS * 0.001, 0, 0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName("six-dof rigid-body spring damper bushing")
    bushing.Initialize(ground, body, chrono.ChFramed(vec(0, 1, 0)), stiffness, damping)
    system.AddLink(bushing)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.SetName("offset coil showing bushing compliance")
    visual_spring.Initialize(body, ground, True, vec(0.12, 0, 0), vec(0.12, 1, 0))
    visual_spring.SetRestLength(visual_spring.GetLength())
    visual_spring.SetSpringCoefficient(0)
    visual_spring.SetDampingCoefficient(0)
    spring_shape = chrono.ChVisualShapeSpring(0.12, 120, 14)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    visual_spring.AddVisualShape(spring_shape)
    system.AddLink(visual_spring)
    return system, body, bushing, visual_spring


def marker_point(body):
    return body.TransformPointLocalToParent(vec(0.1, 0.1, 0.1))


def simulate(duration, step):
    system, body, bushing, visual_spring = build_system()
    max_y = body.GetPos().y
    max_speed = 0.0
    max_marker_sum = -1.0e30
    while system.GetChTime() < duration - 1.0e-14:
        velocity = body.GetPosDt()
        max_speed = max(max_speed, norm(velocity))
        max_y = max(max_y, body.GetPos().y)
        marker = marker_point(body)
        max_marker_sum = max(max_marker_sum, marker.x + marker.y)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    velocity = body.GetPosDt()
    max_speed = max(max_speed, norm(velocity))
    max_y = max(max_y, body.GetPos().y)
    marker = marker_point(body)
    max_marker_sum = max(max_marker_sum, marker.x + marker.y)
    return system, body, bushing, visual_spring, max_y, max_speed, max_marker_sum


def print_state(system, body, bushing, visual_spring, max_y, max_speed, max_marker_sum):
    pos = body.GetPos()
    vel = body.GetPosDt()
    omega = body.GetAngVelLocal()
    marker = marker_point(body)
    spring_extension = visual_spring.GetLength() - visual_spring.GetRestLength()
    displacement_to_anchor = norm(pos - vec(0, 1, 0))
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) omega_local=({omega.x:+.6f},{omega.y:+.6f},{omega.z:+.6f}) "
        f"marker_sum={marker.x + marker.y:+.8f} max_marker_sum={max_marker_sum:+.8f} "
        f"displacement_to_anchor={displacement_to_anchor:+.8f} max_y={max_y:+.8f} max_speed={max_speed:+.8f} "
        f"spring_length={visual_spring.GetLength():+.8f} spring_extension={spring_extension:+.8f} "
        f"k_diag={STIFFNESS:.1f} damping_y={DAMPING_Y:.1f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, body, bushing, visual_spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono six-dof bushing spring damper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.45, 1.4, 3.0), vec(0.0, 0.6, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.1)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

