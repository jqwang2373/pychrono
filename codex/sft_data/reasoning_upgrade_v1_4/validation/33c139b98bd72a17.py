import argparse

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3
ANCHOR_X = -0.9
REST_TO_ANCHOR = 0.9
INITIAL_OFFSET = 0.65
TOWER_MASS = 20.0
ABSORBER_MASS = 2.0
TOWER_K = 85.0
TOWER_C = 0.9
TMD_K = 8.5
TMD_C = 1.6


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_anchor(system, z):
    anchor = chrono.ChBodyEasyBox(0.16, 0.16, 0.16, 1000.0, True, False)
    anchor.SetName("fixed tower anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(ANCHOR_X, 1.0, z))
    anchor.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(anchor)
    return anchor


def make_tower(system, name, z, tint):
    tower = chrono.ChBodyEasyBox(0.45, 1.55, 0.42, 1000.0, True, False)
    tower.SetName(name)
    tower.SetMass(TOWER_MASS)
    tower.SetInertiaXX(vec(1.2, 1.2, 1.2))
    tower.SetPos(vec(INITIAL_OFFSET, 1.0, z))
    tower.GetVisualShape(0).SetColor(tint)
    system.AddBody(tower)
    return tower


def connect_to_anchor(system, name, body, anchor, tint):
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body, anchor, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(REST_TO_ANCHOR)
    spring.SetSpringCoefficient(TOWER_K)
    spring.SetDampingCoefficient(TOWER_C)
    system.AddLink(spring)
    visual = chrono.ChVisualShapeSpring(0.035, 80, 10)
    visual.SetColor(tint)
    spring.AddVisualShape(visual)
    return spring


def add_tmd(system, tower, z):
    absorber = chrono.ChBodyEasyBox(0.28, 0.28, 0.34, 1000.0, True, False)
    absorber.SetName("yellow tuned mass absorber")
    absorber.SetMass(ABSORBER_MASS)
    absorber.SetInertiaXX(vec(0.1, 0.1, 0.1))
    absorber.SetPos(vec(INITIAL_OFFSET, 2.0, z))
    absorber.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.05))
    system.AddBody(absorber)

    spring = chrono.ChLinkTSDA()
    spring.SetName("absorber-to-tower tuned spring")
    spring.Initialize(absorber, tower, True, vec(0, 0, 0), vec(-0.40, 1.0, 0))
    spring.SetRestLength(0.40)
    spring.SetSpringCoefficient(TMD_K)
    spring.SetDampingCoefficient(TMD_C)
    system.AddLink(spring)
    visual = chrono.ChVisualShapeSpring(0.025, 70, 8)
    visual.SetColor(color(0.95, 0.72, 0.05))
    spring.AddVisualShape(visual)
    return absorber, spring


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    plain_z = -1.35
    tmd_z = 1.35
    plain_anchor = make_anchor(system, plain_z)
    tmd_anchor = make_anchor(system, tmd_z)

    plain = make_tower(system, "plain tower without damper", plain_z, color(0.85, 0.12, 0.08))
    with_tmd = make_tower(system, "tower with tuned mass damper", tmd_z, color(0.08, 0.32, 0.85))
    absorber, tmd_spring = add_tmd(system, with_tmd, tmd_z)

    plain_spring = connect_to_anchor(system, "plain tower anchor spring", plain, plain_anchor, color(0.85, 0.12, 0.08))
    tmd_anchor_spring = connect_to_anchor(system, "tmd tower anchor spring", with_tmd, tmd_anchor, color(0.08, 0.32, 0.85))

    floor = chrono.ChBodyEasyBox(4.3, 0.05, 3.5, 1000.0, True, False)
    floor.SetName("tuned mass damper floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0, 0.15, 0))
    floor.GetVisualShape(0).SetColor(color(0.30, 0.34, 0.36))
    system.AddBody(floor)

    return system, {
        "plain": plain,
        "with_tmd": with_tmd,
        "absorber": absorber,
        "plain_spring": plain_spring,
        "tmd_anchor_spring": tmd_anchor_spring,
        "tmd_spring": tmd_spring,
        "plain_z": plain_z,
        "tmd_z": tmd_z,
    }


def run_no_vis(duration, step):
    system, items = build_system()
    plain_peak = 0.0
    tmd_peak = 0.0
    absorber_peak = 0.0
    while system.GetChTime() < duration - 1e-14:
        plain_peak = max(plain_peak, abs(items["plain"].GetPos().x))
        tmd_peak = max(tmd_peak, abs(items["with_tmd"].GetPos().x))
        absorber_peak = max(absorber_peak, abs(items["absorber"].GetPos().x))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    plain_peak = max(plain_peak, abs(items["plain"].GetPos().x))
    tmd_peak = max(tmd_peak, abs(items["with_tmd"].GetPos().x))
    absorber_peak = max(absorber_peak, abs(items["absorber"].GetPos().x))
    print(
        f"t={system.GetChTime():.4f} plain_x={items['plain'].GetPos().x:+.6f} "
        f"tmd_tower_x={items['with_tmd'].GetPos().x:+.6f} absorber_x={items['absorber'].GetPos().x:+.6f} "
        f"peak=({plain_peak:.6f},{tmd_peak:.6f},{absorber_peak:.6f}) "
        f"anchor_forces=({items['plain_spring'].GetForce():+.6f},{items['tmd_anchor_spring'].GetForce():+.6f}) "
        f"tmd_force={items['tmd_spring'].GetForce():+.6f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono tuned mass damper comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(4.0, 3.0, 6.5))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "no damper", vec(-1.3, 2.05, items["plain_z"]), color(0.85, 0.12, 0.08))
        chronoirr.drawLabel3D(vis, "with tuned mass damper", vec(-1.7, 2.35, items["tmd_z"]), color(0.08, 0.32, 0.85))
        chronoirr.drawLabel3D(vis, "yellow mass moves out of phase", items["absorber"].GetPos() + vec(-0.8, 0.35, 0), color(0.08, 0.08, 0.08))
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

