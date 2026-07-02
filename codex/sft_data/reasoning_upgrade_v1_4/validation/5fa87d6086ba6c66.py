import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

MASS = 3.0
GRAVITY = 9.81
OMEGA0 = 2.0
STEP = 1.0e-3
LENGTHS = (2.0, 5.0, 5.0)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def distance(a, b):
    return norm(a - b)


def add_point(system, name, position, tint, fixed=False, velocity=None):
    radius = 0.055 if fixed else 0.075
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.SetMass(1.0 if fixed else MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetPos(position)
    body.EnableCollision(False)
    if velocity is not None:
        body.SetPosDt(velocity)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def add_distance(system, name, body_a, body_b, length, tint):
    link = chrono.ChLinkDistance()
    link.SetName(name)
    link.Initialize(body_a, body_b, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0), False, length)
    system.AddLink(link)
    segment = chrono.ChVisualShapeSegment()
    segment.SetColor(tint)
    segment.SetThickness(3)
    link.AddVisualShape(segment)
    return link


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground0 = add_point(system, "left fixed point", vec(0.0, 0.0, 0.0), color(0.06, 0.06, 0.06), True)
    point1 = add_point(system, "moving point 1", vec(0.0, 2.0, 0.0), color(0.88, 0.16, 0.10), False, vec(2.0 * OMEGA0, 0.0, 0.0))
    point2 = add_point(system, "moving point 2", vec(4.0, 5.0, 0.0), color(0.12, 0.36, 0.86), False, vec(5.0 * OMEGA0, 0.0, 0.0))
    ground3 = add_point(system, "right fixed point", vec(4.0, 0.0, 0.0), color(0.06, 0.06, 0.06), True)

    links = [
        add_distance(system, "left crank distance", ground0, point1, LENGTHS[0], color(0.10, 0.10, 0.10)),
        add_distance(system, "coupler distance", point1, point2, LENGTHS[1], color(0.10, 0.10, 0.10)),
        add_distance(system, "right rocker distance", point2, ground3, LENGTHS[2], color(0.10, 0.10, 0.10)),
    ]
    return system, {"ground0": ground0, "point1": point1, "point2": point2, "ground3": ground3, "links": links}


def link_lengths(points):
    return (
        distance(points["ground0"].GetPos(), points["point1"].GetPos()),
        distance(points["point1"].GetPos(), points["point2"].GetPos()),
        distance(points["point2"].GetPos(), points["ground3"].GetPos()),
    )


def max_distance_error(items):
    return max(abs(link.GetCurrentDistance() - target) for link, target in zip(items["links"], LENGTHS))


def kinetic_energy(*bodies):
    return sum(0.5 * body.GetMass() * body.GetPosDt().Length() ** 2 for body in bodies)


def run_no_vis(duration, step):
    system, items = build_system()
    max_error = 0.0
    min_point1_y = items["point1"].GetPos().y
    max_point2_speed = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_error = max(max_error, max_distance_error(items))
        min_point1_y = min(min_point1_y, items["point1"].GetPos().y)
        max_point2_speed = max(max_point2_speed, items["point2"].GetPosDt().Length())

    lengths = link_lengths(items)
    errors = tuple(current - target for current, target in zip(lengths, LENGTHS))
    point1 = items["point1"]
    point2 = items["point2"]
    print(
        f"t={system.GetChTime():.4f} point1=({point1.GetPos().x:+.8f},{point1.GetPos().y:+.8f},{point1.GetPos().z:+.8f}) "
        f"point2=({point2.GetPos().x:+.8f},{point2.GetPos().y:+.8f},{point2.GetPos().z:+.8f}) "
        f"v1=({point1.GetPosDt().x:+.8f},{point1.GetPosDt().y:+.8f},{point1.GetPosDt().z:+.8f}) "
        f"v2=({point2.GetPosDt().x:+.8f},{point2.GetPosDt().y:+.8f},{point2.GetPosDt().z:+.8f}) "
        f"lengths=({lengths[0]:+.8f},{lengths[1]:+.8f},{lengths[2]:+.8f}) "
        f"errors=({errors[0]:+.3e},{errors[1]:+.3e},{errors[2]:+.3e}) max_distance_error={max_error:+.3e} "
        f"point1_y_displacement={point1.GetPos().y - 2.0:+.8f} min_point1_y={min_point1_y:+.8f} "
        f"kinetic={kinetic_energy(point1, point2):+.8f} max_point2_speed={max_point2_speed:+.8f} mass={MASS:+.6f} omega0={OMEGA0:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono point-distance four-bar")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.0, 2.0, 11.0), vec(2.0, 1.4, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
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

