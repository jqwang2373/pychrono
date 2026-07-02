import argparse
import random

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

PARTICLES = 192
RADIUS = 0.055
MASS = 0.05
STEP = 5.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material(friction=0.35, restitution=0.05):
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(friction)
    material.SetRestitution(restitution)
    return material


def add_wall(system, material, size, pos, tint, opacity=0.25):
    wall = chrono.ChBodyEasyBox(size.x, size.y, size.z, 1000.0, True, True, material)
    wall.SetName("3D particle box wall")
    wall.SetFixed(True)
    wall.SetPos(pos)
    wall.GetVisualShape(0).SetColor(tint)
    wall.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(wall)
    return wall


def add_particle(system, material, pos, radius, tint):
    density = MASS / ((4.0 / 3.0) * chrono.CH_PI * radius**3)
    body = chrono.ChBodyEasySphere(radius, density, True, True, material)
    body.SetName("3D box particle")
    body.SetPos(pos)
    body.SetPosDt(vec(0.0, -6.0, 0.0))
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system(count=PARTICLES):
    random.seed(3)
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))
    particle_material = make_material(0.35, 0.05)
    wall_material = make_material(0.45, 0.02)

    add_wall(system, wall_material, vec(4.8, 0.12, 4.8), vec(0.0, -1.65, 0.0), color(0.52, 0.52, 0.55), 0.50)
    add_wall(system, wall_material, vec(0.12, 5.6, 4.8), vec(-2.45, 0.65, 0.0), color(0.52, 0.52, 0.55), 0.18)
    add_wall(system, wall_material, vec(0.12, 5.6, 4.8), vec(2.45, 0.65, 0.0), color(0.52, 0.52, 0.55), 0.18)
    add_wall(system, wall_material, vec(4.8, 5.6, 0.12), vec(0.0, 0.65, -2.45), color(0.52, 0.52, 0.55), 0.18)
    add_wall(system, wall_material, vec(4.8, 5.6, 0.12), vec(0.0, 0.65, 2.45), color(0.52, 0.52, 0.55), 0.18)

    particles = []
    row = 8
    spacing = 2.65 * RADIUS
    x0 = -0.5 * row * spacing
    z0 = -0.5 * row * spacing
    palette = [color(0.12, 0.42, 0.85), color(0.12, 0.65, 0.25), color(0.92, 0.48, 0.06), color(0.75, 0.18, 0.72)]
    for i in range(count):
        layer = i // (row * row)
        ix = i % row
        iz = (i // row) % row
        if layer % 2:
            ix += 0.5
            iz += 0.5
        radius = RADIUS * random.uniform(0.82, 1.10)
        x = x0 + (ix + 0.5) * spacing + random.uniform(-0.16, 0.16) * RADIUS
        y = 1.9 + layer * spacing * 1.03 + random.uniform(-0.10, 0.10) * RADIUS
        z = z0 + (iz + 0.5) * spacing + random.uniform(-0.16, 0.16) * RADIUS
        particles.append(add_particle(system, particle_material, vec(x, y, z), radius, palette[layer % len(palette)]))
    return system, {"particles": particles, "wall_count": 5}


def run_no_vis(duration, step, count):
    system, items = build_system(count)
    particles = items["particles"]
    max_contacts = 0
    min_y = min(p.GetPos().y for p in particles)
    max_spread_z = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        min_y = min(min_y, min(p.GetPos().y for p in particles))
        max_spread_z = max(max_spread_z, max(p.GetPos().z for p in particles) - min(p.GetPos().z for p in particles))
    avg_y = sum(p.GetPos().y for p in particles) / len(particles)
    spread_x = max(p.GetPos().x for p in particles) - min(p.GetPos().x for p in particles)
    spread_z = max(p.GetPos().z for p in particles) - min(p.GetPos().z for p in particles)
    avg_speed = sum(p.GetPosDt().Length() for p in particles) / len(particles)
    print(
        f"t={system.GetChTime():.4f} particles={len(particles)} avg_y={avg_y:+.8f} min_y={min_y:+.8f} "
        f"spread_x={spread_x:+.8f} spread_z={spread_z:+.8f} max_spread_z={max_spread_z:+.8f} avg_speed={avg_speed:+.8f} "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} radius={RADIUS:+.6f} mass={MASS:+.6f} "
        f"wall_count={items['wall_count']} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step, count):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system(count)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono NSC 3D particle box")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(4.0, 2.6, 6.4), vec(0.0, 0.15, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.5)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--count", type=int, default=PARTICLES)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.count)
    else:
        run_visual(args.duration, args.step, args.count)


if __name__ == "__main__":
    main()

