import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

G = 6.6743e-11
MASS_STAR = 1.0e20
MASS_SATELLITE = 1.0e3
ORBIT_RADII = [2.0e5, 4.0e5, 8.0e5, 1.0e6]
VIS_SCALE = 1.0e-6
DEFAULT_STEP = 100.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def scaled(position):
    return vec(position.x * VIS_SCALE, position.y * VIS_SCALE, position.z * VIS_SCALE)


def circular_position(radius, time):
    omega = math.sqrt(G * MASS_STAR / radius**3)
    return vec(radius * math.cos(omega * time), radius * math.sin(omega * time), 0)


def acceleration(position):
    radius = max(position.Length(), 1.0e-12)
    factor = -G * MASS_STAR / radius**3
    return vec(factor * position.x, factor * position.y, factor * position.z)


def rk4_step(position, velocity, dt):
    def rhs(pos, vel):
        return vel, acceleration(pos)

    k1_p, k1_v = rhs(position, velocity)
    k2_p, k2_v = rhs(
        vec(position.x + 0.5 * dt * k1_p.x, position.y + 0.5 * dt * k1_p.y, position.z + 0.5 * dt * k1_p.z),
        vec(velocity.x + 0.5 * dt * k1_v.x, velocity.y + 0.5 * dt * k1_v.y, velocity.z + 0.5 * dt * k1_v.z),
    )
    k3_p, k3_v = rhs(
        vec(position.x + 0.5 * dt * k2_p.x, position.y + 0.5 * dt * k2_p.y, position.z + 0.5 * dt * k2_p.z),
        vec(velocity.x + 0.5 * dt * k2_v.x, velocity.y + 0.5 * dt * k2_v.y, velocity.z + 0.5 * dt * k2_v.z),
    )
    k4_p, k4_v = rhs(
        vec(position.x + dt * k3_p.x, position.y + dt * k3_p.y, position.z + dt * k3_p.z),
        vec(velocity.x + dt * k3_v.x, velocity.y + dt * k3_v.y, velocity.z + dt * k3_v.z),
    )
    return (
        vec(
            position.x + dt * (k1_p.x + 2.0 * k2_p.x + 2.0 * k3_p.x + k4_p.x) / 6.0,
            position.y + dt * (k1_p.y + 2.0 * k2_p.y + 2.0 * k3_p.y + k4_p.y) / 6.0,
            position.z + dt * (k1_p.z + 2.0 * k2_p.z + 2.0 * k3_p.z + k4_p.z) / 6.0,
        ),
        vec(
            velocity.x + dt * (k1_v.x + 2.0 * k2_v.x + 2.0 * k3_v.x + k4_v.x) / 6.0,
            velocity.y + dt * (k1_v.y + 2.0 * k2_v.y + 2.0 * k3_v.y + k4_v.y) / 6.0,
            velocity.z + dt * (k1_v.z + 2.0 * k2_v.z + 2.0 * k3_v.z + k4_v.z) / 6.0,
        ),
    )


def orbit_line(radius):
    line = chrono.ChLinePoly(180)
    scaled_radius = radius * VIS_SCALE
    for i in range(180):
        angle = 2.0 * math.pi * i / 179.0
        line.SetPoint(i, vec(scaled_radius * math.cos(angle), scaled_radius * math.sin(angle), 0))
    return line


def initial_states():
    states = []
    for radius in ORBIT_RADII:
        speed = math.sqrt(G * MASS_STAR / radius)
        states.append({"pos": vec(radius, 0, 0), "vel": vec(0, speed, 0), "radius": radius})
    return states


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    star = chrono.ChBodyEasySphere(0.10, 1000.0, True, False)
    star.SetName("massive central body")
    star.SetFixed(True)
    star.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.95))
    system.AddBody(star)

    orbit_body = chrono.ChBody()
    orbit_body.SetName("orbit guide curves")
    orbit_body.SetFixed(True)
    orbit_body.EnableCollision(False)
    for radius in ORBIT_RADII:
        shape = chrono.ChVisualShapeLine()
        shape.SetLineGeometry(orbit_line(radius))
        shape.SetColor(color(0.25, 0.25, 0.25))
        orbit_body.AddVisualShape(shape)
    system.AddBody(orbit_body)

    satellite_colors = [
        color(0.95, 0.20, 0.20),
        color(0.10, 0.65, 0.25),
        color(0.95, 0.72, 0.05),
        color(0.70, 0.25, 0.95),
    ]
    satellites = []
    for i, radius in enumerate(ORBIT_RADII):
        satellite = chrono.ChBodyEasySphere(0.028 + 0.004 * i, 1000.0, True, False)
        satellite.SetName(f"satellite radius {radius:.0f}")
        satellite.SetFixed(True)
        satellite.SetPos(scaled(circular_position(radius, 0)))
        satellite.GetVisualShape(0).SetColor(satellite_colors[i])
        system.AddBody(satellite)
        satellites.append(satellite)
    return system, {"star": star, "satellites": satellites}


def update_visual_positions(items, time):
    for satellite, radius in zip(items["satellites"], ORBIT_RADII):
        satellite.SetPos(scaled(circular_position(radius, time)))
        satellite.UpdateVisualModel()


def simulate(duration, step):
    system, items = build_system()
    states = initial_states()
    while system.GetChTime() < duration - 1.0e-12:
        dt = min(step, duration - system.GetChTime())
        for state in states:
            state["pos"], state["vel"] = rk4_step(state["pos"], state["vel"], dt)
        system.SetChTime(system.GetChTime() + dt)
    update_visual_positions(items, system.GetChTime())
    return system, items, states


def energy(state):
    radius = state["pos"].Length()
    speed2 = state["vel"].x**2 + state["vel"].y**2 + state["vel"].z**2
    return 0.5 * speed2 - G * MASS_STAR / radius


def run_no_vis(duration, step):
    system, _items, states = simulate(duration, step)
    outer = states[-1]
    exact = circular_position(outer["radius"], system.GetChTime())
    error = math.sqrt(
        (outer["pos"].x - exact.x) ** 2
        + (outer["pos"].y - exact.y) ** 2
        + (outer["pos"].z - exact.z) ** 2
    )
    energies = [energy(state) for state in states]
    print(
        f"t={system.GetChTime():.1f} satellite_count={len(states)} "
        f"outer=({outer['pos'].x:+.3f},{outer['pos'].y:+.3f},{outer['pos'].z:+.3f}) "
        f"outer_exact=({exact.x:+.3f},{exact.y:+.3f},{exact.z:+.3f}) "
        f"exact_error={error:.6e} "
        f"energy_range=({min(energies):+.6e},{max(energies):+.6e})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Newtonian satellite connector-gravity system")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.4, 1.8, 1.4), vec(0.25, 0.25, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        t = system.GetChTime()
        update_visual_positions(items, t)
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "a=-G*M*r/|r|^3, four circular reference orbits", vec(-0.35, -0.55, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.SetChTime(t + step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0e6)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

