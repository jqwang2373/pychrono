import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

OUTSIDE_DIAMETER = 0.080
BORE_DIAMETER = 0.050
WIDTH = 0.016
N_BALLS = 14
RADIUS_CAGE = 0.0325
RADIUS_BALL = 0.00873 / 2.0
OUTER_RING_RADIUS = 0.5 * OUTSIDE_DIAMETER
INNER_RING_RADIUS = 0.5 * BORE_DIAMETER
SHAFT_RADIUS = 0.5 * BORE_DIAMETER
SHAFT_LENGTH = 0.120
OMEGA_SHAFT = 2.0 * math.pi * 2.0
CAGE_SPEED_RATIO = 0.42
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def force_z(time):
    ramp_time = 2.0
    max_force = 200.0
    if time < ramp_time:
        return 0.0
    if time < 2.0 * ramp_time:
        return min(max_force * (time - ramp_time), max_force)
    if time < 3.0 * ramp_time:
        return max(-max_force, max_force - 2.0 * max_force * (time - 2.0 * ramp_time))
    return min(0.0, -max_force + max_force * (time - 3.0 * ramp_time))


def torque_x(time):
    ramp_time = 7.0
    max_torque = 8.0
    if time < ramp_time or time > ramp_time + 2.0:
        return 0.0
    if time < ramp_time + 1.0:
        return min(max_torque * (time - ramp_time), max_torque)
    return max(max_torque * (ramp_time + 2.0 - time), 0.0)


def make_marker_sphere(radius, tint):
    shape = chrono.ChVisualShapeSphere(radius)
    shape.SetColor(tint)
    return shape


def add_ring_beads(body, ring_radius, bead_radius, z_offset, tint, count=64):
    for i in range(count):
        angle = 2.0 * math.pi * i / count
        body.AddVisualShape(make_marker_sphere(bead_radius, tint), chrono.ChFramed(vec(ring_radius * math.cos(angle), ring_radius * math.sin(angle), z_offset)))


def add_bearing_ring_visuals(body, z_offset, inner=False):
    if inner:
        tint = color(0.12, 0.42, 0.85)
        add_ring_beads(body, INNER_RING_RADIUS, 0.0015, z_offset - 0.5 * WIDTH, tint, 40)
        add_ring_beads(body, INNER_RING_RADIUS, 0.0015, z_offset + 0.5 * WIDTH, tint, 40)
        add_ring_beads(body, INNER_RING_RADIUS + 0.004, 0.0012, z_offset, tint, 40)
    else:
        tint = color(0.40, 0.40, 0.42)
        add_ring_beads(body, OUTER_RING_RADIUS, 0.0018, -0.5 * WIDTH, tint, 56)
        add_ring_beads(body, OUTER_RING_RADIUS, 0.0018, 0.5 * WIDTH, tint, 56)
        add_ring_beads(body, OUTER_RING_RADIUS - 0.004, 0.0014, 0, tint, 56)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("two-ball-bearing ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    plate = chrono.ChBodyEasyBox(0.15, 0.006, 0.18, 1000.0, True, False)
    plate.SetName("bearing background plate")
    plate.SetFixed(True)
    plate.SetPos(vec(0, -0.055, 0))
    plate.GetVisualShape(0).SetColor(color(0.82, 0.82, 0.78))
    plate.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(plate)

    shaft = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, SHAFT_RADIUS, SHAFT_LENGTH, 7800.0, True, False)
    shaft.SetName("rotating shaft and inner rings")
    shaft.SetFixed(True)
    shaft.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    system.AddBody(shaft)

    bearing_offsets = [-0.3 * SHAFT_LENGTH, 0.3 * SHAFT_LENGTH]
    outer_rings = []
    cages = []
    balls = []
    for bearing_index, z_offset in enumerate(bearing_offsets):
        add_bearing_ring_visuals(shaft, z_offset, inner=True)
        outer = chrono.ChBody()
        outer.SetName(f"fixed outer bearing ring {bearing_index + 1}")
        outer.SetFixed(True)
        outer.EnableCollision(False)
        outer.SetPos(vec(0, 0, z_offset))
        add_bearing_ring_visuals(outer, 0, inner=False)
        system.AddBody(outer)
        outer_rings.append(outer)

        cage = chrono.ChBody()
        cage.SetName(f"ball bearing cage {bearing_index + 1}")
        cage.SetFixed(True)
        cage.EnableCollision(False)
        cage.SetPos(vec(0, 0, z_offset))
        add_ring_beads(cage, RADIUS_CAGE, 0.0012, 0, color(0.95, 0.64, 0.16), N_BALLS)
        system.AddBody(cage)
        cages.append(cage)

        bearing_balls = []
        for i in range(N_BALLS):
            ball = chrono.ChBodyEasySphere(RADIUS_BALL, 7800.0, True, False)
            ball.SetName(f"bearing {bearing_index + 1} ball {i + 1:02d}")
            ball.SetFixed(True)
            ball.GetVisualShape(0).SetColor(color(0.88, 0.88, 0.86))
            patch = chrono.ChVisualShapeSphere(0.0013)
            patch.SetColor(color(0.12, 0.12, 0.12))
            ball.AddVisualShape(patch, chrono.ChFramed(vec(RADIUS_BALL, 0, 0)))
            system.AddBody(ball)
            bearing_balls.append(ball)
        balls.append(bearing_balls)

    system._ball_bearing_items = {"shaft": shaft, "cages": cages, "balls": balls, "offsets": bearing_offsets}
    update_bearing_kinematics(system)
    return system, shaft, outer_rings, cages, balls


def update_bearing_kinematics(system):
    items = system._ball_bearing_items
    time = system.GetChTime()
    shaft_angle = OMEGA_SHAFT * time
    cage_angle = CAGE_SPEED_RATIO * shaft_angle
    ball_spin = -OMEGA_SHAFT * SHAFT_RADIUS / RADIUS_BALL
    items["shaft"].SetRot(chrono.QuatFromAngleZ(shaft_angle))
    items["shaft"].SetAngVelParent(vec(0, 0, OMEGA_SHAFT))
    for bearing_index, z_offset in enumerate(items["offsets"]):
        items["cages"][bearing_index].SetRot(chrono.QuatFromAngleZ(cage_angle))
        items["cages"][bearing_index].SetAngVelParent(vec(0, 0, CAGE_SPEED_RATIO * OMEGA_SHAFT))
        for i, ball in enumerate(items["balls"][bearing_index]):
            angle = cage_angle + 2.0 * math.pi * i / N_BALLS
            position = vec(RADIUS_CAGE * math.cos(angle), RADIUS_CAGE * math.sin(angle), z_offset)
            tangent = vec(-math.sin(angle), math.cos(angle), 0)
            ball.SetPos(position)
            ball.SetRot(chrono.QuatFromAngleAxis(ball_spin * time, tangent) * chrono.QuatFromAngleZ(angle))
            ball.SetPosDt(vec(-CAGE_SPEED_RATIO * OMEGA_SHAFT * RADIUS_CAGE * math.sin(angle), CAGE_SPEED_RATIO * OMEGA_SHAFT * RADIUS_CAGE * math.cos(angle), 0))
            ball.SetAngVelParent(vec(tangent.x * ball_spin, tangent.y * ball_spin, 0))


def simulate(duration, step):
    system, shaft, outer_rings, cages, balls = build_system()
    max_sample_speed = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        update_bearing_kinematics(system)
        max_sample_speed = max(max_sample_speed, balls[0][0].GetPosDt().Length())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_bearing_kinematics(system)
    max_sample_speed = max(max_sample_speed, balls[0][0].GetPosDt().Length())
    return system, shaft, outer_rings, cages, balls, max_sample_speed


def print_state(system, shaft, outer_rings, cages, balls, max_sample_speed):
    sample = balls[0][0]
    pos = sample.GetPos()
    vel = sample.GetPosDt()
    time = system.GetChTime()
    shaft_angle = OMEGA_SHAFT * time
    cage_angle = CAGE_SPEED_RATIO * shaft_angle
    ball_spin = -OMEGA_SHAFT * SHAFT_RADIUS / RADIUS_BALL
    print(
        f"t={time:.4f} shaft_angle={shaft_angle:+.8f} cage_angle={cage_angle:+.8f} shaft_wz={OMEGA_SHAFT:+.8f} "
        f"ball_spin={ball_spin:+.8f} sample_ball=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"sample_speed={vel.Length():+.8f} max_sample_speed={max_sample_speed:+.8f} load_z={force_z(time):+.8f} torque_x={torque_x(time):+.8f} "
        f"bearings={len(balls)} balls_per_bearing={N_BALLS} total_balls={sum(len(group) for group in balls)} "
        f"outer_radius={OUTER_RING_RADIUS:.6f} inner_radius={INNER_RING_RADIUS:.6f} cage_radius={RADIUS_CAGE:.6f} ball_radius={RADIUS_BALL:.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies() - 1} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, shaft, outer_rings, cages, balls = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono visual two-ball-bearing shaft")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.13, -0.18, 0.13), vec(0, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_bearing_kinematics(system)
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

