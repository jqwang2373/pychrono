import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

MASS_CENTER = 1.0e25
MASS_SATELLITE = 1.0e3
RADIUS = 1.0e5
G = 6.6743e-11
V_INIT = math.sqrt(G * MASS_CENTER / RADIUS)
T_QUARTER = 0.5 * math.pi * RADIUS / V_INIT
STEP = T_QUARTER / 5000.0
VIS_SCALE = 1.0 / RADIUS


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def acceleration(pos):
    r = max(pos.Length(), 1.0e-12)
    scale = -G * MASS_CENTER / (r**3)
    return chrono.ChVector3d(scale * pos.x, scale * pos.y, scale * pos.z)


def scaled(pos):
    return chrono.ChVector3d(pos.x * VIS_SCALE, pos.y * VIS_SCALE, pos.z * VIS_SCALE)


def make_orbit_guide():
    guide = chrono.ChBody()
    guide.SetName("scaled circular orbit guide")
    guide.SetFixed(True)
    guide.EnableCollision(False)
    line = chrono.ChLinePoly(160)
    for i in range(160):
        theta = 2.0 * math.pi * i / 159.0
        line.SetPoint(i, chrono.ChVector3d(math.cos(theta), math.sin(theta), 0.0))
    shape = chrono.ChVisualShapeLine()
    shape.SetLineGeometry(line)
    shape.SetColor(color(0.25, 0.25, 0.25))
    shape.SetThickness(2)
    guide.AddVisualShape(shape)
    return guide


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0.0, 0.0, 0.0))

    center = chrono.ChBodyEasySphere(0.08, 1000.0, True, False)
    center.SetName("fixed massive center visual")
    center.SetFixed(True)
    center.SetMass(MASS_CENTER)
    center.SetPos(chrono.ChVector3d(0.0, 0.0, 0.0))
    center.GetVisualShape(0).SetColor(color(0.95, 0.65, 0.08))
    system.Add(center)

    satellite = chrono.ChBodyEasySphere(0.035, 1000.0, True, False)
    satellite.SetName("scaled satellite visual")
    satellite.SetMass(MASS_SATELLITE)
    satellite.SetPos(scaled(chrono.ChVector3d(RADIUS, 0.0, 0.0)))
    satellite.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.90))
    system.Add(satellite)

    guide = make_orbit_guide()
    system.Add(guide)
    system.DoAssembly(0)

    state = {
        "pos": chrono.ChVector3d(RADIUS, 0.0, 0.0),
        "vel": chrono.ChVector3d(0.0, V_INIT, 0.0),
    }
    return system, {"center": center, "satellite": satellite, "guide": guide, "state": state}


def step_orbit(state, dt):
    pos = state["pos"]
    vel = state["vel"]
    acc = acceleration(pos)
    vel = chrono.ChVector3d(vel.x + acc.x * dt, vel.y + acc.y * dt, vel.z + acc.z * dt)
    pos = chrono.ChVector3d(pos.x + vel.x * dt, pos.y + vel.y * dt, pos.z + vel.z * dt)
    state["pos"] = pos
    state["vel"] = vel


def specific_energy(state):
    pos = state["pos"]
    vel = state["vel"]
    return 0.5 * vel.Length2() - G * MASS_CENTER / pos.Length()


def simulate(duration, step):
    system, items = build_system()
    state = items["state"]
    initial_energy = specific_energy(state)
    min_radius = state["pos"].Length()
    max_radius = min_radius
    while system.GetChTime() < duration - 1.0e-14:
        dt = min(step, duration - system.GetChTime())
        step_orbit(state, dt)
        radius = state["pos"].Length()
        min_radius = min(min_radius, radius)
        max_radius = max(max_radius, radius)
        items["satellite"].SetPos(scaled(state["pos"]))
        system.SetChTime(system.GetChTime() + dt)
    stats = {"initial_energy": initial_energy, "min_radius": min_radius, "max_radius": max_radius}
    return system, items, stats


def print_state(system, items, stats):
    state = items["state"]
    pos = state["pos"]
    vel = state["vel"]
    radius = pos.Length()
    energy = specific_energy(state)
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.3f},{pos.y:+.3f},{pos.z:+.3f}) "
        f"vel=({vel.x:+.6f},{vel.y:+.6f},{vel.z:+.6f}) radius={radius:+.3f} "
        f"radius_error={radius - RADIUS:+.3e} y_over_R={pos.y / RADIUS:+.8f} "
        f"energy_drift={energy - stats['initial_energy']:+.3e} "
        f"radius_range=({stats['min_radius']:+.3f},{stats['max_radius']:+.3f}) "
        f"G={G:.4e} M={MASS_CENTER:.3e} m={MASS_SATELLITE:.3e} v_init={V_INIT:+.6f} "
        f"vis_scale={VIS_SCALE:.3e} bodies={system.GetNumBodies()} visual_bodies=3 "
        f"all_bodies_visible=True integrator=semi_implicit_euler"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    state = items["state"]
    initial_energy = specific_energy(state)
    min_radius = state["pos"].Length()
    max_radius = min_radius
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Newtonian gravity orbit")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.4, 1.8, 1.4), chrono.ChVector3d(0.25, 0.25, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        dt = min(step, duration - system.GetChTime())
        step_orbit(state, dt)
        radius = state["pos"].Length()
        min_radius = min(min_radius, radius)
        max_radius = max(max_radius, radius)
        items["satellite"].SetPos(scaled(state["pos"]))
        system.SetChTime(system.GetChTime() + dt)

    print_state(system, items, {"initial_energy": initial_energy, "min_radius": min_radius, "max_radius": max_radius})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
