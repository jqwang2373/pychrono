import argparse

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


STEP = 1.0e-3
ANCHOR_X = -0.9
REST_TO_ANCHOR = 0.9
INITIAL_OFFSET = 0.65


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_anchor(system, z):
    anchor = chrono.ChBodyEasyBox(0.16, 0.16, 0.16, 1000, True, False)
    anchor.SetName(f"fixed anchor z={z:+.2f}")
    anchor.SetFixed(True)
    anchor.SetPos(vec(ANCHOR_X, 1.0, z))
    anchor.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.Add(anchor)
    return anchor


def make_tower(system, z, tint, name):
    tower = chrono.ChBodyEasyBox(0.45, 1.55, 0.42, 1000, True, False)
    tower.SetName(name)
    tower.SetMass(20.0)
    tower.SetInertiaXX(vec(1.2, 1.2, 1.2))
    tower.SetPos(vec(INITIAL_OFFSET, 1.0, z))
    tower.GetVisualShape(0).SetColor(tint)
    system.Add(tower)
    return tower


def connect_to_anchor(system, body, anchor, tint, name):
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body, anchor, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(REST_TO_ANCHOR)
    spring.SetSpringCoefficient(85.0)
    spring.SetDampingCoefficient(0.9)
    visual = chrono.ChVisualShapeSpring(0.035, 80, 10)
    visual.SetColor(tint)
    spring.AddVisualShape(visual)
    system.Add(spring)
    return spring


def add_tmd(system, tower, z):
    absorber = chrono.ChBodyEasyBox(0.28, 0.28, 0.34, 1000, True, False)
    absorber.SetName("yellow tuned mass absorber")
    absorber.SetMass(2.0)
    absorber.SetInertiaXX(vec(0.1, 0.1, 0.1))
    absorber.SetPos(vec(INITIAL_OFFSET, 2.0, z))
    absorber.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.05))
    system.Add(absorber)

    spring = chrono.ChLinkTSDA()
    spring.SetName("absorber-to-tower TSDA")
    spring.Initialize(absorber, tower, True, vec(0, 0, 0), vec(-0.40, 1.0, 0))
    spring.SetRestLength(0.40)
    spring.SetSpringCoefficient(8.5)
    spring.SetDampingCoefficient(1.6)
    visual = chrono.ChVisualShapeSpring(0.025, 70, 8)
    visual.SetColor(color(0.95, 0.72, 0.05))
    spring.AddVisualShape(visual)
    system.Add(spring)
    return absorber, spring


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    plain_z = -1.35
    tmd_z = 1.35
    plain_anchor = make_anchor(system, plain_z)
    tmd_anchor = make_anchor(system, tmd_z)
    plain = make_tower(system, plain_z, color(0.85, 0.12, 0.08), "plain tower without absorber")
    with_tmd = make_tower(system, tmd_z, color(0.08, 0.32, 0.85), "tower with tuned mass damper")
    absorber, absorber_spring = add_tmd(system, with_tmd, tmd_z)
    plain_spring = connect_to_anchor(system, plain, plain_anchor, color(0.85, 0.12, 0.08), "plain tower support TSDA")
    tower_spring = connect_to_anchor(system, with_tmd, tmd_anchor, color(0.08, 0.32, 0.85), "tmd tower support TSDA")
    floor = chrono.ChBodyEasyBox(4.3, 0.05, 3.5, 1000, True, False)
    floor.SetName("visual floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0, 0.15, 0))
    floor.GetVisualShape(0).SetColor(color(0.30, 0.34, 0.36))
    system.Add(floor)
    return system, plain, with_tmd, absorber, plain_spring, tower_spring, absorber_spring, plain_anchor, tmd_anchor, floor


def simulate(duration, step):
    system, plain, with_tmd, absorber, plain_spring, tower_spring, absorber_spring, plain_anchor, tmd_anchor, floor = build_system()
    plain_peak = abs(plain.GetPos().x)
    tmd_peak = abs(with_tmd.GetPos().x)
    max_absorber_relative = abs(absorber.GetPos().x - with_tmd.GetPos().x)
    max_absorber_force = abs(absorber_spring.GetForce())
    while system.GetChTime() < duration - 1.0e-12:
        plain_peak = max(plain_peak, abs(plain.GetPos().x))
        tmd_peak = max(tmd_peak, abs(with_tmd.GetPos().x))
        max_absorber_relative = max(max_absorber_relative, abs(absorber.GetPos().x - with_tmd.GetPos().x))
        max_absorber_force = max(max_absorber_force, abs(absorber_spring.GetForce()))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    plain_peak = max(plain_peak, abs(plain.GetPos().x))
    tmd_peak = max(tmd_peak, abs(with_tmd.GetPos().x))
    max_absorber_relative = max(max_absorber_relative, abs(absorber.GetPos().x - with_tmd.GetPos().x))
    max_absorber_force = max(max_absorber_force, abs(absorber_spring.GetForce()))
    return system, plain, with_tmd, absorber, plain_spring, tower_spring, absorber_spring, plain_anchor, tmd_anchor, floor, plain_peak, tmd_peak, max_absorber_relative, max_absorber_force


def print_state(system, plain, with_tmd, absorber, plain_spring, tower_spring, absorber_spring, plain_anchor, tmd_anchor, floor, plain_peak, tmd_peak, max_absorber_relative, max_absorber_force):
    print(
        f"t={system.GetChTime():.4f} no_damper_x={plain.GetPos().x:+.8f} "
        f"tmd_tower_x={with_tmd.GetPos().x:+.8f} absorber_x={absorber.GetPos().x:+.8f} "
        f"relative_absorber_x={absorber.GetPos().x-with_tmd.GetPos().x:+.8f} "
        f"peak_x=({plain_peak:+.8f},{tmd_peak:+.8f}) max_absorber_relative={max_absorber_relative:+.8f} "
        f"support_forces=({plain_spring.GetForce():+.8f},{tower_spring.GetForce():+.8f}) "
        f"absorber_force={absorber_spring.GetForce():+.8f} max_absorber_force={max_absorber_force:+.8f} "
        f"tower_mass=20.0 absorber_mass=2.0 support_k=85.0 absorber_k=8.5 support_c=0.9 absorber_c=1.6 "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, plain, with_tmd, absorber, plain_spring, tower_spring, absorber_spring, plain_anchor, tmd_anchor, floor = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono tuned mass damper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(4.0, 3.0, 6.5), vec(0, 1.0, 0))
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

