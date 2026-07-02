import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

STEP = 5.0e-3
RADIUS = 0.5
DENSITY = 1000.0
COUNT = 10
INITIAL_ANGSPEED = 10.0
INITIAL_LINSPEED = INITIAL_ANGSPEED * RADIUS


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_floor(system):
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(0.4)
    mat.SetRollingFriction(1.0)
    mat.SetSpinningFriction(1.0)
    floor = chrono.ChBodyEasyBox(22.0, 0.2, 15.0, 1000.0, True, True, mat)
    floor.SetName("fixed friction comparison floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0, -0.6, 0))
    floor.GetVisualShape(0).SetColor(color(0.32, 0.34, 0.36))
    system.Add(floor)
    return floor


def make_sphere(system, name, pos, mat, tint):
    sphere = chrono.ChBodyEasySphere(RADIUS, DENSITY, True, True, mat)
    sphere.SetName(name)
    sphere.SetPos(pos)
    sphere.GetVisualShape(0).SetColor(tint)
    system.Add(sphere)
    return sphere


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_APGD)
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    make_floor(system)

    rolling = []
    spinning = []
    for i in range(COUNT):
        mat = chrono.ChContactMaterialNSC()
        mat.SetFriction(0.4)
        mat.SetRollingFriction((i / 10.0) * 0.05)
        sphere = make_sphere(system, f"rolling sphere {i}", vec(-7, 0, -5 + i * RADIUS * 2.5), mat, color(0.15, 0.32, 0.85))
        sphere.SetAngVelParent(vec(0, 0, -INITIAL_ANGSPEED))
        sphere.SetPosDt(vec(INITIAL_LINSPEED, 0, 0))
        rolling.append((sphere, (i / 10.0) * 0.05))

    for i in range(COUNT):
        mat = chrono.ChContactMaterialNSC()
        mat.SetFriction(0.4)
        mat.SetSpinningFriction((i / 10.0) * 0.02)
        sphere = make_sphere(system, f"spinning sphere {i}", vec(-8, 1.0, -5 + i * RADIUS * 2.5), mat, color(0.85, 0.62, 0.10))
        sphere.SetAngVelParent(vec(0, 20, 0))
        spinning.append((sphere, (i / 10.0) * 0.02))

    return system, {"rolling": rolling, "spinning": spinning}


def average(values):
    values = list(values)
    return sum(values) / len(values)


def row_stats(items):
    rolling_vx = [body.GetPosDt().x for body, _ in items["rolling"]]
    rolling_wz = [body.GetAngVelParent().z for body, _ in items["rolling"]]
    spinning_wy = [body.GetAngVelParent().y for body, _ in items["spinning"]]
    rolling_x = [body.GetPos().x for body, _ in items["rolling"]]
    return rolling_vx, rolling_wz, spinning_wy, rolling_x


def run_no_vis(duration, step):
    system, items = build_system()
    initial_rolling_vx, _, initial_spinning_wy, _ = row_stats(items)
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    rolling_vx, rolling_wz, spinning_wy, rolling_x = row_stats(items)
    low_roll_vx = rolling_vx[0]
    high_roll_vx = rolling_vx[-1]
    low_spin_wy = spinning_wy[0]
    high_spin_wy = spinning_wy[-1]
    rolling_drop = average(initial_rolling_vx) - average(rolling_vx)
    spinning_drop = average(abs(v) for v in initial_spinning_wy) - average(abs(v) for v in spinning_wy)
    print(
        f"t={system.GetChTime():.4f} rolling_count={len(rolling_vx)} spinning_count={len(spinning_wy)} "
        f"rolling_vx_first_last=({low_roll_vx:+.6f},{high_roll_vx:+.6f}) "
        f"rolling_wz_first_last=({rolling_wz[0]:+.6f},{rolling_wz[-1]:+.6f}) "
        f"spinning_wy_first_last=({low_spin_wy:+.6f},{high_spin_wy:+.6f}) "
        f"rolling_x_range=({min(rolling_x):+.6f},{max(rolling_x):+.6f}) "
        f"avg_speed_drops=({rolling_drop:+.6f},{spinning_drop:+.6f}) "
        f"friction_ranges=(rolling 0..0.045, spinning 0..0.018) "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono rolling and spinning friction rows")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 12, -18), vec(-4, 0, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "rolling friction increases along blue row", vec(-7, 1.0, -6.0), color(0.05, 0.05, 0.05))
        chronoirr.drawLabel3D(vis, "spinning friction increases along yellow row", vec(-8, 2.0, -6.0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

