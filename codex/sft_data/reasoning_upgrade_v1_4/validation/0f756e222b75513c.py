import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

L1 = 0.3
L2 = 0.6
L3 = 0.2
M1 = 0.36
M2 = 0.15
M3 = 0.1
M4 = 0.7
TORQUE_Z = 1.0
SPRING_K = 1000.0
SPRING_D = 0.0
WIDTH = 0.05
STEP = 5.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_link(name, length, mass, p0, p1, tint):
    midpoint = (p0 + p1) * 0.5
    theta = math.atan2(p1.y - p0.y, p1.x - p0.x)
    body = chrono.ChBodyEasyBox(length, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(name)
    body.SetMass(mass)
    body.SetInertiaXX(vec(mass * length * length / 12.0, mass * length * length / 12.0, mass * length * length / 12.0))
    body.SetPos(midpoint)
    body.SetRot(chrono.QuatFromAngleZ(theta))
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    return body


def initial_points():
    crank_angle = 0.5 * math.pi
    point_a = vec(0.0, 0.0, 0.0)
    point_b = vec(L1 * math.cos(crank_angle), L1 * math.sin(crank_angle), 0.0)
    point_c = vec(math.sqrt(max(L2 * L2 - point_b.y * point_b.y, 0.0)), 0.0, 0.0)
    point_d = vec(point_c.x + L3, 0.0, 0.0)
    return point_a, point_b, point_c, point_d


def add_pin(system, point):
    pin = chrono.ChBodyEasySphere(0.018, 1000.0, True, False)
    pin.SetName("joint marker")
    pin.SetFixed(True)
    pin.EnableCollision(False)
    pin.SetPos(point)
    pin.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(pin)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    point_a, point_b, point_c, point_d = initial_points()

    ground = chrono.ChBodyEasyBox(1.2, 0.035, 0.035, 1000.0, True, False)
    ground.SetName("slider-crank spring rail ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.SetPos(vec(0.42, -0.08, -0.04))
    ground.GetVisualShape(0).SetColor(color(0.48, 0.48, 0.48))
    system.AddBody(ground)

    crank = make_link("torque-driven crank", L1, M1, point_a, point_b, color(0.12, 0.42, 0.85))
    rod = make_link("connecting rod", L2, M2, point_b, point_c, color(0.86, 0.18, 0.12))
    system.AddBody(crank)
    system.AddBody(rod)

    slider = chrono.ChBodyEasyBox(0.07, 0.07, 0.07, 1000.0, True, False)
    slider.SetName("primary slider")
    slider.SetMass(M3)
    slider.SetInertiaXX(vec(0.001, 0.001, 0.001))
    slider.SetPos(point_c)
    slider.EnableCollision(False)
    slider.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.08))
    system.AddBody(slider)

    spring_mass = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    spring_mass.SetName("secondary prismatic spring mass")
    spring_mass.SetMass(M4)
    spring_mass.SetInertiaXX(vec(0.001, 0.001, 0.001))
    spring_mass.SetPos(point_d)
    spring_mass.EnableCollision(False)
    spring_mass.GetVisualShape(0).SetColor(color(0.30, 0.72, 0.30))
    system.AddBody(spring_mass)

    load_container = chrono.ChLoadContainer()
    system.Add(load_container)
    load_container.Add(chrono.ChLoadBodyTorque(crank, vec(0.0, 0.0, TORQUE_Z), False))

    ground_joint = chrono.ChLinkLockRevolute()
    ground_joint.Initialize(crank, ground, chrono.ChFramed(point_a))
    system.AddLink(ground_joint)

    crank_rod_joint = chrono.ChLinkLockRevolute()
    crank_rod_joint.Initialize(rod, crank, chrono.ChFramed(point_b))
    system.AddLink(crank_rod_joint)

    rod_slider_joint = chrono.ChLinkLockRevolute()
    rod_slider_joint.Initialize(slider, rod, chrono.ChFramed(point_c))
    system.AddLink(rod_slider_joint)

    slider_joint = chrono.ChLinkLockPrismatic()
    slider_joint.Initialize(slider, ground, chrono.ChFramed(point_c, chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider_joint)

    spring_mass_joint = chrono.ChLinkLockPrismatic()
    spring_mass_joint.Initialize(spring_mass, ground, chrono.ChFramed(point_d, chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(spring_mass_joint)

    spring = chrono.ChLinkTSDA()
    spring.SetName("slider-to-mass coil spring")
    spring.Initialize(slider, spring_mass, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(L3)
    spring.SetSpringCoefficient(SPRING_K)
    spring.SetDampingCoefficient(SPRING_D)
    shape = chrono.ChVisualShapeSpring(0.025, 90, 12)
    shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(shape)
    system.AddLink(spring)

    rail = chrono.ChBodyEasyBox(0.78, 0.012, 0.012, 1000.0, True, False)
    rail.SetName("slider guide rail visual")
    rail.SetFixed(True)
    rail.EnableCollision(False)
    rail.SetPos(vec(point_c.x + 0.18, -0.055, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.25, 0.25, 0.25))
    system.AddBody(rail)
    for point in (point_a, point_b, point_c, point_d):
        add_pin(system, point)

    return system, {"crank": crank, "rod": rod, "slider": slider, "spring_mass": spring_mass, "spring": spring, "points": (point_a, point_b, point_c, point_d)}


def run_no_vis(duration, step):
    system, items = build_system()
    max_extension = 0.0
    max_force = 0.0
    max_slider_drift = 0.0
    max_mass_drift = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        spring = items["spring"]
        slider = items["slider"]
        mass = items["spring_mass"]
        max_extension = max(max_extension, abs(spring.GetLength() - L3))
        max_force = max(max_force, abs(spring.GetForce()))
        max_slider_drift = max(max_slider_drift, math.sqrt(slider.GetPos().y**2 + slider.GetPos().z**2))
        max_mass_drift = max(max_mass_drift, math.sqrt(mass.GetPos().y**2 + mass.GetPos().z**2))

    slider = items["slider"]
    mass = items["spring_mass"]
    spring = items["spring"]
    analytic_force = -SPRING_K * (spring.GetLength() - L3) - SPRING_D * spring.GetVelocity()
    print(
        f"t={system.GetChTime():.4f} slider_x={slider.GetPos().x:+.8f} slider_vx={slider.GetPosDt().x:+.8f} "
        f"mass_x={mass.GetPos().x:+.8f} mass_vx={mass.GetPosDt().x:+.8f} spring_length={spring.GetLength():+.8f} "
        f"extension={spring.GetLength() - L3:+.8f} spring_velocity={spring.GetVelocity():+.8f} spring_force={spring.GetForce():+.6f} "
        f"analytic_force={analytic_force:+.6f} max_extension={max_extension:+.8f} max_force={max_force:+.6f} "
        f"max_slider_drift={max_slider_drift:+.3e} max_mass_drift={max_mass_drift:+.3e} torque_z={TORQUE_Z:+.6f} "
        f"k={SPRING_K:+.6f} c={SPRING_D:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono slider-crank with spring mass")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.45, 0.65, 1.55), vec(0.35, 0.05, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

