import argparse
import math

import pychrono.core as chrono

LENGTH = 0.8
MASS = 2.5
GRAVITY = 9.81
DEFAULT_STEP = 1.0e-3
DIAGNOSTICS = ["length", "link_distance", "length_error", "bob_position", "bob_velocity", "speed"]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def distance_between(a, b):
    delta = a - b
    return math.sqrt(delta.x * delta.x + delta.y * delta.y + delta.z * delta.z)


class SegmentVisual:
    def __init__(self, system, tint, thickness=3):
        self.body = chrono.ChBody()
        self.body.SetName("mutable_length_segment_visual")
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


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("distance_pendulum_ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor.SetName("fixed_anchor_marker")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(anchor)

    bob = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    bob.SetName("distance_constrained_bob")
    bob.SetMass(MASS)
    bob.SetInertiaXX(vec(0.01, 0.01, 0.01))
    bob.SetPos(vec(LENGTH, 0.0, 0.0))
    bob.GetVisualShape(0).SetColor(color(0.92, 0.15, 0.10))
    system.AddBody(bob)

    length_link = chrono.ChLinkDistance()
    length_link.SetName("exact_length_constraint")
    length_link.Initialize(bob, ground, True, vec(0, 0, 0), vec(0, 0, 0), False, LENGTH)
    system.AddLink(length_link)

    guide = SegmentVisual(system, color(0.08, 0.08, 0.08), 4)
    guide.update(anchor.GetPos(), bob.GetPos())
    return system, {"anchor": anchor, "bob": bob, "distance": length_link, "guide": guide}


def update_visuals(objects):
    objects["guide"].update(objects["anchor"].GetPos(), objects["bob"].GetPos())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))
        update_visuals(objects)

    bob = objects["bob"]
    anchor = objects["anchor"]
    link = objects["distance"]
    current = distance_between(bob.GetPos(), anchor.GetPos())
    position = bob.GetPos()
    velocity = bob.GetPosDt()
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"length={current:.8f} link_distance={link.GetCurrentDistance():.8f} "
        f"length_error={current - LENGTH:+.3e} "
        f"bob_position=({position.x:+.6f},{position.y:+.6f},{position.z:+.6f}) "
        f"bob_velocity=({velocity.x:+.6f},{velocity.y:+.6f},{velocity.z:+.6f}) "
        f"speed={velocity.Length():.6f}"
    )


if __name__ == "__main__":
    main()
