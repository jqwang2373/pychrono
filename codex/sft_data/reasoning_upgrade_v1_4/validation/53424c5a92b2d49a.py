import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

FLOOR_SIZE = 5.0
RADIUS = 0.2
STEM_RADIUS = 0.04
MASS = 0.01
HEIGHT = 2.4 * RADIUS
MAIN_CENTER_LOCAL = chrono.ChVector3d(0.0, 0.0, 0.04)
STEM_CENTER_LOCAL = chrono.ChVector3d(0.0, 0.0, HEIGHT - RADIUS - STEM_RADIUS + 0.04)
STEP = 2.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material():
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(0.4)
    material.SetRestitution(0.0)
    material.SetYoungModulus(1.0e7)
    material.SetKn(1.0e3)
    material.SetGn(1.0)
    return material


def build_system():
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, 0.0, -9.81))
    material = make_material()

    floor = chrono.ChBodyEasyBox(FLOOR_SIZE, FLOOR_SIZE, 0.04, 1000.0, True, True, material)
    floor.SetName("tippe top floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0.0, 0.0, -0.02))
    floor.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.74))
    floor.GetVisualShape(0).SetOpacity(0.55)
    system.AddBody(floor)

    top = chrono.ChBody()
    top.SetName("compound tippe top body")
    top.SetMass(MASS)
    top.SetInertiaXX(vec(1.0e-4, 1.0e-4, 5.0e-5))
    top.SetPos(vec(0.0, 0.0, RADIUS - 0.04))
    top.SetAngVelParent(vec(0.0, 0.4, 200.0))
    body_shape = chrono.ChVisualShapeSphere(RADIUS)
    body_shape.SetColor(color(0.12, 0.42, 0.85))
    top.AddVisualShape(body_shape, chrono.ChFramed(MAIN_CENTER_LOCAL))
    stem_shape = chrono.ChVisualShapeSphere(STEM_RADIUS)
    stem_shape.SetColor(color(0.12, 0.42, 0.85))
    top.AddVisualShape(stem_shape, chrono.ChFramed(STEM_CENTER_LOCAL))
    stripe = chrono.ChVisualShapeBox(0.02, 1.3 * RADIUS, 0.02)
    stripe.SetColor(color(0.95, 0.55, 0.12))
    top.AddVisualShape(stripe, chrono.ChFramed(MAIN_CENTER_LOCAL))
    top.AddCollisionShape(chrono.ChCollisionShapeSphere(material, RADIUS), chrono.ChFramed(MAIN_CENTER_LOCAL))
    top.AddCollisionShape(chrono.ChCollisionShapeSphere(material, STEM_RADIUS), chrono.ChFramed(STEM_CENTER_LOCAL))
    top.EnableCollision(True)
    system.AddBody(top)
    return system, {"floor": floor, "top": top}


def world_main_center(top):
    return top.TransformPointLocalToParent(MAIN_CENTER_LOCAL)


def world_stem_center(top):
    return top.TransformPointLocalToParent(STEM_CENTER_LOCAL)


def run_no_vis(duration, step):
    system, items = build_system()
    top = items["top"]
    max_contacts = 0
    min_main_clearance = world_main_center(top).z - RADIUS
    max_tilt = 0.0
    max_spin = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        main = world_main_center(top)
        stem = world_stem_center(top)
        axis = stem - main
        axis.Normalize()
        tilt = math.acos(max(-1.0, min(1.0, axis.z)))
        max_tilt = max(max_tilt, tilt)
        max_spin = max(max_spin, abs(top.GetAngVelParent().z))
        min_main_clearance = min(min_main_clearance, main.z - RADIUS)
        max_contacts = max(max_contacts, system.GetNumContacts())

    pos = top.GetPos()
    omega = top.GetAngVelParent()
    main = world_main_center(top)
    stem = world_stem_center(top)
    axis = stem - main
    axis.Normalize()
    tilt = math.acos(max(-1.0, min(1.0, axis.z)))
    kinetic_spin = 0.5 * 5.0e-5 * omega.z * omega.z
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"omega=({omega.x:+.8f},{omega.y:+.8f},{omega.z:+.8f}) main_center=({main.x:+.8f},{main.y:+.8f},{main.z:+.8f}) "
        f"stem_center=({stem.x:+.8f},{stem.y:+.8f},{stem.z:+.8f}) tilt={tilt:+.8f} max_tilt={max_tilt:+.8f} "
        f"spin_energy={kinetic_spin:+.8f} max_spin={max_spin:+.8f} main_clearance={main.z - RADIUS:+.8f} min_main_clearance={min_main_clearance:+.8f} "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} mass={MASS:+.6f} radius={RADIUS:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono compound contact tippe top")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, -1.6, 0.85), vec(0.0, 0.0, 0.20))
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
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

