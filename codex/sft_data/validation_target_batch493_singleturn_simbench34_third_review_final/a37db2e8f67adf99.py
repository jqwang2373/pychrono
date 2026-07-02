import argparse
import math
import pychrono.core as chrono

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


def add_mass(system, index):
    body = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    body.SetName(f"mass_{index:02d}")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 0.02))
    body.SetPos(vec((index + 1) * REST, 0.0, 0.0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    system.AddBody(body)
    return body


def make_spring(system, name, body_a, body_b, tint):
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(REST)
    spring.SetSpringCoefficient(K)
    spring.SetDampingCoefficient(D)
    shape = chrono.ChVisualShapeSpring(0.025, 50, 8)
    shape.SetColor(tint)
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("left_ground_anchor")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor_marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor_marker.SetName("visible_left_anchor")
    anchor_marker.SetFixed(True)
    anchor_marker.SetPos(vec(0.0, 0.0, 0.0))
    anchor_marker.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor_marker)

    masses = [add_mass(system, index) for index in range(N)]

    driver = chrono.ChBodyEasyBox(0.08, 0.16, 0.12, 1000.0, True, False)
    driver.SetName("sinusoidal_right_driver")
    driver.SetFixed(True)
    x, vx = driver_state(0.0)
    driver.SetPos(vec(x, 0.0, 0.0))
    driver.SetPosDt(vec(vx, 0.0, 0.0))
    driver.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.05))
    system.AddBody(driver)

    springs = []
    previous = ground
    for index, body in enumerate(masses):
        springs.append(make_spring(system, f"spring_{index:02d}", body, previous, color(0.45, 0.45, 0.45)))
        previous = body
    springs.append(make_spring(system, "spring_12_driver", masses[-1], driver, color(0.95, 0.72, 0.05)))

    rail = chrono.ChBodyEasyBox((N + 2) * REST, 0.025, 0.025, 1000.0, True, False)
    rail.SetName("gray_reference_rail")
    rail.SetFixed(True)
    rail.SetPos(vec((N + 1) * REST / 2.0, -0.13, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(rail)
    return system, {"masses": masses, "driver": driver, "springs": springs, "rail": rail}


def update_driver(system, objects):
    x, vx = driver_state(system.GetChTime())
    objects["driver"].SetPos(vec(x, 0.0, 0.0))
    objects["driver"].SetPosDt(vec(vx, 0.0, 0.0))


def diagnostic_report(system, objects):
    masses = objects["masses"]
    displacements = [body.GetPos().x - (index + 1) * REST for index, body in enumerate(masses)]
    lengths = [spring.GetLength() for spring in objects["springs"]]
    forces = [spring.GetForce() for spring in objects["springs"]]
    driver_x, driver_vx = driver_state(system.GetChTime())
    return (
        f"masses={len(masses)} springs={len(objects['springs'])} "
        f"driver_disp={driver_x - (N + 1) * REST:+.6f} driver_vx={driver_vx:+.6f} "
        f"first_disp={displacements[0]:+.6f} last_disp={displacements[-1]:+.6f} "
        f"spring_length_range=({min(lengths):.6f},{max(lengths):.6f}) "
        f"spring_force_range=({min(forces):+.6f},{max(forces):+.6f})"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        update_driver(system, objects)
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))
    update_driver(system, objects)
    print(f"api_graph_check=True no_vis={args.no_vis} t={system.GetChTime():.4f} {diagnostic_report(system, objects)}")


if __name__ == "__main__":
    main()
