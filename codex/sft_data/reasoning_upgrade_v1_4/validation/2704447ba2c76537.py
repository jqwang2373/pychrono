import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

RADIUS = 0.1
MASS = 1.6
CONTACT_STIFFNESS = 1.0e5
CONTACT_DAMPING = 0.0
FRICTION = 0.2
RESTITUTION = 0.5
GRAVITY = 10.0
PATCH_A = 0.25
STEP = 2.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material():
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(FRICTION)
    material.SetRestitution(RESTITUTION)
    material.SetKn(CONTACT_STIFFNESS)
    material.SetGn(CONTACT_DAMPING)
    material.SetKt(CONTACT_STIFFNESS)
    material.SetGt(CONTACT_DAMPING)
    return material


def add_triangle_visual(body, points, tint, opacity):
    mesh = chrono.ChTriangleMeshConnected()
    mesh.AddTriangle(points[0], points[1], points[2])
    shape = chrono.ChVisualShapeTriangleMesh()
    shape.SetMesh(mesh)
    shape.SetColor(tint)
    shape.SetOpacity(opacity)
    shape.SetBackfaceCull(False)
    body.AddVisualShape(shape)
    for i, j in ((0, 1), (1, 2), (2, 0)):
        edge = chrono.ChVisualShapeSegment()
        edge.SetLineGeometry(chrono.ChLineSegment(points[i], points[j]))
        edge.SetThickness(3)
        edge.SetColor(color(0.06, 0.06, 0.06))
        body.AddVisualShape(edge)


def add_checker_tiles(system):
    tile = 0.25
    for ix in range(-1, 2):
        for iy in range(-1, 2):
            shade = 0.60 if (ix + iy) % 2 else 0.78
            body = chrono.ChBodyEasyBox(tile, tile, 0.004, 1000.0, True, False)
            body.SetName("visible sphere-triangle checker tile")
            body.SetFixed(True)
            body.SetPos(vec((ix + 0.5) * tile, (iy + 0.5) * tile, -0.004))
            body.GetVisualShape(0).SetColor(color(shade, shade, shade))
            body.GetVisualShape(0).SetOpacity(0.35)
            system.AddBody(body)


def build_system():
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -GRAVITY))
    material = make_material()
    floor = chrono.ChBodyEasyBox(1.6, 1.6, 0.02, 1000.0, False, True, material)
    floor.SetName("sphere-triangle SMC contact floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0.5 * PATCH_A, 0.5 * PATCH_A, -0.01))
    system.AddBody(floor)
    tri0 = [vec(-PATCH_A, -PATCH_A, 0.002), vec(2.0 * PATCH_A, -PATCH_A, 0.002), vec(-PATCH_A, 2.0 * PATCH_A, 0.002)]
    tri1 = [vec(2.0 * PATCH_A, -PATCH_A, 0.004), vec(2.0 * PATCH_A, 2.0 * PATCH_A, 0.004), vec(-PATCH_A, 2.0 * PATCH_A, 0.004)]
    add_triangle_visual(floor, tri0, color(0.10, 0.42, 0.90), 0.55)
    add_triangle_visual(floor, tri1, color(0.10, 0.56, 0.90), 0.55)
    add_checker_tiles(system)

    density = MASS / ((4.0 / 3.0) * math.pi * RADIUS**3)
    spheres = []
    for i in range(6):
        vx = math.sin(i / 6.0 * 2.0 * math.pi)
        vy = math.cos(i / 6.0 * 2.0 * math.pi)
        sphere = chrono.ChBodyEasySphere(RADIUS, density, True, True, material)
        sphere.SetName(f"sphere-triangle contact sphere {i}")
        sphere.SetMass(MASS)
        sphere.SetPos(vec(2.0 * RADIUS * vx + 0.2, 2.0 * RADIUS * vy + 0.2, 1.1 * RADIUS))
        sphere.SetPosDt(vec(1.2 * vx, 1.2 * vy, 0))
        sphere.GetVisualShape(0).SetColor(color(0.95, 0.48, 0.08))
        marker = chrono.ChVisualShapeBox(1.6 * RADIUS, 0.010, 0.010)
        marker.SetColor(color(0.08, 0.08, 0.08))
        sphere.AddVisualShape(marker)
        system.AddBody(sphere)
        spheres.append(sphere)
    return system, spheres, floor


def summarize(spheres):
    zs = [sphere.GetPos().z for sphere in spheres]
    speeds = [sphere.GetPosDt().Length() for sphere in spheres]
    norm2 = 0.0
    for sphere in spheres:
        pos = sphere.GetPos()
        norm2 += pos.x * pos.x + pos.y * pos.y + pos.z * pos.z
    return sum(zs) / len(zs), min(zs), max(zs), sum(speeds) / len(speeds), max(speeds), math.sqrt(norm2)


def simulate(duration, step):
    system, spheres, floor = build_system()
    max_contacts = system.GetNumContacts()
    min_avg_z = summarize(spheres)[0]
    max_speed_seen = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        avg_z, _min_z, _max_z, _avg_speed, max_speed, _norm = summarize(spheres)
        min_avg_z = min(min_avg_z, avg_z)
        max_speed_seen = max(max_speed_seen, max_speed)
        max_contacts = max(max_contacts, system.GetNumContacts())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, spheres, floor, max_contacts, min_avg_z, max_speed_seen


def print_state(system, spheres, floor, max_contacts, min_avg_z, max_speed_seen):
    avg_z, min_z, max_z, avg_speed, max_speed, position_norm = summarize(spheres)
    print(
        f"t={system.GetChTime():.4f} spheres={len(spheres)} avg_z={avg_z:+.8f} min_z={min_z:+.8f} max_z={max_z:+.8f} "
        f"min_avg_z={min_avg_z:+.8f} avg_speed={avg_speed:+.8f} max_speed={max_speed:+.8f} max_speed_seen={max_speed_seen:+.8f} "
        f"position_norm={position_norm:+.8f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"radius={RADIUS:.3f} mass={MASS:.3f} friction={FRICTION:.3f} restitution={RESTITUTION:.3f} "
        f"k={CONTACT_STIFFNESS:.1f} c={CONTACT_DAMPING:.1f} patch_a={PATCH_A:.3f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, spheres, floor = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono six-sphere triangle-patch contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.85, -0.95, 0.70), vec(0.15, 0.15, 0.08))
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

