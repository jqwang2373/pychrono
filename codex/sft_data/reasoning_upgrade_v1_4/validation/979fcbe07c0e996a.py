import argparse

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

RADIUS = 0.35
SPACING = 2.02 * RADIUS
STEP = 8.0e-4
INCOMING_X = -2.4
INCOMING_VX = 4.0
RESTITUTION = 0.92
FRICTION = 0.0
TARGET_COUNT = 6


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def contact_count(system):
    container = system.GetContactContainer()
    if hasattr(container, "GetNumContacts"):
        return container.GetNumContacts()
    if hasattr(container, "GetNcontacts"):
        return container.GetNcontacts()
    return 0


def make_sphere(system, name, x, initial_v, material, tint):
    body = chrono.ChBodyEasySphere(RADIUS, 1000.0, True, True, material)
    body.SetName(name)
    body.SetPos(vec(x, 0.75, 0))
    body.SetPosDt(vec(initial_v, 0, 0))
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_PSOR)
    system.GetSolver().AsIterative().SetMaxIterations(60)

    material = chrono.ChContactMaterialNSC()
    material.SetFriction(FRICTION)
    material.SetRestitution(RESTITUTION)

    spheres = [make_sphere(system, "incoming", INCOMING_X, INCOMING_VX, material, color(0.95, 0.72, 0.08))]
    for i in range(TARGET_COUNT):
        tint = color(0.08, 0.32, 0.85)
        if i == TARGET_COUNT - 1:
            tint = color(0.10, 0.65, 0.25)
        spheres.append(make_sphere(system, f"target_{i + 1}", i * SPACING, 0.0, material, tint))

    rail = chrono.ChBodyEasyBox(6.2, 0.08, 0.12, 1000.0, True, False)
    rail.SetName("momentum transfer visual rail")
    rail.SetFixed(True)
    rail.SetPos(vec(0.15, 0.18, 0))
    rail.GetVisualShape(0).SetColor(color(0.38, 0.38, 0.38))
    system.AddBody(rail)
    return system, {"spheres": spheres, "material": material}


def run_no_vis(duration, step):
    system, items = build_system()
    initial_momentum = sum(s.GetPosDt().x for s in items["spheres"])
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    velocities = [s.GetPosDt().x for s in items["spheres"]]
    positions = [s.GetPos().x for s in items["spheres"]]
    final_momentum = sum(velocities)
    print(
        f"t={system.GetChTime():.4f} sphere_count={len(items['spheres'])} "
        f"contact_count={contact_count(system)} restitution={RESTITUTION:.2f} "
        f"vx=({','.join(f'{v:+.4f}' for v in velocities)}) "
        f"x_range=({min(positions):+.4f},{max(positions):+.4f}) "
        f"incoming_vx={velocities[0]:+.4f} last_vx={velocities[-1]:+.4f} "
        f"momentum_delta={final_momentum - initial_momentum:+.4e}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono nearly elastic momentum transfer")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, 2.7, 6.2))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "nearly elastic momentum transfer", vec(-2.4, 1.55, 0), color(0.05, 0.05, 0.05))
        chronoirr.drawLabel3D(vis, "watch the last sphere leave the row", vec(1.5, 1.35, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

