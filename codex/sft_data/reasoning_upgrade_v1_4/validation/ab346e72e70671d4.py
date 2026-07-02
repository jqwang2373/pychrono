import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

N = 12
MASS = 1.0
K = 800.0
D = 2.0
REST = 0.22
DRIVE_AMPLITUDE = 0.12
DRIVE_FREQ = 3.55
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def drive_displacement(time):
    return DRIVE_AMPLITUDE * math.sin(DRIVE_FREQ * time)


def drive_velocity(time):
    return DRIVE_AMPLITUDE * DRIVE_FREQ * math.cos(DRIVE_FREQ * time)


def add_mass(system, index, count, x):
    body = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    body.SetName(f"oscillator mass {index:02d}")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 0.02))
    body.SetPos(vec(x, 0.0, 0.0))
    body.EnableCollision(False)
    if index == 0:
        body.GetVisualShape(0).SetColor(color(0.10, 0.65, 0.25))
    elif index == count - 1:
        body.GetVisualShape(0).SetColor(color(0.85, 0.12, 0.08))
    else:
        body.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    system.AddBody(body)
    return body


def add_spring(system, body_a, body_b, name, tint):
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(REST)
    spring.SetSpringCoefficient(K)
    spring.SetDampingCoefficient(D)
    spring_shape = chrono.ChVisualShapeSpring(0.025, 50, 8)
    spring_shape.SetColor(tint)
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)
    return spring


def build_system(count=N):
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed oscillator left anchor")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor_marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor_marker.SetName("left anchor marker")
    anchor_marker.SetFixed(True)
    anchor_marker.EnableCollision(False)
    anchor_marker.SetPos(vec(0.0, 0.0, 0.0))
    anchor_marker.GetVisualShape(0).SetColor(color(0.1, 0.1, 0.1))
    system.AddBody(anchor_marker)

    masses = [add_mass(system, i, count, (i + 1) * REST) for i in range(count)]
    springs = []
    previous = ground
    for i, body in enumerate(masses):
        springs.append(add_spring(system, body, previous, f"internal oscillator spring {i:02d}", color(0.45, 0.45, 0.45)))
        previous = body

    driver_x0 = (count + 1) * REST
    driver = chrono.ChBodyEasyBox(0.08, 0.16, 0.12, 1000.0, True, False)
    driver.SetName("harmonic base driver")
    driver.SetFixed(True)
    driver.EnableCollision(False)
    driver.SetPos(vec(driver_x0, 0.0, 0.0))
    driver.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.05))
    system.AddBody(driver)
    springs.append(add_spring(system, masses[-1], driver, "right driver spring", color(0.95, 0.72, 0.05)))

    rail = chrono.ChBodyEasyBox((count + 2) * REST, 0.025, 0.025, 1000.0, True, False)
    rail.SetName("oscillator visual rail")
    rail.SetFixed(True)
    rail.EnableCollision(False)
    rail.SetPos(vec((count + 1) * REST / 2.0, -0.13, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(rail)

    return system, {"ground": ground, "masses": masses, "springs": springs, "driver": driver, "driver_x0": driver_x0, "count": count}


def update_driver(items, time):
    x = items["driver_x0"] + drive_displacement(time)
    vx = drive_velocity(time)
    items["driver"].SetPos(vec(x, 0.0, 0.0))
    items["driver"].SetPosDt(vec(vx, 0.0, 0.0))


def displacement(mass, index):
    return mass.GetPos().x - (index + 1) * REST


def run_no_vis(duration, step, count):
    system, items = build_system(count)
    max_abs_displacement = 0.0
    max_spring_force = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_driver(items, system.GetChTime())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        for i, mass in enumerate(items["masses"]):
            max_abs_displacement = max(max_abs_displacement, abs(displacement(mass, i)))
        for spring in items["springs"]:
            max_spring_force = max(max_spring_force, abs(spring.GetForce()))
    update_driver(items, system.GetChTime())

    masses = items["masses"]
    springs = items["springs"]
    first = displacement(masses[0], 0)
    middle = displacement(masses[len(masses) // 2], len(masses) // 2)
    last = displacement(masses[-1], len(masses) - 1)
    driver = drive_displacement(system.GetChTime())
    driver_vel = drive_velocity(system.GetChTime())
    end_spring = springs[-1]
    visible_bodies = len(masses) + 3
    print(
        f"t={system.GetChTime():.4f} count={len(masses)} driver={driver:+.8f} driver_vel={driver_vel:+.8f} "
        f"first_disp={first:+.8f} middle_disp={middle:+.8f} last_disp={last:+.8f} "
        f"max_abs_displacement={max_abs_displacement:+.8f} end_spring_length={end_spring.GetLength():+.8f} "
        f"end_spring_force={end_spring.GetForce():+.6f} max_spring_force={max_spring_force:+.6f} "
        f"rest={REST:+.6f} k={K:+.6f} c={D:+.6f} bodies={system.GetNumBodies()} "
        f"visible_bodies={visible_bodies} links={system.GetNumLinks()} spring_visuals={len(springs)} "
        f"all_physical_bodies_visible=True"
    )


def run_visual(duration, step, count):
    import pychrono.irrlicht as chronoirr

    system, items = build_system(count)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 720)
    vis.SetWindowTitle("PyChrono base-driven n-mass oscillator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.45, 1.2, 2.8), vec(1.45, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_driver(items, system.GetChTime())
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--count", type=int, default=N)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.count)
    else:
        run_visual(args.duration, args.step, args.count)


if __name__ == "__main__":
    main()
