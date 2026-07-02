import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"


PHI0 = math.pi / 180.0
RADIUS = 0.01
WIDTH = 0.001
MASS = 1.0
OMEGA_Z = 10.0 * math.pi
STEP = 5.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add_coin_spokes(coin):
    spoke_a = chrono.ChVisualShapeBox(WIDTH * 1.4, 0.72 * RADIUS, 0.010 * RADIUS)
    spoke_a.SetColor(color(0.95, 0.35, 0.20))
    coin.AddVisualShape(spoke_a)
    spoke_b = chrono.ChVisualShapeBox(WIDTH * 1.4, 0.010 * RADIUS, 0.72 * RADIUS)
    spoke_b.SetColor(color(0.95, 0.35, 0.20))
    coin.AddVisualShape(spoke_b)


def expected_center(time):
    return vec(RADIUS * math.sin(PHI0), OMEGA_Z * RADIUS * math.sin(PHI0) * time, RADIUS * math.cos(PHI0))


def make_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBodyEasyBox(0.12, 0.12, 0.002, 1000.0, True, False)
    ground.SetName("ideal rolling coin ground plane")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.SetPos(vec(0.0, 0.0, -0.001))
    ground.GetVisualShape(0).SetColor(color(0.82, 0.82, 0.82))
    ground.GetVisualShape(0).SetOpacity(0.65)
    system.AddBody(ground)

    coin = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, RADIUS, WIDTH, 7800.0, True, False)
    coin.SetName("tilted ideal rolling coin")
    coin.SetMass(MASS)
    coin.SetInertiaXX(vec(0.5 * MASS * RADIUS * RADIUS, 0.25 * MASS * RADIUS * RADIUS, 0.25 * MASS * RADIUS * RADIUS))
    coin.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.88))
    add_coin_spokes(coin)
    system.AddBody(coin)
    update_ideal_rolling(system, coin)
    return system, {"ground": ground, "coin": coin}


def update_ideal_rolling(system, coin):
    t = system.GetChTime()
    coin.SetPos(expected_center(t))
    coin.SetRot(chrono.QuatFromAngleZ(OMEGA_Z * t) * chrono.QuatFromAngleY(PHI0))
    coin.SetPosDt(vec(0.0, OMEGA_Z * RADIUS * math.sin(PHI0), 0.0))
    coin.SetAngVelParent(vec(0.0, 0.0, OMEGA_Z))


def run_no_vis(duration, step):
    system, items = make_system()
    coin = items["coin"]
    max_center_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_ideal_rolling(system, coin)
        expected = expected_center(system.GetChTime())
        max_center_error = max(max_center_error, (coin.GetPos() - expected).Length())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_ideal_rolling(system, coin)

    pos = coin.GetPos()
    vel = coin.GetPosDt()
    omega = coin.GetAngVelParent()
    expected = expected_center(system.GetChTime())
    rolling_speed = OMEGA_Z * RADIUS * math.sin(PHI0)
    center_error = (pos - expected).Length()
    height_error = pos.z - RADIUS * math.cos(PHI0)
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) omega=({omega.x:+.8f},{omega.y:+.8f},{omega.z:+.8f}) "
        f"expected_y={expected.y:+.8f} y_error={pos.y-expected.y:+.3e} center_error={center_error:+.3e} "
        f"max_center_error={max_center_error:+.3e} rolling_speed={rolling_speed:+.8f} "
        f"height_error={height_error:+.3e} phi0={PHI0:+.8f} radius={RADIUS:+.6f} bodies={system.GetNumBodies()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = make_system()
    coin = items["coin"]
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono ideal tilted rolling coin")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.055, -0.085, 0.055), vec(0.012, 0.0, 0.010))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        update_ideal_rolling(system, coin)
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
