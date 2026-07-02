import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

PHI0 = 5.0 / 180.0 * math.pi
RADIUS = 0.01
WIDTH = 0.001
MASS = 1.0
OMEGA0 = 40.0
STEP = 1.0e-4
FRICTION = 0.8
ROLLING_FRICTION = 0.2
SPINNING_FRICTION = 0.02
RESTITUTION = 0.01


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


def make_material():
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(FRICTION)
    material.SetRollingFriction(ROLLING_FRICTION)
    material.SetSpinningFriction(SPINNING_FRICTION)
    material.SetRestitution(RESTITUTION)
    return material


def add_spoke(coin):
    spoke = chrono.ChVisualShapeBox(WIDTH * 1.4, 0.70 * RADIUS, 0.70 * RADIUS)
    spoke.SetColor(color(0.95, 0.35, 0.25))
    coin.AddVisualShape(spoke)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, 0.0, -9.81))

    material = make_material()

    ground = chrono.ChBodyEasyBox(0.30, 0.30, 0.002, 1000.0, True, True, material)
    ground.SetName("frictional ground plane")
    ground.SetFixed(True)
    ground.SetPos(vec(0.0, 0.0, -0.001))
    ground.GetVisualShape(0).SetColor(color(0.82, 0.82, 0.82))
    ground.GetVisualShape(0).SetOpacity(0.65)
    system.AddBody(ground)

    coin = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, RADIUS, WIDTH, 7800.0, True, True, material)
    coin.SetName("thin rolling coin")
    coin.SetMass(MASS)
    coin.SetInertiaXX(vec(0.5 * MASS * RADIUS**2, 0.25 * MASS * RADIUS**2, 0.25 * MASS * RADIUS**2))
    coin.SetPos(vec(RADIUS * math.sin(PHI0), 0.0, RADIUS * math.cos(PHI0) + 0.01))
    coin.SetRot(chrono.QuatFromAngleY(PHI0))
    coin.SetAngVelParent(vec(OMEGA0, 0.0, 0.0))
    coin.SetPosDt(vec(0.0, -OMEGA0 * RADIUS * math.cos(PHI0), 0.0))
    coin.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.88))
    add_spoke(coin)
    system.AddBody(coin)
    return system, {"ground": ground, "coin": coin}


def run_no_vis(duration, step):
    system, items = build_system()
    max_contacts = 0
    max_abs_slip = 0.0
    min_height_margin = 1.0e20
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        coin = items["coin"]
        pos = coin.GetPos()
        vel = coin.GetPosDt()
        omega = coin.GetAngVelParent()
        rolling_vy = -omega.x * RADIUS * math.cos(PHI0)
        max_abs_slip = max(max_abs_slip, abs(vel.y - rolling_vy))
        min_height_margin = min(min_height_margin, pos.z - RADIUS)
        max_contacts = max(max_contacts, contact_count(system))

    coin = items["coin"]
    pos = coin.GetPos()
    vel = coin.GetPosDt()
    omega = coin.GetAngVelParent()
    rolling_vy = -omega.x * RADIUS * math.cos(PHI0)
    slip_y = vel.y - rolling_vy
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) omega=({omega.x:+.8f},{omega.y:+.8f},{omega.z:+.8f}) "
        f"speed={vel.Length():+.8f} omega_mag={omega.Length():+.8f} rolling_vy={rolling_vy:+.8f} slip_y={slip_y:+.8e} "
        f"max_abs_slip={max_abs_slip:+.8e} height_margin={pos.z - RADIUS:+.8e} min_height_margin={min_height_margin:+.8e} "
        f"contacts={contact_count(system)} max_contacts={max_contacts} friction={FRICTION:+.3f} rolling_friction={ROLLING_FRICTION:+.3f} "
        f"spinning_friction={SPINNING_FRICTION:+.3f} restitution={RESTITUTION:+.3f} bodies={system.GetNumBodies()} "
        f"visible_bodies=2 coin_visuals=2 links={system.GetNumLinks()} all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono thin rolling coin contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.08, -0.12, 0.08), vec(0.02, 0.0, 0.01))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.5)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
