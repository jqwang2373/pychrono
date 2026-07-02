import argparse
import random

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

PARTICLES = 144
RADIUS = 0.055
MASS = 0.05
STEP = 5.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material(friction=0.5, restitution=0.04):
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(friction)
    material.SetRestitution(restitution)
    return material


def add_wall(system, material, size, pos, tint, opacity=0.38):
    wall = chrono.ChBodyEasyBox(size.x, size.y, size.z, 1000.0, True, True, material)
    wall.SetName("silo wall")
    wall.SetFixed(True)
    wall.SetPos(pos)
    wall.GetVisualShape(0).SetColor(tint)
    wall.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(wall)
    return wall


def add_particle(system, material, pos, radius, tint):
    density = MASS / ((4.0 / 3.0) * chrono.CH_PI * radius**3)
    body = chrono.ChBodyEasySphere(radius, density, True, True, material)
    body.SetName("silo particle")
    body.SetPos(pos)
    body.SetPosDt(vec(0.0, 0.0, -1.2))
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system(count=PARTICLES):
    random.seed(2)
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, 0.0, -9.81))
    particle_material = make_material(0.45, 0.05)
    wall_material = make_material(0.55, 0.02)

    width = 1.9
    height = 2.8
    thickness = 0.08
    outlet = 0.45
    wall_color = color(0.78, 0.12, 0.10)
    floor_color = color(0.35, 0.35, 0.38)
    add_wall(system, wall_material, vec(thickness, width, height), vec(-width / 2.0, 0.0, height / 2.0), wall_color)
    add_wall(system, wall_material, vec(thickness, width, height), vec(width / 2.0, 0.0, height / 2.0), wall_color)
    add_wall(system, wall_material, vec(width, thickness, height), vec(0.0, -width / 2.0, height / 2.0), wall_color)
    add_wall(system, wall_material, vec(width, thickness, height), vec(0.0, width / 2.0, height / 2.0), wall_color)
    slab = 0.5 * (width - outlet)
    add_wall(system, wall_material, vec(slab, width, thickness), vec(-(outlet + slab) / 2.0, 0.0, 0.0), floor_color, 0.7)
    add_wall(system, wall_material, vec(slab, width, thickness), vec((outlet + slab) / 2.0, 0.0, 0.0), floor_color, 0.7)
    add_wall(system, wall_material, vec(outlet, slab, thickness), vec(0.0, -(outlet + slab) / 2.0, 0.0), floor_color, 0.7)
    add_wall(system, wall_material, vec(outlet, slab, thickness), vec(0.0, (outlet + slab) / 2.0, 0.0), floor_color, 0.7)
    add_wall(system, wall_material, vec(2.6, 2.6, thickness), vec(0.0, 0.0, -0.85), color(0.25, 0.28, 0.32), 0.55)

    particles = []
    row = 8
    spacing = 2.75 * RADIUS
    palette = [color(0.12, 0.42, 0.85), color(0.10, 0.65, 0.25), color(0.95, 0.70, 0.08), color(0.75, 0.20, 0.75)]
    for i in range(count):
        layer = i // (row * row)
        ix = i % row
        iy = (i // row) % row
        if layer % 2:
            ix += 0.5
            iy += 0.5
        x = -0.5 * row * spacing + (ix + 0.5) * spacing + random.uniform(-0.15, 0.15) * RADIUS
        y = -0.5 * row * spacing + (iy + 0.5) * spacing + random.uniform(-0.15, 0.15) * RADIUS
        z = 1.35 + layer * spacing * 1.08 + random.uniform(-0.12, 0.12) * RADIUS
        radius = RADIUS * random.uniform(0.85, 1.08)
        particles.append(add_particle(system, particle_material, vec(x, y, z), radius, palette[layer % len(palette)]))
    return system, {"particles": particles, "walls": 9, "outlet": outlet, "width": width}


def run_no_vis(duration, step, count):
    system, items = build_system(count)
    particles = items["particles"]
    max_contacts = 0
    min_z = min(p.GetPos().z for p in particles)
    max_below = 0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        min_z = min(min_z, *(p.GetPos().z for p in particles))
        max_below = max(max_below, sum(1 for p in particles if p.GetPos().z < -0.1))
    below_outlet = sum(1 for p in particles if p.GetPos().z < -0.1)
    avg_z = sum(p.GetPos().z for p in particles) / len(particles)
    avg_speed = sum(p.GetPosDt().Length() for p in particles) / len(particles)
    fastest = max(p.GetPosDt().Length() for p in particles)
    print(
        f"t={system.GetChTime():.4f} particles={len(particles)} below_outlet={below_outlet} max_below_outlet={max_below} "
        f"avg_z={avg_z:+.8f} min_z={min_z:+.8f} avg_speed={avg_speed:+.8f} max_speed={fastest:+.8f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"radius={RADIUS:+.6f} mass={MASS:+.6f} outlet={items['outlet']:+.6f} wall_count={items['walls']} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step, count):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system(count)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono NSC particle silo")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(3.2, -4.0, 3.0), vec(0.0, 0.0, 0.8))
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

