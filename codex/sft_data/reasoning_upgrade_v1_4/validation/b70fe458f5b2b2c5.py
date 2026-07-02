import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 2.5
RADIUS = 0.05
MASS = 0.025
GRAVITY = 10.0
CONTACT_STIFFNESS = 1.0e3
CONTACT_DAMPING = 0.2
FRICTION = 0.1
STEP = 2.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material():
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(FRICTION)
    material.SetRestitution(0.02)
    material.SetKn(CONTACT_STIFFNESS)
    material.SetGn(CONTACT_DAMPING)
    material.SetKt(CONTACT_STIFFNESS)
    material.SetGt(CONTACT_DAMPING)
    return material


def sphere_density():
    return MASS / ((4.0 / 3.0) * math.pi * RADIUS**3)


def build_system():
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -GRAVITY))
    material = make_material()

    floor = chrono.ChBodyEasyBox(LENGTH, LENGTH, 0.025, 1000.0, False, True, material)
    floor.SetName("preloaded sliding contact floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0, 0, -0.0125))
    system.AddBody(floor)

    visible_floor = chrono.ChBodyEasyBox(1.0, 1.0, 0.018, 1000.0, True, False)
    visible_floor.SetName("visible contact floor patch")
    visible_floor.SetFixed(True)
    visible_floor.SetPos(vec(0, 0, -0.009))
    visible_floor.GetVisualShape(0).SetColor(color(0.84, 0.84, 0.68))
    visible_floor.GetVisualShape(0).SetOpacity(0.62)
    system.AddBody(visible_floor)

    rail = chrono.ChBodyEasyBox(1.80, 0.012, 0.012, 1000.0, True, False)
    rail.SetName("visible tangential sliding guide")
    rail.SetFixed(True)
    rail.SetPos(vec(0, -0.16, 0.018))
    rail.GetVisualShape(0).SetColor(color(0.16, 0.16, 0.16))
    system.AddBody(rail)

    preload_z = RADIUS - MASS * GRAVITY / (0.5 * CONTACT_STIFFNESS)
    sphere = chrono.ChBodyEasySphere(RADIUS, sphere_density(), True, True, material)
    sphere.SetName("preloaded sliding contact sphere")
    sphere.SetMass(MASS)
    sphere.SetPos(vec(-0.4, 0.0, preload_z))
    sphere.SetPosDt(vec(1.0, 0.0, 0.0))
    sphere.GetVisualShape(0).SetColor(color(0.90, 0.12, 0.10))
    system.AddBody(sphere)

    stripe = chrono.ChVisualShapeBox(1.8 * RADIUS, 0.010, 0.010)
    stripe.SetColor(color(0.08, 0.08, 0.08))
    sphere.AddVisualShape(stripe, chrono.ChFramed(vec(0, 0, 0)))
    return system, sphere, floor


def penetration(sphere):
    return max(0.0, RADIUS - sphere.GetPos().z)


def slip_metrics(sphere):
    vel = sphere.GetPosDt()
    omega = sphere.GetAngVelParent()
    tangential_speed = math.sqrt(vel.x * vel.x + vel.y * vel.y)
    roll_speed = RADIUS * abs(omega.y)
    return tangential_speed, roll_speed, tangential_speed - roll_speed


def simulate(duration, step):
    system, sphere, floor = build_system()
    initial_x = sphere.GetPos().x
    max_contacts = system.GetNumContacts()
    max_penetration = penetration(sphere)
    max_abs_slip = 0.0
    min_z = sphere.GetPos().z
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        _tangential, _roll, slip = slip_metrics(sphere)
        max_abs_slip = max(max_abs_slip, abs(slip))
        max_contacts = max(max_contacts, system.GetNumContacts())
        max_penetration = max(max_penetration, penetration(sphere))
        min_z = min(min_z, sphere.GetPos().z)
    return system, sphere, floor, initial_x, min_z, max_penetration, max_abs_slip, max_contacts


def print_state(system, sphere, floor, initial_x, min_z, max_penetration, max_abs_slip, max_contacts):
    pos = sphere.GetPos()
    vel = sphere.GetPosDt()
    omega = sphere.GetAngVelParent()
    tangential_speed, roll_speed, slip = slip_metrics(sphere)
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) omega=({omega.x:+.8f},{omega.y:+.8f},{omega.z:+.8f}) "
        f"tangential_speed={tangential_speed:+.8f} roll_speed={roll_speed:+.8f} slip={slip:+.8f} "
        f"max_abs_slip={max_abs_slip:+.8f} distance_x={pos.x - initial_x:+.8f} min_z={min_z:+.8f} "
        f"penetration={penetration(sphere):+.8e} max_penetration={max_penetration:+.8e} "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} friction={FRICTION:.3f} "
        f"k={CONTACT_STIFFNESS:.1f} c={CONTACT_DAMPING:.3f} "
        f"bodies={system.GetNumBodies()} visible_bodies=3 "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, sphere, floor = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono preloaded sliding sphere contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.45, -0.70, 0.48), vec(0.0, 0.0, 0.08))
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

