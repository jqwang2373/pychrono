import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
L0 = 0.5
L1 = LENGTH - L0
MASS = 2.0
RADIUS = 0.75
DISK_LENGTH = 0.2
STIFFNESS = 800.0
JXX = 0.5 * MASS * RADIUS**2
JYYZZ = 0.25 * MASS * RADIUS**2 + MASS * DISK_LENGTH**2 / 12.0
OMEGA0 = math.sqrt(2.0 * STIFFNESS / MASS)
DAMPING_RATIO = 0.002
DAMPING = 2.0 * OMEGA0 * DAMPING_RATIO * MASS
TORQUE_X = 0.2
EPS = 2.0e-3 * 0.74
STEP = 1.0e-3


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


def add_cylinder_between(body, p1, p2, radius, tint):
    segment = chrono.ChLineSegment(p1, p2)
    cylinder = chrono.ChVisualShapeCylinder(radius, segment.GetLength())
    cylinder.SetColor(tint)
    body.AddVisualShape(cylinder, segment.GetFrame())


def add_body_axes(body):
    add_cylinder_between(body, vec(0, 0, 0), vec(0.22, 0, 0), 0.006, color(0.92, 0.18, 0.12))
    add_cylinder_between(body, vec(0, 0, 0), vec(0, 0.22, 0), 0.006, color(0.12, 0.70, 0.20))
    add_cylinder_between(body, vec(0, 0, 0), vec(0, 0, 0.22), 0.006, color(0.12, 0.28, 0.88))


def make_support(system, name, position):
    support = chrono.ChBodyEasyBox(0.09, 0.09, 0.09, 1000.0, True, False)
    support.SetName(name)
    support.SetFixed(True)
    support.SetPos(position)
    support.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(support)
    return support


def make_rotor():
    rotor = chrono.ChBody()
    rotor.SetName("torque-driven eccentric Laval rotor")
    rotor.SetMass(MASS)
    rotor.SetInertiaXX(vec(JXX, JYYZZ, JYYZZ))
    rotor.SetPos(vec(L0 - 0.5 * LENGTH, EPS, 0))
    rotor.SetUseGyroTorque(True)
    rotor.EnableCollision(False)
    add_cylinder_between(rotor, vec(-0.5 * DISK_LENGTH, 0, 0), vec(0.5 * DISK_LENGTH, 0, 0), 0.18, color(0.18, 0.30, 0.86))
    add_cylinder_between(rotor, vec(-L0, -EPS, 0), vec(L1, -EPS, 0), 0.018, color(0.55, 0.55, 0.55))
    com_marker = chrono.ChVisualShapeSphere(0.025)
    com_marker.SetColor(color(0.12, 0.82, 0.20))
    rotor.AddVisualShape(com_marker)
    shaft_marker = chrono.ChVisualShapeSphere(0.020)
    shaft_marker.SetColor(color(0.95, 0.68, 0.08))
    rotor.AddVisualShape(shaft_marker, chrono.ChFramed(vec(0, -EPS, 0)))
    add_body_axes(rotor)
    return rotor


def add_bearing(system, support, rotor, anchor, rotor_local, stiffness, damping, index):
    k = diagonal_matrix([stiffness.x, stiffness.y, stiffness.z, 0, 0, 0])
    c = diagonal_matrix([damping.x, damping.y, damping.z, 0, 0, 0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName(f"runup bearing bushing {index}")
    bushing.Initialize(support, rotor, chrono.ChFramed(anchor), k, c)
    system.AddLink(bushing)

    visual = chrono.ChLinkTSDA()
    visual.SetName(f"visible runup bearing coil {index}")
    visual.Initialize(rotor, support, True, rotor_local + vec(0, 0.15, 0.03 * (-1 if index else 1)), vec(0, 0.33, 0.03 * (-1 if index else 1)))
    visual.SetRestLength(visual.GetLength())
    visual.SetSpringCoefficient(0.0)
    visual.SetDampingCoefficient(0.0)
    spring_shape = chrono.ChVisualShapeSpring(0.028, 90, 9)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    visual.AddVisualShape(spring_shape)
    system.AddLink(visual)
    return bushing, visual


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    anchors = [vec(-0.5 * LENGTH, 0, 0), vec(0.5 * LENGTH, 0, 0)]
    supports = [make_support(system, "left runup bearing support", anchors[0]), make_support(system, "right runup bearing support", anchors[1])]
    reference = chrono.ChBodyEasyBox(1.25, 0.018, 0.018, 1000.0, True, False)
    reference.SetName("runup bearing reference line")
    reference.SetFixed(True)
    reference.SetPos(vec(0, -0.22, 0))
    reference.GetVisualShape(0).SetColor(color(0.48, 0.48, 0.48))
    system.AddBody(reference)

    rotor = make_rotor()
    system.AddBody(rotor)
    rotor_locals = [vec(-L0, -EPS, 0), vec(L1, -EPS, 0)]
    stiffnesses = [vec(STIFFNESS, STIFFNESS, STIFFNESS), vec(0, STIFFNESS, STIFFNESS)]
    dampings = [vec(DAMPING, DAMPING, DAMPING), vec(0, DAMPING, DAMPING)]
    bushings = []
    visual_springs = []
    for i in range(2):
        bushing, visual = add_bearing(system, supports[i], rotor, anchors[i], rotor_locals[i], stiffnesses[i], dampings[i], i)
        bushings.append(bushing)
        visual_springs.append(visual)

    load_container = chrono.ChLoadContainer()
    system.Add(load_container)
    torque = chrono.ChLoadBodyTorque(rotor, vec(TORQUE_X, 0, 0), True)
    load_container.Add(torque)
    return system, rotor, bushings, visual_springs, torque


def shaft_point(rotor):
    return rotor.TransformPointLocalToParent(vec(0, -EPS, 0))


def simulate(duration, step):
    system, rotor, bushings, visual_springs, torque = build_system()
    max_shaft_radius = math.hypot(shaft_point(rotor).y, shaft_point(rotor).z)
    max_omega_x = 0.0
    max_spring_extension = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        shaft = shaft_point(rotor)
        max_shaft_radius = max(max_shaft_radius, math.hypot(shaft.y, shaft.z))
        max_omega_x = max(max_omega_x, abs(rotor.GetAngVelLocal().x))
        max_spring_extension = max(max_spring_extension, *(abs(s.GetLength() - s.GetRestLength()) for s in visual_springs))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, rotor, bushings, visual_springs, torque, max_shaft_radius, max_omega_x, max_spring_extension


def print_state(system, rotor, bushings, visual_springs, torque, max_shaft_radius, max_omega_x, max_spring_extension):
    shaft = shaft_point(rotor)
    omega = rotor.GetAngVelLocal()
    extensions = [spring.GetLength() - spring.GetRestLength() for spring in visual_springs]
    print(
        f"t={system.GetChTime():.4f} shaft=({shaft.x:+.8f},{shaft.y:+.8f},{shaft.z:+.8f}) "
        f"omega=({omega.x:+.8f},{omega.y:+.8f},{omega.z:+.8f}) omega_x_hz={omega.x / (2 * math.pi):+.8f} "
        f"max_omega_x={max_omega_x:+.8f} max_shaft_radius={max_shaft_radius:+.8f} "
        f"spring_extensions=({extensions[0]:+.8e},{extensions[1]:+.8e}) max_spring_extension={max_spring_extension:+.8e} "
        f"torque_x={TORQUE_X:.3f} eps={EPS:+.8f} omega0={OMEGA0:+.8f} k={STIFFNESS:.1f} c={DAMPING:.8f} "
        f"bushings={len(bushings)} visual_springs={len(visual_springs)} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, rotor, bushings, visual_springs, torque = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono torque-driven Laval rotor runup")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.34, 0.84, 1.55), vec(0.0, 0.02, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

