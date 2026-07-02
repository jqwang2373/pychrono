import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "batch001_000001_06_nl2code_precise"

COUNT = 10
LENGTH = 0.8
MASS = 2.5
GRAVITY = 9.81
OMEGA_INIT = 2.0
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


class SegmentVisual:
    def __init__(self, system, line_color, thickness=3):
        self.body = chrono.ChBody()
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        system.AddBody(self.body)

        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(line_color)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)

    def update(self, point_a, point_b):
        self.shape.SetLineGeometry(chrono.ChLineSegment(point_a, point_b))
        self.body.UpdateVisualModel()


def link_point_a(link):
    if hasattr(link, "GetPoint1Abs"):
        return link.GetPoint1Abs()
    return link.GetEndPoint1Abs()


def link_point_b(link):
    if hasattr(link, "GetPoint2Abs"):
        return link.GetPoint2Abs()
    return link.GetEndPoint2Abs()


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    base = chrono.ChBodyEasyBox(COUNT * LENGTH + 0.35, 0.035, 0.20, 1000.0, True, False)
    base.SetFixed(True)
    base.SetPos(vec(0.5 * COUNT * LENGTH, -1.03 * LENGTH, -0.075))
    base.GetVisualShape(0).SetColor(color(0.84, 0.86, 0.88))
    base.GetVisualShape(0).SetOpacity(0.30)
    system.AddBody(base)

    pendulums = []
    visuals = []
    for i in range(COUNT):
        anchor_pos = vec(i * LENGTH, 0.0, 0.0)
        bob_pos = vec((i + 1) * LENGTH, 0.0, 0.0)

        anchor_body = chrono.ChBody()
        anchor_body.SetFixed(True)
        anchor_body.SetPos(anchor_pos)
        anchor_body.EnableCollision(False)
        system.AddBody(anchor_body)

        anchor_marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
        anchor_marker.SetFixed(True)
        anchor_marker.SetPos(anchor_pos)
        anchor_marker.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.055))
        system.AddBody(anchor_marker)

        bob = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
        bob.SetMass(MASS)
        bob.SetInertiaXX(vec(0.01, 0.01, 0.01))
        bob.SetPos(bob_pos)
        bob.SetLinVel(vec(0.0, -LENGTH * OMEGA_INIT, 0.0))
        bob.GetVisualShape(0).SetColor(color(0.95, 0.20, 0.16))
        system.AddBody(bob)

        distance = chrono.ChLinkDistance()
        distance.Initialize(bob, anchor_body, True, vec(0, 0, 0), vec(0, 0, 0), False, LENGTH)
        system.AddLink(distance)

        guide = SegmentVisual(system, color(0.06, 0.06, 0.065), 3)
        guide.update(anchor_pos, bob_pos)
        pendulums.append({"anchor": anchor_body, "bob": bob, "distance": distance})
        visuals.append((distance, guide))

    return system, {"pendulums": pendulums, "visuals": visuals}


def update_visuals(items):
    for distance, guide in items["visuals"]:
        guide.update(link_point_a(distance), link_point_b(distance))


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        update_visuals(items)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(items)

    lengths = [p["distance"].GetCurrentDistance() for p in items["pendulums"]]
    y_values = [p["bob"].GetPos().y for p in items["pendulums"]]
    errors = [abs(length - LENGTH) for length in lengths]
    first = items["pendulums"][0]["bob"].GetPos()
    print(
        f"variant={RECORD_VARIANT} t={system.GetChTime():.4f} count={len(items['pendulums'])} "
        f"max_length_error={max(errors):.3e} "
        f"distance_range=({min(lengths):.6f},{max(lengths):.6f}) "
        f"y_range=({min(y_values):+.6f},{max(y_values):+.6f}) "
        f"first_bob=({first.x:+.4f},{first.y:+.4f},{first.z:+.4f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1100, 760)
    vis.SetWindowTitle("Ten distance-constrained PyChrono pendulums")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(4.2, -2.35, 5.8), vec(4.0, -0.42, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        update_visuals(items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
    update_visuals(items)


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
