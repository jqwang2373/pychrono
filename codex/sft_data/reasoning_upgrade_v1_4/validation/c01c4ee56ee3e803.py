import argparse
import random

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

PARTICLES = 128
ROW = 8
LENGTH = 1.0
PARTICLE_MASS = 0.05
CONTACT_STIFFNESS = 4.0e4
CONTACT_DAMPING = 0.001 * CONTACT_STIFFNESS * 4.0 * 0.5 * 0.2 * 0.25
INITIAL_VELOCITY = -20.0
STEP = 2.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material(friction=0.0):
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(friction)
    material.SetKn(CONTACT_STIFFNESS)
    material.SetGn(CONTACT_DAMPING)
    material.SetKt(CONTACT_STIFFNESS)
    material.SetGt(CONTACT_DAMPING)
    return material


def add_boundary(system, material, pos, radius):
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, True, material)
    body.SetName("large spherical boundary")
    body.SetFixed(True)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(color(0.55, 0.55, 0.58))
    body.GetVisualShape(0).SetOpacity(0.08)
    system.AddBody(body)
    return body


def add_particle(system, material, pos, radius, tint):
    density = PARTICLE_MASS / ((4.0 / 3.0) * chrono.CH_PI * radius**3)
    body = chrono.ChBodyEasySphere(radius, density, True, True, material)
    body.SetName("SMC falling sphere")
    body.SetPos(pos)
    body.SetPosDt(vec(0.0, INITIAL_VELOCITY, 0.0))
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system(count=PARTICLES):
    random.seed(1)
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))
    material = make_material(0.0)
    radius = 0.5 * LENGTH
    rb = 30.0 * LENGTH
    height = 8.0 * LENGTH
    hy = 3.0 * LENGTH
    boundary_positions = [
        vec(0.0, -rb - 0.5 * height, 0.0),
        vec(-rb - height, -hy, 0.0),
        vec(rb + height, -hy, 0.0),
        vec(0.0, -hy, rb + height),
        vec(0.0, -hy, -rb - height),
    ]
    for pos in boundary_positions:
        add_boundary(system, material, pos, rb)

    palette = [color(0.12, 0.42, 0.85), color(0.10, 0.65, 0.25), color(0.92, 0.48, 0.06), color(0.75, 0.18, 0.72), color(0.95, 0.75, 0.10)]
    particles = []
    for i in range(count):
        layer = int(i / (ROW * ROW))
        ix = i % ROW
        iz = int(i / ROW) % ROW
        if layer % 2 == 1:
            ix += 0.5
            iz += 0.5
        off_y = -0.25 * height - 1.5 * LENGTH + layer * LENGTH * 0.74
        off_x = -0.6 * LENGTH - 0.5 * height + (ix + 1) * LENGTH
        off_z = -0.6 * LENGTH - 0.5 * height + (iz + 1) * LENGTH
        particle_radius = radius * (0.8 + 0.2 * random.random())
        particles.append(add_particle(system, material, vec(off_x, off_y, off_z), particle_radius, palette[layer % len(palette)]))
    track_index = min(ROW * int(ROW / 4) - int(ROW / 2), len(particles) - 1)
    return system, {"particles": particles, "track_index": track_index, "boundary_count": len(boundary_positions), "boundary_radius": rb}


def run_no_vis(duration, step, count):
    system, items = build_system(count)
    particles = items["particles"]
    max_contacts = 0
    min_y = min(p.GetPos().y for p in particles)
    max_track_speed = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        min_y = min(min_y, min(p.GetPos().y for p in particles))
        max_track_speed = max(max_track_speed, particles[items["track_index"]].GetPosDt().Length())
    track = particles[items["track_index"]]
    pos = track.GetPos()
    avg_y = sum(p.GetPos().y for p in particles) / len(particles)
    print(
        f"t={system.GetChTime():.4f} particles={len(particles)} tracked=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"tracked_sum={pos.x + pos.y + pos.z:+.8f} tracked_speed={track.GetPosDt().Length():+.8f} max_track_speed={max_track_speed:+.8f} "
        f"avg_y={avg_y:+.8f} min_y={min_y:+.8f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"kn={CONTACT_STIFFNESS:+.6f} gn={CONTACT_DAMPING:+.6f} boundary_count={items['boundary_count']} boundary_radius={items['boundary_radius']:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step, count):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system(count)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SMC sphere-boundary contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(8.0, 2.0, 11.0), vec(0.0, -2.5, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.1)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--count", type=int, default=PARTICLES)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.count)
    else:
        run_visual(args.duration, args.step, args.count)


if __name__ == "__main__":
    main()

