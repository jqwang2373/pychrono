import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

WIDTH = 0.12
ROLLER_RADIUS = 0.10
OUTER_RADIUS = 0.60
INNER_RADIUS = 0.40
N_ROLLERS = 8
OMEGA_INNER = 2.0 * math.pi * 2.0
CAGE_RADIUS = OUTER_RADIUS - ROLLER_RADIUS
CAGE_SPEED_RATIO = INNER_RADIUS / (INNER_RADIUS + OUTER_RADIUS)
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def marker_sphere(radius, tint):
    shape = chrono.ChVisualShapeSphere(radius)
    shape.SetColor(tint)
    return shape


def add_ring_beads(body, ring_radius, bead_radius, z_offset, tint, count=96):
    for i in range(count):
        angle = 2.0 * math.pi * i / count
        body.AddVisualShape(marker_sphere(bead_radius, tint), chrono.ChFramed(vec(ring_radius * math.cos(angle), ring_radius * math.sin(angle), z_offset)))


def add_spoke(body, length, tint):
    spoke = chrono.ChVisualShapeBox(length, 0.018, 0.018)
    spoke.SetColor(tint)
    body.AddVisualShape(spoke)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -10.0, 0))

    background = chrono.ChBodyEasyBox(1.55, 1.55, 0.016, 1000.0, True, False)
    background.SetName("roller bearing background")
    background.SetFixed(True)
    background.SetPos(vec(0, 0, -0.18))
    background.GetVisualShape(0).SetColor(color(0.82, 0.82, 0.78))
    background.GetVisualShape(0).SetOpacity(0.30)
    system.AddBody(background)

    outer_ring = chrono.ChBody()
    outer_ring.SetName("fixed roller bearing outer race")
    outer_ring.SetFixed(True)
    outer_ring.EnableCollision(False)
    add_ring_beads(outer_ring, OUTER_RADIUS + ROLLER_RADIUS, 0.014, -0.5 * WIDTH, color(0.55, 0.55, 0.55), 120)
    add_ring_beads(outer_ring, OUTER_RADIUS + ROLLER_RADIUS, 0.014, 0.5 * WIDTH, color(0.55, 0.55, 0.55), 120)
    add_ring_beads(outer_ring, OUTER_RADIUS, 0.010, 0, color(0.38, 0.38, 0.40), 120)
    system.AddBody(outer_ring)

    inner = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, INNER_RADIUS, 2.0 * WIDTH, 7800.0, True, False)
    inner.SetName("rotating roller bearing inner race")
    inner.SetFixed(True)
    inner.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.90))
    add_spoke(inner, 1.7 * INNER_RADIUS, color(0.95, 0.55, 0.10))
    system.AddBody(inner)

    cage = chrono.ChBody()
    cage.SetName("roller bearing cage")
    cage.SetFixed(True)
    cage.EnableCollision(False)
    add_ring_beads(cage, CAGE_RADIUS, 0.010, 0, color(0.95, 0.64, 0.16), N_ROLLERS)
    system.AddBody(cage)

    rollers = []
    for i in range(N_ROLLERS):
        roller = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, ROLLER_RADIUS, WIDTH, 7800.0, True, False)
        roller.SetName(f"roller bearing element {i + 1:02d}")
        roller.SetFixed(True)
        roller.GetVisualShape(0).SetColor(color(0.92, 0.45, 0.12))
        add_spoke(roller, 1.8 * ROLLER_RADIUS, color(0.08, 0.08, 0.08))
        system.AddBody(roller)
        rollers.append(roller)

    system._roller_bearing_items = {"inner": inner, "cage": cage, "rollers": rollers}
    update_bearing_kinematics(system)
    return system, inner, outer_ring, cage, rollers


def update_bearing_kinematics(system):
    items = system._roller_bearing_items
    time = system.GetChTime()
    inner_angle = OMEGA_INNER * time
    cage_angle = CAGE_SPEED_RATIO * inner_angle
    roller_spin = -OMEGA_INNER * INNER_RADIUS / ROLLER_RADIUS
    items["inner"].SetRot(chrono.QuatFromAngleZ(inner_angle))
    items["inner"].SetAngVelParent(vec(0, 0, OMEGA_INNER))
    items["cage"].SetRot(chrono.QuatFromAngleZ(cage_angle))
    items["cage"].SetAngVelParent(vec(0, 0, CAGE_SPEED_RATIO * OMEGA_INNER))
    for i, roller in enumerate(items["rollers"]):
        angle = cage_angle + 2.0 * math.pi * i / N_ROLLERS
        roller.SetPos(vec(CAGE_RADIUS * math.cos(angle), CAGE_RADIUS * math.sin(angle), 0))
        roller.SetRot(chrono.QuatFromAngleZ(angle + roller_spin * time))
        roller.SetPosDt(vec(-CAGE_SPEED_RATIO * OMEGA_INNER * CAGE_RADIUS * math.sin(angle), CAGE_SPEED_RATIO * OMEGA_INNER * CAGE_RADIUS * math.cos(angle), 0))
        roller.SetAngVelParent(vec(0, 0, roller_spin))


def simulate(duration, step):
    system, inner, outer_ring, cage, rollers = build_system()
    max_sample_speed = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        update_bearing_kinematics(system)
        max_sample_speed = max(max_sample_speed, rollers[0].GetPosDt().Length())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_bearing_kinematics(system)
    max_sample_speed = max(max_sample_speed, rollers[0].GetPosDt().Length())
    return system, inner, outer_ring, cage, rollers, max_sample_speed


def print_state(system, inner, outer_ring, cage, rollers, max_sample_speed):
    sample = rollers[0]
    pos = sample.GetPos()
    vel = sample.GetPosDt()
    time = system.GetChTime()
    inner_angle = OMEGA_INNER * time
    cage_angle = CAGE_SPEED_RATIO * inner_angle
    roller_spin = -OMEGA_INNER * INNER_RADIUS / ROLLER_RADIUS
    radial_error = math.sqrt(pos.x * pos.x + pos.y * pos.y) - CAGE_RADIUS
    print(
        f"t={time:.4f} inner_angle={inner_angle:+.8f} cage_angle={cage_angle:+.8f} inner_wz={OMEGA_INNER:+.8f} "
        f"roller_spin={roller_spin:+.8f} sample_roller=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"sample_speed={vel.Length():+.8f} max_sample_speed={max_sample_speed:+.8f} radial_error={radial_error:+.3e} "
        f"rollers={len(rollers)} outer_radius={OUTER_RADIUS:.6f} inner_radius={INNER_RADIUS:.6f} cage_radius={CAGE_RADIUS:.6f} "
        f"roller_radius={ROLLER_RADIUS:.6f} cage_speed_ratio={CAGE_SPEED_RATIO:.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, inner, outer_ring, cage, rollers = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono visual roller bearing")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, -2.1, 1.45), vec(0, 0, 0))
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

