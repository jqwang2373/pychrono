import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
WIDTH = 0.10
HEIGHT = 0.20
DENSITY = 1000.0
STEP = 0.002

K = 10000.0
KR = 250.0
STIFFNESS = [0.4 * K, 0.5 * K, 0.7 * K, KR, 2.0 * KR, 1.3 * KR]
DAMPING = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
INITIAL_VELOCITY = chrono.ChVector3d(0.0, 1.0, 2.0)
INITIAL_OMEGA = chrono.ChVector3d(8.5, 10.5, 16.0)

ROW_BODY_GROUND = -0.60
ROW_REVERSED_MARKERS = 0.15
ROW_FREE_PAIR = 1.10


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def diagonal_matrix(values):
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for i, value in enumerate(values):
        matrix.SetItem(i, i, float(value))
    return matrix


def make_body(name, position, tint, initial_velocity=None, initial_omega=None):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, HEIGHT, DENSITY, True, False)
    body.SetName(name)
    body.EnableCollision(False)
    body.SetPos(position)
    body.GetVisualShape(0).SetColor(tint)
    if initial_velocity is not None:
        body.SetPosDt(initial_velocity)
    if initial_omega is not None:
        body.SetAngVelParent(initial_omega)
    return body


def make_ground(name, y_position):
    ground = chrono.ChBodyEasyBox(LENGTH, WIDTH, 0.25, DENSITY, True, False)
    ground.SetName(name)
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.SetPos(vec(0.0, y_position, 0.0))
    ground.GetVisualShape(0).SetColor(color(0.12, 0.25, 0.82))
    return ground


def add_endpoint_marker(body, local_position, tint):
    marker = chrono.ChVisualShapeSphere(0.055)
    marker.SetColor(tint)
    body.AddVisualShape(marker, chrono.ChFramed(local_position))


def add_bushing(system, body_a, body_b, frame_position, name):
    bushing = chrono.ChLinkBushing()
    bushing.SetName(name)
    bushing.Initialize(body_a, body_b, chrono.ChFramed(frame_position), diagonal_matrix(STIFFNESS), diagonal_matrix(DAMPING))
    system.AddLink(bushing)
    return bushing


def add_visual_connector(system, body_a, body_b, local_a, local_b, name, tint):
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, local_a, local_b)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    spring.SetRestLength((body_a.TransformPointLocalToParent(local_a) - body_b.TransformPointLocalToParent(local_b)).Length())
    spring_shape = chrono.ChVisualShapeSpring(0.075, 90, 10)
    spring_shape.SetColor(tint)
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)
    add_endpoint_marker(body_a, local_a, color(0.96, 0.86, 0.10))
    add_endpoint_marker(body_b, local_b, color(0.96, 0.86, 0.10))
    return spring


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    plate = chrono.ChBodyEasyBox(2.15, 2.25, 0.025, DENSITY, True, False)
    plate.SetName("six-dof bushing reference plate")
    plate.SetFixed(True)
    plate.EnableCollision(False)
    plate.SetPos(vec(0.5, 0.28, -0.22))
    plate.GetVisualShape(0).SetColor(color(0.80, 0.80, 0.76))
    plate.GetVisualShape(0).SetOpacity(0.28)
    system.AddBody(plate)

    ground_1 = make_ground("body-ground bushing fixed body", ROW_BODY_GROUND)
    ground_2 = make_ground("reversed-order bushing fixed body", ROW_REVERSED_MARKERS)
    system.AddBody(ground_1)
    system.AddBody(ground_2)

    body_1 = make_body("body-ground bushing moving body", vec(LENGTH, ROW_BODY_GROUND, 0.0), color(0.88, 0.16, 0.12), INITIAL_VELOCITY, INITIAL_OMEGA)
    body_2 = make_body("reversed-order bushing moving body", vec(LENGTH, ROW_REVERSED_MARKERS, 0.0), color(0.12, 0.62, 0.24), INITIAL_VELOCITY, INITIAL_OMEGA)
    body_3a = make_body("free-pair bushing body A", vec(0.0, ROW_FREE_PAIR, 0.0), color(0.88, 0.16, 0.12), None, INITIAL_OMEGA)
    body_3b = make_body("free-pair bushing body B", vec(LENGTH, ROW_FREE_PAIR, 0.0), color(0.12, 0.62, 0.24), None, vec(-INITIAL_OMEGA.x, -INITIAL_OMEGA.y, -INITIAL_OMEGA.z))
    for body in (body_1, body_2, body_3a, body_3b):
        system.AddBody(body)

    bushings = [
        add_bushing(system, ground_1, body_1, vec(0.5, ROW_BODY_GROUND, 0.0), "ground-to-body six-dof bushing"),
        add_bushing(system, body_2, ground_2, vec(0.5, ROW_REVERSED_MARKERS, 0.0), "reversed-order six-dof bushing"),
        add_bushing(system, body_3a, body_3b, vec(0.5, ROW_FREE_PAIR, 0.0), "free-pair six-dof bushing"),
    ]
    visual_springs = [
        add_visual_connector(system, body_1, ground_1, vec(-0.5 * LENGTH, 0, 0), vec(0.5 * LENGTH, 0, 0), "ground-to-body coil visual", color(0.90, 0.20, 0.10)),
        add_visual_connector(system, body_2, ground_2, vec(-0.5 * LENGTH, 0, 0), vec(0.5 * LENGTH, 0, 0), "reversed-order coil visual", color(0.90, 0.20, 0.10)),
        add_visual_connector(system, body_3a, body_3b, vec(0.5 * LENGTH, 0, 0), vec(-0.5 * LENGTH, 0, 0), "free-pair coil visual", color(0.90, 0.20, 0.10)),
    ]
    return system, {"body_1": body_1, "body_2": body_2, "body_3a": body_3a, "body_3b": body_3b, "bushings": bushings, "visual_springs": visual_springs}


def pair_gap(items):
    a = items["body_3a"].TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    b = items["body_3b"].TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    return norm(b - a)


def run_no_vis(duration, step):
    system, items = build_system()
    max_p1 = 0.0
    max_p2 = 0.0
    max_gap = pair_gap(items)
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        p1 = items["body_1"].GetPos() - vec(LENGTH, ROW_BODY_GROUND, 0.0)
        p2 = items["body_2"].GetPos() - vec(LENGTH, ROW_REVERSED_MARKERS, 0.0)
        max_p1 = max(max_p1, norm(p1))
        max_p2 = max(max_p2, norm(p2))
        max_gap = max(max_gap, pair_gap(items))

    p1 = items["body_1"].GetPos() - vec(LENGTH, ROW_BODY_GROUND, 0.0)
    p2 = items["body_2"].GetPos() - vec(LENGTH, ROW_REVERSED_MARKERS, 0.0)
    omega3 = items["body_3a"].GetAngVelParent()
    result = norm(p1) + norm(p2) + 0.01 * norm(omega3)
    print(
        f"t={system.GetChTime():.4f} p1_norm={norm(p1):+.8f} p2_norm={norm(p2):+.8f} "
        f"max_p1_norm={max_p1:+.8f} max_p2_norm={max_p2:+.8f} pair_gap={pair_gap(items):+.8f} max_pair_gap={max_gap:+.8f} "
        f"omega3=({omega3.x:+.8f},{omega3.y:+.8f},{omega3.z:+.8f}) omega3_norm={norm(omega3):+.8f} result={result:+.8f} "
        f"k_diag={','.join(f'{v:.1f}' for v in STIFFNESS)} bushings={len(items['bushings'])} visual_springs={len(items['visual_springs'])} "
        f"endpoint_markers=6 bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono six-DOF bushing connector cases")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.55, -3.0, 2.0), vec(0.45, 0.25, 0.0))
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
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

