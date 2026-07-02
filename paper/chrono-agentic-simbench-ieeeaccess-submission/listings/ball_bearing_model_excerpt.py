import math

import pychrono.core as chrono


# Representative excerpt from the accepted EXUDYN-to-PyChrono bearing-shaft port.
# Nonessential setup and batch-run helpers are omitted from this listing.

OUTSIDE_DIAMETER = 0.080
BORE_DIAMETER = 0.050
WIDTH = 0.016
N_BALLS = 14
RADIUS_CAGE = 0.0325
RADIUS_BALL = 0.00873 / 2.0
SHAFT_RADIUS = 0.5 * BORE_DIAMETER
SHAFT_LENGTH = 0.120
OMEGA_SHAFT = 2.0 * math.pi * 2.0
CAGE_SPEED_RATIO = 0.42
STEP = 1e-3


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def add_ring_beads(body, ring_radius, bead_radius, z_offset, tint, count):
    for i in range(count):
        angle = 2.0 * math.pi * i / count
        point = chrono.ChVector3d(
            ring_radius * math.cos(angle),
            ring_radius * math.sin(angle),
            z_offset,
        )
        shape = chrono.ChVisualShapeSphere(bead_radius)
        shape.SetColor(tint)
        body.AddVisualShape(shape, chrono.ChFramed(point))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("bearing ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    shaft = chrono.ChBodyEasyCylinder(
        chrono.ChAxis_Z, SHAFT_RADIUS, SHAFT_LENGTH, 7800, True, False
    )
    shaft.SetName("rotating bearing shaft and inner rings")
    shaft.SetFixed(True)
    shaft.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    system.AddBody(shaft)

    cages = []
    balls = []
    bearing_offsets = [-0.3 * SHAFT_LENGTH, 0.3 * SHAFT_LENGTH]
    for bearing_index, z_offset in enumerate(bearing_offsets):
        outer = chrono.ChBody()
        outer.SetName(f"fixed outer bearing ring {bearing_index + 1}")
        outer.SetFixed(True)
        outer.SetPos(chrono.ChVector3d(0, 0, z_offset))
        add_ring_beads(outer, 0.5 * OUTSIDE_DIAMETER, 0.0018, 0, color(0.4, 0.4, 0.42), 56)
        system.AddBody(outer)

        cage = chrono.ChBody()
        cage.SetName(f"bearing cage {bearing_index + 1}")
        cage.SetFixed(True)
        cage.SetPos(chrono.ChVector3d(0, 0, z_offset))
        add_ring_beads(cage, RADIUS_CAGE, 0.0012, 0, color(0.95, 0.64, 0.16), N_BALLS)
        system.AddBody(cage)
        cages.append(cage)

        bearing_balls = []
        for i in range(N_BALLS):
            ball = chrono.ChBodyEasySphere(RADIUS_BALL, 7800, True, False)
            ball.SetName(f"bearing {bearing_index + 1} ball {i + 1:02d}")
            ball.SetFixed(True)
            ball.GetVisualShape(0).SetColor(color(0.88, 0.88, 0.86))
            system.AddBody(ball)
            bearing_balls.append(ball)
        balls.append(bearing_balls)

    system._bearing_items = {"shaft": shaft, "cages": cages, "balls": balls, "offsets": bearing_offsets}
    update_bearing_kinematics(system)
    return system


def update_bearing_kinematics(system):
    items = system._bearing_items
    time = system.GetChTime()
    shaft_angle = OMEGA_SHAFT * time
    cage_angle = CAGE_SPEED_RATIO * shaft_angle
    ball_spin = -OMEGA_SHAFT * SHAFT_RADIUS / RADIUS_BALL

    items["shaft"].SetRot(chrono.QuatFromAngleZ(shaft_angle))
    items["shaft"].SetAngVelParent(chrono.ChVector3d(0, 0, OMEGA_SHAFT))

    for bearing_index, z_offset in enumerate(items["offsets"]):
        items["cages"][bearing_index].SetRot(chrono.QuatFromAngleZ(cage_angle))
        for i, ball in enumerate(items["balls"][bearing_index]):
            angle = cage_angle + 2.0 * math.pi * i / N_BALLS
            position = chrono.ChVector3d(
                RADIUS_CAGE * math.cos(angle),
                RADIUS_CAGE * math.sin(angle),
                z_offset,
            )
            tangent = chrono.ChVector3d(-math.sin(angle), math.cos(angle), 0)
            ball.SetPos(position)
            ball.SetRot(chrono.QuatFromAngleAxis(ball_spin * time, tangent))


def simulate_no_vis(duration=2.0, step=STEP):
    system = build_system()
    while system.GetChTime() < duration:
        update_bearing_kinematics(system)
        system.DoStepDynamics(step)
    return system
