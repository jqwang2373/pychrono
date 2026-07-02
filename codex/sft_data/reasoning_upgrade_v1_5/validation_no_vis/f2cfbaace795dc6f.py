import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"

N = 12
MASS = 1.0
K = 800.0
D = 2.0
REST = 0.22
DRIVE_AMPLITUDE = 0.12
DRIVE_FREQ = 3.55
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def driver_state(t):
    x = (N + 1) * REST + DRIVE_AMPLITUDE * math.sin(DRIVE_FREQ * t)
    vx = DRIVE_AMPLITUDE * DRIVE_FREQ * math.cos(DRIVE_FREQ * t)
    return x, vx


def add_mass(system, x, tint):
    body = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 0.02))
    body.SetPos(vec(x, 0, 0))
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def make_spring(system, body_a, body_b, tint):
    spring = chrono.ChLinkTSDA()
    spring.Initialize(body_a, body_b, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(REST)
    spring.SetSpringCoefficient(K)
    spring.SetDampingCoefficient(D)
    shape = chrono.ChVisualShapeSpring(0.025, 50, 8)
    shape.SetColor(tint)
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor_marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor_marker.SetFixed(True)
    anchor_marker.SetPos(vec(0, 0, 0))
    anchor_marker.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor_marker)

    masses = []
    springs = []
    previous = ground
    for i in range(N):
        tint = color(0.12, 0.42, 0.85)
        if i == 0:
            tint = color(0.10, 0.65, 0.25)
        elif i == N - 1:
            tint = color(0.85, 0.12, 0.08)
        body = add_mass(system, (i + 1) * REST, tint)
        masses.append(body)
        springs.append(make_spring(system, body, previous, color(0.45, 0.45, 0.45)))
        previous = body

    driver = chrono.ChBodyEasyBox(0.08, 0.16, 0.12, 1000.0, True, False)
    driver.SetFixed(True)
    x, vx = driver_state(0.0)
    driver.SetPos(vec(x, 0, 0))
    driver.SetPosDt(vec(vx, 0, 0))
    driver.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.05))
    system.AddBody(driver)
    springs.append(make_spring(system, masses[-1], driver, color(0.95, 0.72, 0.05)))

    rail = chrono.ChBodyEasyBox((N + 2) * REST, 0.025, 0.025, 1000.0, True, False)
    rail.SetFixed(True)
    rail.SetPos(vec((N + 1) * REST / 2, -0.13, 0))
    rail.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(rail)
    return system, {"masses": masses, "driver": driver, "springs": springs}


def update_driver(system, items):
    x, vx = driver_state(system.GetChTime())
    items["driver"].SetPos(vec(x, 0, 0))
    items["driver"].SetPosDt(vec(vx, 0, 0))


def displacement_report(items):
    masses = items["masses"]
    displacements = [body.GetPos().x - (i + 1) * REST for i, body in enumerate(masses)]
    lengths = [spring.GetLength() for spring in items["springs"]]
    forces = [spring.GetForce() for spring in items["springs"]]
    return displacements, lengths, forces


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        update_driver(system, items)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_driver(system, items)

    displacements, lengths, forces = displacement_report(items)
    driver_x, driver_vx = driver_state(system.GetChTime())
    print(
        f"t={system.GetChTime():.4f} masses={len(items['masses'])} springs={len(items['springs'])} "
        f"driver_disp={driver_x - (N + 1) * REST:+.6f} driver_vx={driver_vx:+.6f} "
        f"first_disp={displacements[0]:+.6f} last_disp={displacements[-1]:+.6f} "
        f"spring_length_range=({min(lengths):.6f},{max(lengths):.6f}) "
        f"spring_force_range=({min(forces):+.6f},{max(forces):+.6f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 720)
    vis.SetWindowTitle("PyChrono 12-mass base-driven oscillator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.45, 1.2, 2.8), vec(1.35, 0, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        update_driver(system, items)
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "sinusoidal base motion drives the final spring", vec(1.0, 0.35, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
