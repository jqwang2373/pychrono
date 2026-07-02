import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

RADIUS = 0.05
MASS = 0.25
GRAVITY = 9.81
CONTACT_STIFFNESS = 2.0e6
CONTACT_DAMPING = 200.0
STEP = 2.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def sphere_density(mass, radius):
    return mass / ((4.0 / 3.0) * math.pi * radius**3)


def make_material():
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(0.0)
    material.SetRestitution(0.02)
    material.SetKn(CONTACT_STIFFNESS)
    material.SetGn(CONTACT_DAMPING)
    material.SetKt(CONTACT_STIFFNESS)
    material.SetGt(CONTACT_DAMPING)
    return material


def add_tick(system, y, tint):
    tick = chrono.ChBodyEasyBox(0.12, 0.003, 0.010, 1000.0, True, False)
    tick.SetName("contact-coordinate height tick")
    tick.SetFixed(True)
    tick.SetPos(vec(-0.16, y, 0))
    tick.GetVisualShape(0).SetColor(tint)
    system.AddBody(tick)
    return tick


def build_system():
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))
    material = make_material()

    floor = chrono.ChBodyEasyBox(0.70, 0.018, 0.22, 1000.0, True, True, material)
    floor.SetName("stiff one-dimensional contact stop")
    floor.SetFixed(True)
    floor.SetPos(vec(0, -0.009, 0))
    floor.GetVisualShape(0).SetColor(color(0.55, 0.55, 0.55))
    floor.GetVisualShape(0).SetOpacity(0.75)
    system.AddBody(floor)

    sphere = chrono.ChBodyEasySphere(RADIUS, sphere_density(MASS, RADIUS), True, True, material)
    sphere.SetName("falling contact-coordinate sphere")
    sphere.SetMass(MASS)
    sphere.SetPos(vec(0, RADIUS + 0.05, 0))
    sphere.GetVisualShape(0).SetColor(color(0.88, 0.14, 0.10))
    system.AddBody(sphere)

    guide = chrono.ChBodyEasyBox(0.012, 0.30, 0.012, 1000.0, True, False)
    guide.SetName("visible contact height guide")
    guide.SetFixed(True)
    guide.SetPos(vec(-0.16, 0.12, 0))
    guide.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    guide.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(guide)
    add_tick(system, RADIUS, color(0.95, 0.80, 0.08))
    add_tick(system, RADIUS + 0.05, color(0.18, 0.42, 0.90))
    return system, sphere, floor


def penetration(sphere):
    return max(0.0, RADIUS - sphere.GetPos().y)


def approximate_normal_force(sphere):
    depth = penetration(sphere)
    if depth <= 0.0:
        return 0.0
    closing_speed = max(0.0, -sphere.GetPosDt().y)
    return CONTACT_STIFFNESS * depth + CONTACT_DAMPING * closing_speed


def simulate(duration, step):
    system, sphere, floor = build_system()
    max_penetration = penetration(sphere)
    max_contacts = system.GetNumContacts()
    max_speed = sphere.GetPosDt().Length()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_penetration = max(max_penetration, penetration(sphere))
        max_contacts = max(max_contacts, system.GetNumContacts())
        max_speed = max(max_speed, sphere.GetPosDt().Length())
    return system, sphere, floor, max_penetration, max_contacts, max_speed


def print_state(system, sphere, floor, max_penetration, max_contacts, max_speed):
    pos = sphere.GetPos()
    vel = sphere.GetPosDt()
    depth = penetration(sphere)
    print(
        f"t={system.GetChTime():.4f} y={pos.y:+.8f} vy={vel.y:+.8f} "
        f"penetration={depth:+.8e} max_penetration={max_penetration:+.8e} "
        f"approx_normal_force={approximate_normal_force(sphere):+.8f} "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} max_speed={max_speed:+.8f} "
        f"radius={RADIUS:.3f} mass={MASS:.3f} k={CONTACT_STIFFNESS:.1f} c={CONTACT_DAMPING:.1f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, sphere, floor = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono stiff contact-coordinate stop")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.45, 0.55, 0.50), vec(0, 0.06, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.25)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

