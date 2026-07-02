import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"


PHI0 = 5.0 / 180.0 * math.pi
RADIUS = 0.01
WIDTH = 0.001
MASS = 1.0
OMEGA0 = 40.0
STEP = 1.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material():
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(0.8)
    material.SetRollingFriction(0.2)
    material.SetSpinningFriction(0.02)
    material.SetRestitution(0.01)
    return material


def add_spokes(coin):
    spoke_a = chrono.ChVisualShapeBox(WIDTH * 1.4, 0.70 * RADIUS, 0.010 * RADIUS)
    spoke_a.SetColor(color(0.95, 0.35, 0.25))
    coin.AddVisualShape(spoke_a)
    spoke_b = chrono.ChVisualShapeBox(WIDTH * 1.4, 0.010 * RADIUS, 0.70 * RADIUS)
    spoke_b.SetColor(color(0.95, 0.35, 0.25))
    coin.AddVisualShape(spoke_b)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, 0.0, -9.81))

    material = make_material()
    ground = chrono.ChBodyEasyBox(0.30, 0.30, 0.002, 1000.0, True, True, material)
    ground.SetName("rolling coin contact ground")
    ground.SetFixed(True)
    ground.SetPos(vec(0.0, 0.0, -0.001))
    ground.GetVisualShape(0).SetColor(color(0.82, 0.82, 0.82))
    ground.GetVisualShape(0).SetOpacity(0.65)
    system.AddBody(ground)

    coin = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, RADIUS, WIDTH, 7800.0, True, True, material)
    coin.SetName("thin rolling coin with contact")
    coin.SetMass(MASS)
    coin.SetInertiaXX(vec(0.5 * MASS * RADIUS**2, 0.25 * MASS * RADIUS**2, 0.25 * MASS * RADIUS**2))
    coin.SetPos(vec(RADIUS * math.sin(PHI0), 0.0, RADIUS * math.cos(PHI0) + 0.01))
    coin.SetRot(chrono.QuatFromAngleY(PHI0))
    coin.SetAngVelParent(vec(OMEGA0, 0.0, 0.0))
    coin.SetPosDt(vec(0.0, -OMEGA0 * RADIUS * math.cos(PHI0), 0.0))
    coin.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.88))
    add_spokes(coin)
    system.AddBody(coin)
    return system, {"coin": coin, "ground": ground}


def run_no_vis(duration, step):
    system, items = build_system()
    coin = items["coin"]
    max_contacts = 0
    min_height = coin.GetPos().z
    max_abs_slip_proxy = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        min_height = min(min_height, coin.GetPos().z)
        slip_proxy = coin.GetPosDt().y + coin.GetAngVelParent().x * RADIUS * math.cos(PHI0)
        max_abs_slip_proxy = max(max_abs_slip_proxy, abs(slip_proxy))

    pos = coin.GetPos()
    vel = coin.GetPosDt()
    omega = coin.GetAngVelParent()
    slip_proxy = vel.y + omega.x * RADIUS * math.cos(PHI0)
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) omega=({omega.x:+.8f},{omega.y:+.8f},{omega.z:+.8f}) "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} min_height={min_height:+.8f} "
        f"slip_proxy={slip_proxy:+.8f} max_abs_slip_proxy={max_abs_slip_proxy:+.8f} "
        f"radius={RADIUS:+.6f} width={WIDTH:+.6f} friction=+0.800000 rolling_friction=+0.200000 bodies={system.GetNumBodies()}"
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
        system.DoStepDynamics(step)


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
