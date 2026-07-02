import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


RADIUS = 0.35
SPACING = 2.02 * RADIUS
STEP = 8.0e-4
RESTITUTION = 0.92
INITIAL_SPEED = 4.0
INCOMING_X = -0.95
TARGET_COUNT = 6


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_sphere(system, name, x, initial_v, material, tint):
    body = chrono.ChBodyEasySphere(RADIUS, 1000, True, True, material)
    body.SetName(name)
    body.SetPos(vec(x, 0.75, 0))
    body.SetPosDt(vec(initial_v, 0, 0))
    body.GetVisualShape(0).SetColor(tint)
    system.Add(body)
    return body


def momentum_x(spheres):
    return sum(body.GetMass() * body.GetPosDt().x for body in spheres)


def kinetic_energy(spheres):
    return sum(0.5 * body.GetMass() * body.GetPosDt().Length() ** 2 for body in spheres)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_PSOR)
    system.GetSolver().AsIterative().SetMaxIterations(60)

    material = chrono.ChContactMaterialNSC()
    material.SetFriction(0.0)
    material.SetRestitution(RESTITUTION)

    spheres = [make_sphere(system, "incoming sphere", INCOMING_X, INITIAL_SPEED, material, color(0.95, 0.72, 0.08))]
    for i in range(TARGET_COUNT):
        tint = color(0.10, 0.65, 0.25) if i == TARGET_COUNT - 1 else color(0.08, 0.32, 0.85)
        spheres.append(make_sphere(system, f"target sphere {i + 1}", i * SPACING, 0.0, material, tint))

    rail = chrono.ChBodyEasyBox(6.2, 0.08, 0.12, 1000, True, False)
    rail.SetName("visual alignment rail")
    rail.SetFixed(True)
    rail.SetPos(vec(0.15, 0.18, 0))
    rail.GetVisualShape(0).SetColor(color(0.38, 0.38, 0.38))
    system.Add(rail)
    return system, spheres, rail


def simulate(duration, step):
    system, spheres, rail = build_system()
    initial_momentum = momentum_x(spheres)
    initial_energy = kinetic_energy(spheres)
    max_contacts = 0
    max_last_speed = abs(spheres[-1].GetPosDt().x)
    min_gap = min((spheres[i + 1].GetPos() - spheres[i].GetPos()).Length() - 2 * RADIUS for i in range(len(spheres) - 1))
    while system.GetChTime() < duration - 1.0e-12:
        max_contacts = max(max_contacts, system.GetNumContacts())
        max_last_speed = max(max_last_speed, abs(spheres[-1].GetPosDt().x))
        min_gap = min(min_gap, *((spheres[i + 1].GetPos() - spheres[i].GetPos()).Length() - 2 * RADIUS for i in range(len(spheres) - 1)))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    max_contacts = max(max_contacts, system.GetNumContacts())
    max_last_speed = max(max_last_speed, abs(spheres[-1].GetPosDt().x))
    min_gap = min(min_gap, *((spheres[i + 1].GetPos() - spheres[i].GetPos()).Length() - 2 * RADIUS for i in range(len(spheres) - 1)))
    return system, spheres, rail, initial_momentum, initial_energy, max_contacts, max_last_speed, min_gap


def print_state(system, spheres, rail, initial_momentum, initial_energy, max_contacts, max_last_speed, min_gap):
    velocities = ",".join(f"{body.GetPosDt().x:+.6f}" for body in spheres)
    positions = ",".join(f"{body.GetPos().x:+.6f}" for body in spheres)
    px = momentum_x(spheres)
    energy = kinetic_energy(spheres)
    print(
        f"t={system.GetChTime():.4f} vx=[{velocities}] x=[{positions}] "
        f"momentum_x={px:+.8f} momentum_error={px-initial_momentum:+.3e} "
        f"kinetic_energy={energy:+.8f} energy_ratio={energy/initial_energy if initial_energy else 0.0:+.8f} "
        f"last_sphere_speed={spheres[-1].GetPosDt().x:+.8f} max_last_sphere_speed={max_last_speed:+.8f} "
        f"min_gap={min_gap:+.8f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"spheres={len(spheres)} incoming_x={INCOMING_X:+.3f} radius={RADIUS:.3f} restitution={RESTITUTION:.3f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, spheres, rail = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono momentum transfer row")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, 2.7, 6.2), vec(0, 0.75, 0))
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

