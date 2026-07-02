import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 2.0
PIN_BOX = 0.1
PIN_DEPTH = 0.1
PIN_RADIUS = 0.75 * PIN_BOX
PIN_MASS = 1000.0 * PIN_BOX * PIN_BOX * PIN_DEPTH
CENTER_RADIUS = LENGTH - PIN_RADIUS
GRAVITY = 9.81
CONTACT_STIFFNESS = 1.0e6
CONTACT_DAMPING = 1.0e3
POINT_COUNT = 128
STEP = 1.0e-4
ARC_DAMPING = 0.04
INITIAL_PHI = 0.5 * math.pi - 0.01


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def arc_point(radius, phi, z=0.0):
    return vec(radius * math.sin(phi), -radius * math.cos(phi), z)


def arc_velocity(radius, phi, phi_dt):
    return vec(radius * math.cos(phi) * phi_dt, radius * math.sin(phi) * phi_dt, 0.0)


def make_curve_line(radius, z):
    line = chrono.ChLinePoly(POINT_COUNT)
    for i in range(POINT_COUNT):
        phi = -0.5 * math.pi + math.pi * i / (POINT_COUNT - 1)
        line.SetPoint(i, arc_point(radius, phi, z))
    return line


def add_checker_tiles(system):
    tile = 0.75
    for ix in range(-4, 4):
        for iy in range(-4, 2):
            shade = 0.62 if (ix + iy) % 2 else 0.78
            body = chrono.ChBodyEasyBox(tile, tile, 0.006, 1000.0, True, False)
            body.SetName("curve-pin checker tile")
            body.SetFixed(True)
            body.SetPos(vec((ix + 0.5) * tile, (iy + 0.5) * tile, -0.085))
            body.GetVisualShape(0).SetColor(color(shade, shade, shade))
            body.GetVisualShape(0).SetOpacity(0.28)
            system.AddBody(body)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    add_checker_tiles(system)

    guide = chrono.ChBody()
    guide.SetName("semicircular guide curve")
    guide.SetFixed(True)
    guide.EnableCollision(False)
    guide_shape = chrono.ChVisualShapeLine()
    guide_shape.SetLineGeometry(make_curve_line(LENGTH, -0.025))
    guide_shape.SetThickness(5)
    guide_shape.SetColor(color(0.08, 0.22, 0.92))
    guide.AddVisualShape(guide_shape)
    system.AddBody(guide)

    for name, phi in (("left guide endpoint", -0.5 * math.pi), ("right guide endpoint", 0.5 * math.pi)):
        endpoint = chrono.ChBodyEasySphere(0.035, 1000.0, True, False)
        endpoint.SetName(name)
        endpoint.SetFixed(True)
        endpoint.SetPos(arc_point(LENGTH, phi, 0.02))
        endpoint.GetVisualShape(0).SetColor(color(0.06, 0.06, 0.06))
        system.AddBody(endpoint)

    pin = chrono.ChBody()
    pin.SetName("moving pin on offset arc")
    pin.SetFixed(True)
    pin.EnableCollision(False)
    pin.SetMass(PIN_MASS)
    pin.SetInertiaXX(vec(1.0e-3, 1.0e-3, 1.0e-3))
    brick = chrono.ChVisualShapeBox(PIN_BOX, PIN_BOX, PIN_DEPTH)
    brick.SetColor(color(0.10, 0.44, 0.92))
    brick.SetOpacity(0.55)
    pin.AddVisualShape(brick, chrono.ChFramed(vec(0, 0, 0)))
    sphere = chrono.ChVisualShapeSphere(PIN_RADIUS)
    sphere.SetColor(color(0.12, 0.56, 0.95))
    pin.AddVisualShape(sphere, chrono.ChFramed(vec(0, 0, 0)))
    stripe = chrono.ChVisualShapeBox(2.0 * PIN_RADIUS, 0.010, 0.012)
    stripe.SetColor(color(0.02, 0.04, 0.08))
    pin.AddVisualShape(stripe, chrono.ChFramed(vec(0, 0, 0.078)))
    system.AddBody(pin)

    contact = chrono.ChBodyEasySphere(0.050, 1000.0, True, False)
    contact.SetName("active guide contact point")
    contact.SetFixed(True)
    contact.GetVisualShape(0).SetColor(color(0.04, 0.88, 0.18))
    system.AddBody(contact)

    normal_body = chrono.ChBody()
    normal_body.SetName("visible guide normal")
    normal_body.SetFixed(True)
    normal_body.EnableCollision(False)
    normal_shape = chrono.ChVisualShapeSegment()
    normal_shape.SetMutable(True)
    normal_shape.SetThickness(6)
    normal_shape.SetColor(color(0.95, 0.78, 0.08))
    normal_body.AddVisualShape(normal_shape)
    system.AddBody(normal_body)

    system._curve_pin_items = {
        "pin": pin,
        "contact": contact,
        "normal_body": normal_body,
        "normal_shape": normal_shape,
        "phi": INITIAL_PHI,
        "phi_dt": 0.0,
        "last_time": 0.0,
        "max_speed": 0.0,
        "max_abs_phi": abs(INITIAL_PHI),
        "endpoint_bounces": 0,
    }
    set_kinematics(system)
    return system, pin, guide, contact


def set_kinematics(system):
    items = system._curve_pin_items
    phi = items["phi"]
    phi_dt = items["phi_dt"]
    center = arc_point(CENTER_RADIUS, phi, 0.0)
    velocity = arc_velocity(CENTER_RADIUS, phi, phi_dt)
    contact_point = arc_point(LENGTH, phi, 0.075)
    pin = items["pin"]
    pin.SetPos(center)
    pin.SetPosDt(velocity)
    pin.SetRot(chrono.QuatFromAngleZ(phi))
    items["contact"].SetPos(contact_point)
    items["normal_shape"].SetLineGeometry(chrono.ChLineSegment(contact_point, arc_point(CENTER_RADIUS, phi, 0.075)))
    items["normal_body"].UpdateVisualModel()
    items["max_speed"] = max(items["max_speed"], velocity.Length())
    items["max_abs_phi"] = max(items["max_abs_phi"], abs(phi))


def advance_kinematics(system, dt):
    items = system._curve_pin_items
    substeps = max(1, int(math.ceil(max(dt, 0.0) / 0.002)))
    h = dt / substeps if substeps else dt
    for _ in range(substeps):
        phi = items["phi"]
        phi_dt = items["phi_dt"]
        phi_ddot = -(GRAVITY / CENTER_RADIUS) * math.sin(phi) - ARC_DAMPING * phi_dt
        phi_dt += h * phi_ddot
        phi += h * phi_dt
        if phi > 0.5 * math.pi:
            phi = 0.5 * math.pi
            phi_dt = min(0.0, -0.35 * phi_dt)
            items["endpoint_bounces"] += 1
        elif phi < -0.5 * math.pi:
            phi = -0.5 * math.pi
            phi_dt = max(0.0, -0.35 * phi_dt)
            items["endpoint_bounces"] += 1
        items["phi"] = phi
        items["phi_dt"] = phi_dt
    set_kinematics(system)


def update_visuals(system):
    items = system._curve_pin_items
    time = system.GetChTime()
    dt = time - items["last_time"]
    if dt > 0:
        advance_kinematics(system, dt)
    else:
        set_kinematics(system)
    items["last_time"] = time


def simulate(duration, step):
    system, pin, guide, contact = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        h = min(step, duration - system.GetChTime())
        advance_kinematics(system, h)
        system._curve_pin_items["last_time"] = system.GetChTime() + h
        system.DoStepDynamics(h)
    set_kinematics(system)
    return system, pin, guide, contact


def print_state(system, pin):
    items = system._curve_pin_items
    phi = items["phi"]
    phi_dt = items["phi_dt"]
    pos = pin.GetPos()
    vel = pin.GetPosDt()
    contact_point = arc_point(LENGTH, phi, 0.0)
    radial_gap = abs((pos - arc_point(0.0, 0.0)).Length() - CENTER_RADIUS)
    print(
        f"t={system.GetChTime():.4f} phi={phi:+.8f} phi_dt={phi_dt:+.8f} "
        f"pin=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) speed={vel.Length():+.8f} "
        f"contact=({contact_point.x:+.8f},{contact_point.y:+.8f}) radial_gap={radial_gap:.3e} "
        f"max_speed={items['max_speed']:+.8f} max_abs_phi={items['max_abs_phi']:+.8f} "
        f"endpoint_bounces={items['endpoint_bounces']} k={CONTACT_STIFFNESS:.1e} d={CONTACT_DAMPING:.1e} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, pin, _guide, _contact = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono circular guide pin")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, -0.45, 4.7), vec(0.0, -0.9, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
    print_state(system, pin)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, pin, _guide, _contact = simulate(args.duration, args.step)
        print_state(system, pin)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

