import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


AMP = 0.35
FREQ = 1.15
OMEGA = 2.0 * math.pi * FREQ
ANCHOR_LENGTH = 0.75
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add_visual_box(body, size, local_pos, tint):
    shape = chrono.ChVisualShapeBox(size[0], size[1], size[2])
    shape.SetColor(tint)
    body.AddVisualShape(shape, chrono.ChFramed(local_pos))
    return shape


def make_shaking_base(system, z, tint):
    base = chrono.ChBody()
    base.SetName(f"shaking base z={z:+.1f}")
    base.SetFixed(True)
    base.EnableCollision(False)
    add_visual_box(base, (2.0, 0.12, 0.42), vec(0, 0, 0), tint)
    add_visual_box(base, (0.10, 1.10, 0.10), vec(-ANCHOR_LENGTH, 0.55, 0), tint)
    base.SetPos(vec(0, 0, z))
    system.Add(base)
    return base


def make_structure(system, z, tint, name):
    body = chrono.ChBodyEasyBox(0.55, 1.55, 0.42, 1000, True, False)
    body.SetName(name)
    body.SetMass(10.0)
    body.SetInertiaXX(vec(1.0, 1.0, 1.0))
    body.SetPos(vec(0, 1.0, z))
    body.GetVisualShape(0).SetColor(tint)
    system.Add(body)
    return body


def connect_isolator(system, structure, base, stiffness, damping, tint, name):
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(structure, base, True, vec(0, 0, 0), vec(-ANCHOR_LENGTH, 1.0, 0))
    spring.SetRestLength(ANCHOR_LENGTH)
    spring.SetSpringCoefficient(stiffness)
    spring.SetDampingCoefficient(damping)
    spring_visual = chrono.ChVisualShapeSpring(0.035, 80, 12)
    spring_visual.SetColor(tint)
    spring.AddVisualShape(spring_visual)
    system.Add(spring)
    return spring


def update_base_motion(base, time, z):
    x = AMP * math.sin(OMEGA * time)
    v = AMP * OMEGA * math.cos(OMEGA * time)
    base.SetPos(vec(x, 0, z))
    base.SetPosDt(vec(v, 0, 0))
    return x, v


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    stiff_z = -1.2
    isolated_z = 1.2
    stiff_base = make_shaking_base(system, stiff_z, color(0.45, 0.45, 0.45))
    isolated_base = make_shaking_base(system, isolated_z, color(0.45, 0.45, 0.45))
    stiff = make_structure(system, stiff_z, color(0.85, 0.12, 0.08), "stiff structure")
    isolated = make_structure(system, isolated_z, color(0.08, 0.32, 0.85), "isolated structure")
    stiff_spring = connect_isolator(system, stiff, stiff_base, 700.0, 7.0, color(0.85, 0.12, 0.08), "stiff isolator spring")
    isolated_spring = connect_isolator(system, isolated, isolated_base, 75.0, 18.0, color(0.08, 0.32, 0.85), "soft damped isolator spring")
    floor = chrono.ChBodyEasyBox(4.6, 0.05, 3.4, 1000, True, False)
    floor.SetName("visual floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0, -0.09, 0))
    floor.GetVisualShape(0).SetColor(color(0.30, 0.34, 0.36))
    system.Add(floor)
    return system, stiff_base, isolated_base, stiff, isolated, stiff_spring, isolated_spring, floor, stiff_z, isolated_z


def simulate(duration, step):
    system, stiff_base, isolated_base, stiff, isolated, stiff_spring, isolated_spring, floor, stiff_z, isolated_z = build_system()
    max_stiff_drift = 0.0
    max_isolated_drift = 0.0
    max_stiff_force = 0.0
    max_isolated_force = 0.0
    base_x = 0.0
    base_v = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        base_x, base_v = update_base_motion(stiff_base, system.GetChTime(), stiff_z)
        update_base_motion(isolated_base, system.GetChTime(), isolated_z)
        max_stiff_drift = max(max_stiff_drift, abs(stiff.GetPos().x - base_x))
        max_isolated_drift = max(max_isolated_drift, abs(isolated.GetPos().x - base_x))
        max_stiff_force = max(max_stiff_force, abs(stiff_spring.GetForce()))
        max_isolated_force = max(max_isolated_force, abs(isolated_spring.GetForce()))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    base_x, base_v = update_base_motion(stiff_base, system.GetChTime(), stiff_z)
    update_base_motion(isolated_base, system.GetChTime(), isolated_z)
    max_stiff_drift = max(max_stiff_drift, abs(stiff.GetPos().x - base_x))
    max_isolated_drift = max(max_isolated_drift, abs(isolated.GetPos().x - base_x))
    max_stiff_force = max(max_stiff_force, abs(stiff_spring.GetForce()))
    max_isolated_force = max(max_isolated_force, abs(isolated_spring.GetForce()))
    return system, stiff_base, isolated_base, stiff, isolated, stiff_spring, isolated_spring, floor, base_x, base_v, max_stiff_drift, max_isolated_drift, max_stiff_force, max_isolated_force


def print_state(system, stiff_base, isolated_base, stiff, isolated, stiff_spring, isolated_spring, floor, base_x, base_v, max_stiff_drift, max_isolated_drift, max_stiff_force, max_isolated_force):
    stiff_drift = stiff.GetPos().x - base_x
    isolated_drift = isolated.GetPos().x - base_x
    print(
        f"t={system.GetChTime():.4f} base_x={base_x:+.8f} base_v={base_v:+.8f} "
        f"stiff_x={stiff.GetPos().x:+.8f} isolated_x={isolated.GetPos().x:+.8f} "
        f"stiff_drift={stiff_drift:+.8f} isolated_drift={isolated_drift:+.8f} "
        f"peak_drifts=({max_stiff_drift:+.8f},{max_isolated_drift:+.8f}) "
        f"spring_forces=({stiff_spring.GetForce():+.8f},{isolated_spring.GetForce():+.8f}) "
        f"max_forces=({max_stiff_force:+.8f},{max_isolated_force:+.8f}) "
        f"input_amp={AMP:.3f} freq={FREQ:.3f} k=({700.0:.1f},{75.0:.1f}) c=({7.0:.1f},{18.0:.1f}) "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, stiff_base, isolated_base, stiff, isolated, stiff_spring, isolated_spring, floor, stiff_z, isolated_z = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono seismic isolation comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(4.0, 3.0, 6.5), vec(0, 0.7, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_base_motion(stiff_base, system.GetChTime(), stiff_z)
        update_base_motion(isolated_base, system.GetChTime(), isolated_z)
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

