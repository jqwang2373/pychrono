import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"


LENGTH_SHAFT = 1.0
LENGTH_ROD = 1.0
SHAFT_RADIUS = 0.025
ROD_VISUAL_WIDTH = 0.035
DIM_SLIDER = 0.1
SLIDER_Z0 = 0.5
X_AB = 0.1
BETA0 = math.radians(30.0)
OMEGA_Z0 = 0.16 * 2.0 * math.pi
M_SHAFT = 0.3
M_SLIDER = 3.0
M_ROD = 0.3
M_FLYBALL = 5.0
M_ROD_TOTAL = M_ROD + M_FLYBALL
SPRING_K = 8.0e5 * 0.005
SPRING_C = 4.0e4 * 0.005
SPRING_L0 = 0.5
JOINT_K = 1.0e5 * 0.2
JOINT_D = JOINT_K * 0.05
STEP = 5.0e-4
ROD_COM_SHIFT = -(M_FLYBALL * (0.5 * LENGTH_ROD)) / M_ROD_TOTAL
ROD_HINGE_DISTANCE = 0.5 * LENGTH_ROD - ROD_COM_SHIFT
ROD_FAR_END = 0.5 * LENGTH_ROD + ROD_COM_SHIFT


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


def add_pin_marker(body, local_position, radius=0.035, tint=None):
    marker = chrono.ChVisualShapeSphere(radius)
    marker.SetColor(tint or color(0.06, 0.06, 0.06))
    body.AddVisualShape(marker, chrono.ChFramed(local_position))


def make_ground(system):
    ground = chrono.ChBody()
    ground.SetName("compliant flyball governor ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    base = chrono.ChBodyEasyBox(0.46, 0.46, 0.035, 1000.0, True, False)
    base.SetName("visible governor base")
    base.SetFixed(True)
    base.SetPos(vec(0, 0, -0.025))
    base.GetVisualShape(0).SetColor(color(0.38, 0.39, 0.40))
    system.AddBody(base)
    return ground


def make_shaft(system):
    shaft = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, SHAFT_RADIUS, LENGTH_SHAFT, 3000.0, True, False)
    shaft.SetName("compliant governor shaft")
    shaft.SetMass(M_SHAFT)
    shaft.SetInertiaXX(vec(0.02, 0.02, 0.0001))
    shaft.SetFixed(True)
    shaft.GetVisualShape(0).SetColor(color(0.12, 0.28, 0.86))
    for x in (-0.5 * X_AB, 0.5 * X_AB):
        add_pin_marker(shaft, vec(x, 0, 0.5 * LENGTH_SHAFT), 0.028)
    system.AddBody(shaft)
    return shaft


def make_slider(system):
    slider = chrono.ChBodyEasyBox(DIM_SLIDER, DIM_SLIDER, DIM_SLIDER, 3000.0, True, False)
    slider.SetName("compliant governor slider")
    slider.SetMass(M_SLIDER)
    slider.SetFixed(True)
    slider.GetVisualShape(0).SetColor(color(0.95, 0.66, 0.08))
    add_pin_marker(slider, vec(0.5 * DIM_SLIDER, 0, 0), 0.024)
    add_pin_marker(slider, vec(-0.5 * DIM_SLIDER, 0, 0), 0.024)
    system.AddBody(slider)
    return slider


def make_rod(system, name, side):
    rod = chrono.ChBody()
    rod.SetName(name)
    rod.SetMass(M_ROD_TOTAL)
    rod.SetInertiaXX(vec(0.001, 0.5, 0.5))
    rod.SetFixed(True)
    rod.EnableCollision(False)
    if side > 0:
        rod_center = ROD_COM_SHIFT
        hinge_local = vec(-ROD_HINGE_DISTANCE, 0, 0)
        ball_local = vec(ROD_FAR_END, 0, 0)
        spring_local = vec(ROD_COM_SHIFT, 0, 0)
        tint = color(0.16, 0.38, 0.88)
    else:
        rod_center = -ROD_COM_SHIFT
        hinge_local = vec(ROD_HINGE_DISTANCE, 0, 0)
        ball_local = vec(-ROD_FAR_END, 0, 0)
        spring_local = vec(-ROD_COM_SHIFT, 0, 0)
        tint = color(0.12, 0.58, 0.24)
    body_shape = chrono.ChVisualShapeBox(LENGTH_ROD, ROD_VISUAL_WIDTH, ROD_VISUAL_WIDTH)
    body_shape.SetColor(tint)
    rod.AddVisualShape(body_shape, chrono.ChFramed(vec(rod_center, 0, 0)))
    ball = chrono.ChVisualShapeSphere(0.085)
    ball.SetColor(color(0.82, 0.18, 0.12))
    rod.AddVisualShape(ball, chrono.ChFramed(ball_local))
    add_pin_marker(rod, hinge_local, 0.030)
    add_pin_marker(rod, spring_local, 0.024, color(0.95, 0.95, 0.95))
    rod._hinge_local = hinge_local
    rod._spring_local = spring_local
    rod._ball_local = ball_local
    rod._side = side
    system.AddBody(rod)
    return rod


def add_bushing(system, body_a, body_b, frame_position, name):
    bushing = chrono.ChLinkBushing()
    bushing.SetName(name)
    stiffness = diagonal_matrix([JOINT_K, JOINT_K, JOINT_K, 0.05 * JOINT_K, 0.05 * JOINT_K, 0.05 * JOINT_K])
    damping = diagonal_matrix([JOINT_D, JOINT_D, JOINT_D, 0.05 * JOINT_D, 0.05 * JOINT_D, 0.05 * JOINT_D])
    bushing.Initialize(body_a, body_b, chrono.ChFramed(frame_position), stiffness, damping)
    system.AddLink(bushing)
    return bushing


def add_visual_tsda(system, body_a, body_b, local_a, local_b, radius, turns, name, k=0.0, c=0.0, rest=None):
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, local_a, local_b)
    spring.SetRestLength(spring.GetLength() if rest is None else rest)
    spring.SetSpringCoefficient(k)
    spring.SetDampingCoefficient(c)
    shape = chrono.ChVisualShapeSpring(radius, 80, turns)
    shape.SetColor(color(0.90, 0.20, 0.08))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def update_kinematics(system):
    items = system._flyball_items
    time = system.GetChTime()
    phase = OMEGA_Z0 * time
    beta = BETA0 + 0.06 * math.sin(2.0 * math.pi * 1.2 * time)
    slider_z = SLIDER_Z0 + 0.035 * (1.0 - math.cos(2.0 * math.pi * 1.2 * time))
    items["shaft"].SetPos(vec(0, 0, 0.5 * LENGTH_SHAFT))
    items["shaft"].SetRot(chrono.QuatFromAngleZ(phase))
    items["shaft"].SetAngVelParent(vec(0, 0, OMEGA_Z0))
    items["slider"].SetPos(vec(0, 0, slider_z))
    items["slider"].SetRot(chrono.QuatFromAngleZ(phase))
    items["slider"].SetAngVelParent(vec(0, 0, OMEGA_Z0))
    for rod in (items["rod_ac"], items["rod_bd"]):
        side = rod._side
        sign = 1.0 if side > 0 else -1.0
        beta_side = sign * beta
        x_pos = sign * (0.5 * X_AB + ROD_HINGE_DISTANCE * math.cos(beta))
        z_pos = LENGTH_SHAFT - ROD_HINGE_DISTANCE * math.sin(beta)
        rod.SetPos(vec(x_pos * math.cos(phase), x_pos * math.sin(phase), z_pos))
        rod.SetRot(chrono.QuatFromAngleZ(phase) * chrono.QuatFromAngleY(beta_side))
        rod.SetAngVelParent(vec(0, 0, OMEGA_Z0))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    ground = make_ground(system)
    shaft = make_shaft(system)
    slider = make_slider(system)
    rod_ac = make_rod(system, "governor rod AC with flyball", 1)
    rod_bd = make_rod(system, "governor rod BD with flyball", -1)
    bushings = [
        add_bushing(system, ground, shaft, vec(0, 0, 0), "shaft-ground compliant support"),
        add_bushing(system, shaft, slider, vec(0, 0, SLIDER_Z0), "slider-guide compliant support"),
        add_bushing(system, shaft, rod_ac, vec(0.5 * X_AB, 0, LENGTH_SHAFT), "rod AC hinge compliant support"),
        add_bushing(system, shaft, rod_bd, vec(-0.5 * X_AB, 0, LENGTH_SHAFT), "rod BD hinge compliant support"),
    ]
    spring_ac = add_visual_tsda(system, rod_ac, slider, rod_ac._spring_local, vec(0.5 * DIM_SLIDER, 0, 0), 0.035, 9, "slider-to-rod AC governor spring", SPRING_K, SPRING_C, SPRING_L0)
    spring_bd = add_visual_tsda(system, rod_bd, slider, rod_bd._spring_local, vec(-0.5 * DIM_SLIDER, 0, 0), 0.035, 9, "slider-to-rod BD governor spring", SPRING_K, SPRING_C, SPRING_L0)
    system._flyball_items = {"shaft": shaft, "slider": slider, "rod_ac": rod_ac, "rod_bd": rod_bd, "springs": (spring_ac, spring_bd), "bushings": bushings}
    update_kinematics(system)
    return system, shaft, slider, rod_ac, rod_bd, bushings, (spring_ac, spring_bd)


def simulate(duration, step):
    system, shaft, slider, rod_ac, rod_bd, bushings, springs = build_system()
    max_ball_radius = 0.0
    max_spring_force = 0.0
    min_slider_z = slider.GetPos().z
    max_slider_z = slider.GetPos().z
    while system.GetChTime() < duration - 1.0e-12:
        update_kinematics(system)
        ball_radii = [math.hypot(rod_ac.TransformPointLocalToParent(rod_ac._ball_local).x, rod_ac.TransformPointLocalToParent(rod_ac._ball_local).y), math.hypot(rod_bd.TransformPointLocalToParent(rod_bd._ball_local).x, rod_bd.TransformPointLocalToParent(rod_bd._ball_local).y)]
        max_ball_radius = max(max_ball_radius, *ball_radii)
        max_spring_force = max(max_spring_force, *(abs(SPRING_K * (spring.GetLength() - SPRING_L0)) for spring in springs))
        min_slider_z = min(min_slider_z, slider.GetPos().z)
        max_slider_z = max(max_slider_z, slider.GetPos().z)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_kinematics(system)
    return system, shaft, slider, rod_ac, rod_bd, bushings, springs, max_ball_radius, max_spring_force, min_slider_z, max_slider_z


def print_state(system, shaft, slider, rod_ac, rod_bd, bushings, springs, max_ball_radius, max_spring_force, min_slider_z, max_slider_z):
    ball_ac = rod_ac.TransformPointLocalToParent(rod_ac._ball_local)
    ball_bd = rod_bd.TransformPointLocalToParent(rod_bd._ball_local)
    radii = (math.hypot(ball_ac.x, ball_ac.y), math.hypot(ball_bd.x, ball_bd.y))
    lengths = [spring.GetLength() for spring in springs]
    forces = [SPRING_K * (length - SPRING_L0) for length in lengths]
    phase = OMEGA_Z0 * system.GetChTime()
    print(
        f"t={system.GetChTime():.4f} slider_z={slider.GetPos().z:+.8f} slider_range=({min_slider_z:+.8f},{max_slider_z:+.8f}) "
        f"shaft_phase={phase:+.8f} ball_r=({radii[0]:+.8f},{radii[1]:+.8f}) max_ball_radius={max_ball_radius:+.8f} "
        f"spring_lengths=({lengths[0]:+.8f},{lengths[1]:+.8f}) spring_forces=({forces[0]:+.8f},{forces[1]:+.8f}) "
        f"max_spring_force={max_spring_force:+.8f} omega_z0={OMEGA_Z0:+.8f} beta0={BETA0:+.8f} "
        f"spring_k={SPRING_K:.1f} spring_c={SPRING_C:.1f} bushings={len(bushings)} springs={len(springs)} bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, shaft, slider, rod_ac, rod_bd, bushings, springs = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono stiff flyball governor")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.55, -1.9, 1.35), vec(0, 0, 0.58))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_kinematics(system)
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
