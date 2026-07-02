import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 0.8
MASS = 2.5
STEP = 1.0e-3


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


class MutableSegment:
    def __init__(self, system, name, tint, thickness=4):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetThickness(thickness)
        self.shape.SetColor(tint)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, a, b):
        self.shape.SetLineGeometry(chrono.ChLineSegment(a, b))
        self.body.UpdateVisualModel()


def make_mass(system, name, position, tint):
    body = chrono.ChBodyEasySphere(0.055, 1000, True, False)
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetPos(position)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def add_distance(system, body_a, body_b, rest_length, name):
    link = chrono.ChLinkDistance()
    link.SetName(name)
    link.Initialize(body_a, body_b, True, vec(0, 0, 0), vec(0, 0, 0), False, rest_length)
    system.AddLink(link)
    return link


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("coordinate-vector pendulum ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    plate = chrono.ChBodyEasyBox(2.25, 2.25, 0.025, 1000, True, False)
    plate.SetName("coordinate-vector pendulum reference plate")
    plate.SetFixed(True)
    plate.SetPos(vec(0.65, -0.55, -0.12))
    plate.GetVisualShape(0).SetColor(color(0.80, 0.80, 0.76))
    plate.GetVisualShape(0).SetOpacity(0.28)
    system.AddBody(plate)

    anchor = chrono.ChBodyEasySphere(0.045, 1000, True, False)
    anchor.SetName("fixed anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.06, 0.06, 0.06))
    system.AddBody(anchor)

    mass0 = make_mass(system, "coordinate-vector mass 1", vec(LENGTH, 0, 0), color(0.10, 0.35, 0.90))
    mass1 = make_mass(system, "coordinate-vector mass 2", vec(2.0 * LENGTH, 0, 0), color(0.90, 0.16, 0.12))
    link0 = add_distance(system, mass0, anchor, LENGTH, "distance anchor to mass 1")
    link1 = add_distance(system, mass1, mass0, LENGTH, "distance mass 1 to mass 2")
    seg0 = MutableSegment(system, "visible anchor distance span", color(0.05, 0.05, 0.05), 4)
    seg1 = MutableSegment(system, "visible inter-mass distance span", color(0.05, 0.05, 0.05), 4)
    items = {"ground": ground, "anchor": anchor, "mass0": mass0, "mass1": mass1, "links": (link0, link1), "segments": (seg0, seg1)}
    update_visuals(items)
    return system, items


def update_visuals(items):
    p_anchor = items["anchor"].GetPos()
    p0 = items["mass0"].GetPos()
    p1 = items["mass1"].GetPos()
    seg0, seg1 = items["segments"]
    seg0.update(p_anchor, p0)
    seg1.update(p0, p1)


def distance_errors(items):
    p_anchor = items["anchor"].GetPos()
    p0 = items["mass0"].GetPos()
    p1 = items["mass1"].GetPos()
    e0 = norm(p0 - p_anchor) - LENGTH
    e1 = norm(p1 - p0) - LENGTH
    return e0, e1


def simulate(duration, step):
    system, items = build_system()
    max_length_error = 0.0
    min_y = min(items["mass0"].GetPos().y, items["mass1"].GetPos().y)
    max_speed = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(items)
        e0, e1 = distance_errors(items)
        max_length_error = max(max_length_error, abs(e0), abs(e1))
        min_y = min(min_y, items["mass0"].GetPos().y, items["mass1"].GetPos().y)
        max_speed = max(max_speed, norm(items["mass0"].GetPosDt()), norm(items["mass1"].GetPosDt()))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(items)
    e0, e1 = distance_errors(items)
    max_length_error = max(max_length_error, abs(e0), abs(e1))
    min_y = min(min_y, items["mass0"].GetPos().y, items["mass1"].GetPos().y)
    max_speed = max(max_speed, norm(items["mass0"].GetPosDt()), norm(items["mass1"].GetPosDt()))
    return system, items, max_length_error, min_y, max_speed


def print_state(system, items, max_length_error, min_y, max_speed):
    p0 = items["mass0"].GetPos()
    p1 = items["mass1"].GetPos()
    v0 = items["mass0"].GetPosDt()
    v1 = items["mass1"].GetPosDt()
    e0, e1 = distance_errors(items)
    energy_proxy = 0.5 * MASS * (v0.Length2() + v1.Length2()) + MASS * 9.81 * (p0.y + p1.y)
    print(
        f"t={system.GetChTime():.4f} p0=({p0.x:+.8f},{p0.y:+.8f},{p0.z:+.8f}) "
        f"p1=({p1.x:+.8f},{p1.y:+.8f},{p1.z:+.8f}) sum_p0={p0.x + p0.y + p0.z:+.8f} "
        f"length_errors=({e0:+.3e},{e1:+.3e}) max_length_error={max_length_error:+.3e} "
        f"speed0={norm(v0):+.8f} speed1={norm(v1):+.8f} max_speed={max_speed:+.8f} "
        f"min_y={min_y:+.8f} energy_proxy={energy_proxy:+.8f} mass={MASS:.3f} length={LENGTH:.3f} "
        f"bodies={system.GetNumBodies()} visible_bodies=6 "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono coordinate-vector distance pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.9, 0.6, 3.1), vec(0.65, -0.55, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.5)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

