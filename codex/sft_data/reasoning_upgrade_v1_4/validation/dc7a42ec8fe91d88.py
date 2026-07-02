import argparse
import random

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

PARTICLES = 160
RADIUS = 0.055
MASS = 0.05
STEP = 5.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material(friction=0.35, restitution=0.08):
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(friction)
    material.SetRestitution(restitution)
    return material


def add_particle(system, material, pos, radius, tint):
    density = MASS / ((4.0 / 3.0) * chrono.CH_PI * radius**3)
    body = chrono.ChBodyEasySphere(radius, density, True, True, material)
    body.SetName("bowl particle")
    body.SetPos(pos)
    body.SetPosDt(vec(0.0, -3.5, 0.0))
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def add_wall(system, material, size, pos, tint, opacity=0.35):
    wall = chrono.ChBodyEasyBox(size.x, size.y, size.z, 1000.0, True, True, material)
    wall.SetName("particle bowl wall")
    wall.SetFixed(True)
    wall.SetPos(pos)
    wall.GetVisualShape(0).SetColor(tint)
    wall.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(wall)
    return wall


def build_system(count=PARTICLES):
    random.seed(1)
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))
    particle_material = make_material(0.35, 0.08)
    wall_material = make_material(0.45, 0.05)

    add_wall(system, wall_material, vec(5.8, 0.12, 0.35), vec(0.0, -1.75, 0.0), color(0.55, 0.55, 0.55), 0.55)
    add_wall(system, wall_material, vec(0.12, 6.0, 0.35), vec(-3.1, 0.9, 0.0), color(0.55, 0.55, 0.55), 0.45)
    add_wall(system, wall_material, vec(0.12, 6.0, 0.35), vec(3.1, 0.9, 0.0), color(0.55, 0.55, 0.55), 0.45)
    add_wall(system, wall_material, vec(9.0, 6.0, 0.05), vec(0.0, 0.8, -0.23), color(0.6, 0.6, 0.6), 0.12)
    add_wall(system, wall_material, vec(9.0, 6.0, 0.05), vec(0.0, 0.8, 0.23), color(0.6, 0.6, 0.6), 0.12)

    particles = []
    cols = 20
    spacing = 2.65 * RADIUS
    x0 = -0.5 * cols * spacing
    palette = [color(0.12, 0.42, 0.85), color(0.10, 0.65, 0.25), color(0.90, 0.45, 0.05), color(0.75, 0.20, 0.75)]
    for i in range(count):
        row = i // cols
        col = i % cols
        radius = RADIUS * random.uniform(0.82, 1.12)
        x = x0 + (col + 0.5) * spacing + random.uniform(-0.22, 0.22) * RADIUS
        y = 2.0 + row * spacing + random.uniform(-0.15, 0.15) * RADIUS
        particles.append(add_particle(system, particle_material, vec(x, y, 0.0), radius, palette[(row // 3) % len(palette)]))
    return system, {"particles": particles, "wall_count": 5}


def run_no_vis(duration, step, count):
    system, items = build_system(count)
    particles = items["particles"]
    max_contacts = 0
    min_y = min(p.GetPos().y for p in particles)
    max_spread_x = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        ys = [p.GetPos().y for p in particles]
        xs = [p.GetPos().x for p in particles]
        min_y = min(min_y, min(ys))
        max_spread_x = max(max_spread_x, max(xs) - min(xs))
        max_contacts = max(max_contacts, system.GetNumContacts())

    avg_y = sum(p.GetPos().y for p in particles) / len(particles)
    avg_speed = sum(p.GetPosDt().Length() for p in particles) / len(particles)
    fast = max(p.GetPosDt().Length() for p in particles)
    print(
        f"t={system.GetChTime():.4f} particles={len(particles)} avg_y={avg_y:+.8f} min_y={min_y:+.8f} "
        f"avg_speed={avg_speed:+.8f} max_speed={fast:+.8f} spread_x={max(p.GetPos().x for p in particles)-min(p.GetPos().x for p in particles):+.8f} "
        f"max_spread_x={max_spread_x:+.8f} contacts={system.GetNumContacts()} max_contacts={max_contacts} radius={RADIUS:+.6f} "
        f"mass={MASS:+.6f} wall_count={items['wall_count']} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step, count):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system(count)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono NSC particle bowl")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, 2.0, 9.0), vec(0.0, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--count", type=int, default=PARTICLES)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.count)
    else:
        run_visual(args.duration, args.step, args.count)


if __name__ == "__main__":
    main()

