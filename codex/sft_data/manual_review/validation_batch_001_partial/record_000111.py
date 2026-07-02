import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"

LENGTH = 0.8
MASS = 2.5
GRAVITY = 9.81
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def distance_between(a, b):
    d = a - b
    return math.sqrt(d.x * d.x + d.y * d.y + d.z * d.z)


class SegmentVisual:
    def __init__(self, system, tint, thickness=3):
        self.body = chrono.ChBody()
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, point_a, point_b):
        self.shape.SetLineGeometry(chrono.ChLineSegment(point_a, point_b))
        self.body.UpdateVisualModel()


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetName("distance pendulum ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor.SetName("fixed distance-pendulum anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(anchor)

    bob = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    bob.SetName("distance-constrained pendulum bob")
    bob.SetMass(MASS)
    bob.SetInertiaXX(vec(0.01, 0.01, 0.01))
    bob.SetPos(vec(LENGTH, 0, 0))
    bob.GetVisualShape(0).SetColor(color(0.92, 0.15, 0.10))
    system.AddBody(bob)

    length_link = chrono.ChLinkDistance()
    length_link.SetName("exact pendulum length constraint")
    length_link.Initialize(
        bob,
        ground,
        True,
        vec(0, 0, 0),
        vec(0, 0, 0),
        False,
        LENGTH,
    )
    system.AddLink(length_link)

    guide = SegmentVisual(system, color(0.08, 0.08, 0.08), 4)
    guide.update(anchor.GetPos(), bob.GetPos())

    return system, {"anchor": anchor, "bob": bob, "distance": length_link, "guide": guide}


def update_visuals(items):
    items["guide"].update(items["anchor"].GetPos(), items["bob"].GetPos())


def diagnostics(system, items):
    bob = items["bob"]
    anchor = items["anchor"]
    link = items["distance"]
    current = distance_between(bob.GetPos(), anchor.GetPos())
    return {
        "position": bob.GetPos(),
        "velocity": bob.GetPosDt(),
        "distance": current,
        "link_distance": link.GetCurrentDistance(),
        "length_error": current - LENGTH,
        "speed": bob.GetPosDt().Length(),
    }


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_visuals(items)
    data = diagnostics(system, items)
    p = data["position"]
    v = data["velocity"]
    print(
        f"t={system.GetChTime():.4f} length={data['distance']:.8f} "
        f"link_distance={data['link_distance']:.8f} length_error={data['length_error']:+.3e} "
        f"bob=({p.x:+.6f},{p.y:+.6f},{p.z:+.6f}) "
        f"velocity=({v.x:+.6f},{v.y:+.6f},{v.z:+.6f}) speed={data['speed']:.6f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono distance-constrained pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.35, 0.35, 2.2), vec(0.35, -0.25, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        update_visuals(items)
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "ChLinkDistance enforces |bob-anchor| = 0.8 m", vec(-0.08, 0.18, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
