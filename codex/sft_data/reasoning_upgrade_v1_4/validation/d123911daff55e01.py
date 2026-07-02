import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

AMP = 0.35
FREQ = 1.15
OMEGA = 2.0 * math.pi * FREQ
ANCHOR_LENGTH = 0.75
STEP = 1.0e-3
STRUCTURE_MASS = 10.0
STIFF_K = 700.0
STIFF_C = 7.0
ISOLATED_K = 75.0
ISOLATED_C = 18.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add_visual_box(body, size, local_pos, tint):
    shape = chrono.ChVisualShapeBox(size[0], size[1], size[2])
    shape.SetColor(tint)
    body.AddVisualShape(shape, chrono.ChFramed(local_pos))
    return shape


def make_shaking_base(system, name, z):
    base = chrono.ChBody()
    base.SetName(name)
    base.SetFixed(True)
    base.EnableCollision(False)
    add_visual_box(base, (2.0, 0.12, 0.42), vec(0, 0, 0), color(0.45, 0.45, 0.45))
    add_visual_box(base, (0.10, 1.10, 0.10), vec(-ANCHOR_LENGTH, 0.55, 0), color(0.45, 0.45, 0.45))
    base.SetPos(vec(0, 0, z))
    system.AddBody(base)
    return base


def make_structure(system, name, z, tint):
    body = chrono.ChBodyEasyBox(0.55, 1.55, 0.42, 1000.0, True, False)
    body.SetName(name)
    body.SetMass(STRUCTURE_MASS)
    body.SetInertiaXX(vec(1.0, 1.0, 1.0))
    body.SetPos(vec(0, 1.0, z))
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def connect_isolator(system, name, structure, base, stiffness, damping, tint):
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(structure, base, True, vec(0, 0, 0), vec(-ANCHOR_LENGTH, 1.0, 0))
    spring.SetRestLength(ANCHOR_LENGTH)
    spring.SetSpringCoefficient(stiffness)
    spring.SetDampingCoefficient(damping)
    system.AddLink(spring)
    visual = chrono.ChVisualShapeSpring(0.035, 80, 12)
    visual.SetColor(tint)
    spring.AddVisualShape(visual)
    return spring


def base_motion(time):
    return AMP * math.sin(OMEGA * time), AMP * OMEGA * math.cos(OMEGA * time)


def update_base_motion(base, time, z):
    x, vx = base_motion(time)
    base.SetPos(vec(x, 0, z))
    base.SetPosDt(vec(vx, 0, 0))
    return x, vx


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    stiff_z = -1.2
    isolated_z = 1.2
    stiff_base = make_shaking_base(system, "stiff shaking base", stiff_z)
    isolated_base = make_shaking_base(system, "isolated shaking base", isolated_z)

    stiff = make_structure(system, "stiff structure", stiff_z, color(0.85, 0.12, 0.08))
    isolated = make_structure(system, "isolated structure", isolated_z, color(0.08, 0.32, 0.85))

    stiff_spring = connect_isolator(system, "stiff structure spring", stiff, stiff_base, STIFF_K, STIFF_C, color(0.85, 0.12, 0.08))
    isolated_spring = connect_isolator(system, "soft isolation spring", isolated, isolated_base, ISOLATED_K, ISOLATED_C, color(0.08, 0.32, 0.85))

    floor = chrono.ChBodyEasyBox(4.6, 0.05, 3.4, 1000.0, True, False)
    floor.SetName("seismic isolation floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0, -0.09, 0))
    floor.GetVisualShape(0).SetColor(color(0.30, 0.34, 0.36))
    system.AddBody(floor)

    items = {
        "stiff_z": stiff_z,
        "isolated_z": isolated_z,
        "stiff_base": stiff_base,
        "isolated_base": isolated_base,
        "stiff": stiff,
        "isolated": isolated,
        "stiff_spring": stiff_spring,
        "isolated_spring": isolated_spring,
    }
    update_base_motion(stiff_base, 0.0, stiff_z)
    update_base_motion(isolated_base, 0.0, isolated_z)
    return system, items


def run_no_vis(duration, step):
    system, items = build_system()
    max_stiff_drift = 0.0
    max_isolated_drift = 0.0
    while system.GetChTime() < duration - 1e-14:
        t = system.GetChTime()
        base_x, base_v = update_base_motion(items["stiff_base"], t, items["stiff_z"])
        update_base_motion(items["isolated_base"], t, items["isolated_z"])
        stiff_drift = items["stiff"].GetPos().x - base_x
        isolated_drift = items["isolated"].GetPos().x - base_x
        max_stiff_drift = max(max_stiff_drift, abs(stiff_drift))
        max_isolated_drift = max(max_isolated_drift, abs(isolated_drift))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    t = system.GetChTime()
    base_x, base_v = update_base_motion(items["stiff_base"], t, items["stiff_z"])
    update_base_motion(items["isolated_base"], t, items["isolated_z"])
    stiff_drift = items["stiff"].GetPos().x - base_x
    isolated_drift = items["isolated"].GetPos().x - base_x
    max_stiff_drift = max(max_stiff_drift, abs(stiff_drift))
    max_isolated_drift = max(max_isolated_drift, abs(isolated_drift))
    print(
        f"t={t:.4f} base=({base_x:+.6f},{base_v:+.6f}) "
        f"stiff_drift={stiff_drift:+.6f} isolated_drift={isolated_drift:+.6f} "
        f"peak_drift=({max_stiff_drift:.6f},{max_isolated_drift:.6f}) "
        f"spring_lengths=({items['stiff_spring'].GetLength():.6f},{items['isolated_spring'].GetLength():.6f}) "
        f"spring_forces=({items['stiff_spring'].GetForce():+.6f},{items['isolated_spring'].GetForce():+.6f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono seismic isolation comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(4.0, 3.0, 6.5))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        t = system.GetChTime()
        base_x, _base_v = update_base_motion(items["stiff_base"], t, items["stiff_z"])
        update_base_motion(items["isolated_base"], t, items["isolated_z"])
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "stiff: high force transfer", vec(-1.6, 2.0, items["stiff_z"]), color(0.85, 0.12, 0.08))
        chronoirr.drawLabel3D(vis, "isolated: lower stiffness, higher damping", vec(-2.0, 2.0, items["isolated_z"]), color(0.08, 0.32, 0.85))
        chronoirr.drawLabel3D(vis, f"base input = {base_x:+.2f} m", vec(-2.0, 0.25, 0), color(0.05, 0.05, 0.05))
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

