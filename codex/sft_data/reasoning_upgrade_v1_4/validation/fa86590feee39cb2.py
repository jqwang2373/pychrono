import argparse
import random

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

CLUSTERS = 48
RADIUS = 0.08
MASS = 0.08
STEP = 5.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material(friction=0.55, restitution=0.04):
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(friction)
    material.SetRestitution(restitution)
    return material


def add_wall(system, material, size, pos, tint, opacity=0.32):
    wall = chrono.ChBodyEasyBox(size.x, size.y, size.z, 1000.0, True, True, material)
    wall.SetName("cluster container wall")
    wall.SetFixed(True)
    wall.SetPos(pos)
    wall.GetVisualShape(0).SetColor(tint)
    wall.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(wall)
    return wall


def sphere_offsets():
    dx = RADIUS * 0.75
    dz = RADIUS * 0.50
    return [vec(0.0, 0.0, -dz), vec(0.0, 0.0, dz), vec(-dx, 0.0, -dz), vec(dx, 0.0, -dz), vec(dx, 0.0, dz), vec(-dx, 0.0, dz)]


def add_cluster(system, material, pos, tint, large=False):
    body = chrono.ChBody()
    body.SetName("large compound cluster" if large else "six-sphere rigid cluster")
    body.SetMass(MASS * (10.0 if large else 1.0))
    body.SetInertiaXX(vec(0.02, 0.02, 0.02) if large else vec(0.002, 0.002, 0.002))
    body.SetPos(pos)
    body.SetPosDt(vec(0.0, -1.0, 0.0))
    body.EnableCollision(True)
    offsets = sphere_offsets()
    if large:
        half = 4.0 * RADIUS
        box = chrono.ChCollisionShapeBox(material, 2.0 * half, 2.0 * half, 2.0 * half)
        body.AddCollisionShape(box)
        visual_box = chrono.ChVisualShapeBox(2.0 * half, 2.0 * half, 2.0 * half)
        visual_box.SetColor(color(0.25, 0.48, 0.72))
        visual_box.SetOpacity(0.55)
        body.AddVisualShape(visual_box)
        offsets = [vec(sx * half, sy * half, sz * half) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    for offset in offsets:
        body.AddCollisionShape(chrono.ChCollisionShapeSphere(material, RADIUS), chrono.ChFramed(offset))
        sphere = chrono.ChVisualShapeSphere(RADIUS)
        sphere.SetColor(tint)
        body.AddVisualShape(sphere, chrono.ChFramed(offset))
    system.AddBody(body)
    return body


def build_system(count=CLUSTERS):
    random.seed(5)
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))
    cluster_material = make_material(0.55, 0.04)
    wall_material = make_material(0.65, 0.02)
    add_wall(system, wall_material, vec(5.2, 0.12, 2.4), vec(2.4, -0.18, 0.0), color(0.50, 0.52, 0.55), 0.65)
    add_wall(system, wall_material, vec(0.12, 2.8, 2.4), vec(-0.25, 1.1, 0.0), color(0.55, 0.55, 0.38), 0.35)
    add_wall(system, wall_material, vec(0.12, 2.8, 2.4), vec(5.0, 1.1, 0.0), color(0.55, 0.55, 0.38), 0.35)
    add_wall(system, wall_material, vec(5.2, 2.8, 0.12), vec(2.4, 1.1, -1.25), color(0.55, 0.55, 0.38), 0.28)
    add_wall(system, wall_material, vec(5.2, 2.8, 0.12), vec(2.4, 1.1, 1.25), color(0.55, 0.55, 0.38), 0.28)

    clusters = []
    rows = 8
    spacing_x = 3.8 * RADIUS
    spacing_y = 2.4 * RADIUS
    spacing_z = 3.0 * RADIUS
    palette = [color(0.12, 0.42, 0.85), color(0.10, 0.62, 0.25), color(0.92, 0.48, 0.06), color(0.75, 0.18, 0.72)]
    for i in range(count):
        layer = i // rows
        col = i % rows
        x = 0.25 + col * spacing_x + (0.5 * spacing_x if layer % 2 else 0.0)
        y = 0.45 + (layer % 10) * spacing_y
        z = -0.9 + (layer // 10) * spacing_z + random.uniform(-0.08, 0.08) * RADIUS
        clusters.append(add_cluster(system, cluster_material, vec(x, y, z), palette[layer % len(palette)]))
    clusters.append(add_cluster(system, cluster_material, vec(3.9, 1.45, 0.65), color(0.92, 0.80, 0.08), True))
    return system, {"clusters": clusters, "wall_count": 5}


def run_no_vis(duration, step, count):
    system, items = build_system(count)
    clusters = items["clusters"]
    max_contacts = 0
    min_y = min(c.GetPos().y for c in clusters)
    max_sample_speed = 0.0
    sample = clusters[min(len(clusters) - 1, 10)]
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        min_y = min(min_y, min(c.GetPos().y for c in clusters))
        max_sample_speed = max(max_sample_speed, sample.GetPosDt().Length())
    avg_y = sum(c.GetPos().y for c in clusters) / len(clusters)
    large = clusters[-1]
    print(
        f"t={system.GetChTime():.4f} clusters={len(clusters)} sample=({sample.GetPos().x:+.8f},{sample.GetPos().y:+.8f},{sample.GetPos().z:+.8f}) "
        f"sample_speed={sample.GetPosDt().Length():+.8f} max_sample_speed={max_sample_speed:+.8f} large_pos=({large.GetPos().x:+.8f},{large.GetPos().y:+.8f},{large.GetPos().z:+.8f}) "
        f"avg_y={avg_y:+.8f} min_y={min_y:+.8f} contacts={system.GetNumContacts()} max_contacts={max_contacts} cluster_radius={RADIUS:+.6f} "
        f"base_mass={MASS:+.6f} wall_count={items['wall_count']} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step, count):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system(count)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono rigid sphere clusters")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(4.2, 2.2, 4.8), vec(2.4, 0.5, 0.0))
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
    parser.add_argument("--count", type=int, default=CLUSTERS)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.count)
    else:
        run_visual(args.duration, args.step, args.count)


if __name__ == "__main__":
    main()

