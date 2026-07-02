import argparse
import pychrono.core as chrono

COUNT = 10
LENGTH = 0.8
MASS = 2.5
GRAVITY = 9.81
OMEGA_INIT = 2.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))
    objects = {"system": system, "anchors": [], "bobs": [], "links": [], "guides": []}

    base = chrono.ChBodyEasyBox(COUNT * LENGTH + 0.35, 0.035, 0.20, 1000.0, True, False)
    base.SetFixed(True)
    base.SetName("visible_base_strip")
    base.SetPos(vec(0.5 * COUNT * LENGTH, -1.03 * LENGTH, -0.075))
    system.AddBody(base)
    objects["base"] = base

    for i in range(COUNT):
        anchor_pos = vec(i * LENGTH, 0.0, 0.0)
        bob_pos = vec((i + 1) * LENGTH, 0.0, 0.0)

        anchor = chrono.ChBody()
        anchor.SetName(f"anchor_body_{i}")
        anchor.SetFixed(True)
        anchor.SetPos(anchor_pos)
        anchor.EnableCollision(False)
        system.AddBody(anchor)

        marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
        marker.SetName(f"pivot_marker_{i}")
        marker.SetFixed(True)
        marker.SetPos(anchor_pos)
        system.AddBody(marker)

        bob = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
        bob.SetName(f"bob_{i}")
        bob.SetMass(MASS)
        bob.SetInertiaXX(vec(0.01, 0.01, 0.01))
        bob.SetPos(bob_pos)
        bob.SetLinVel(vec(0.0, -LENGTH * OMEGA_INIT, 0.0))
        system.AddBody(bob)

        link = chrono.ChLinkDistance()
        link.SetName(f"distance_constraint_{i}")
        link.Initialize(bob, anchor, False, bob_pos, anchor_pos)
        system.AddLink(link)

        guide_body = chrono.ChBody()
        guide_body.SetName(f"distance_guide_{i}")
        guide_body.SetFixed(True)
        guide_body.EnableCollision(False)
        guide = chrono.ChVisualShapeSegment()
        guide.SetMutable(True)
        guide.SetLineGeometry(chrono.ChLineSegment(anchor_pos, bob_pos))
        guide_body.AddVisualShape(guide)
        system.AddBody(guide_body)

        objects["anchors"].append(anchor)
        objects["bobs"].append(bob)
        objects["links"].append(link)
        objects["guides"].append(guide)
    return system, objects


def distance_stats(objects):
    distances = [
        (bob.GetPos() - anchor.GetPos()).Length()
        for anchor, bob in zip(objects["anchors"], objects["bobs"])
    ]
    errors = [abs(distance - LENGTH) for distance in distances]
    return max(errors), min(distances), max(distances)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-12:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))
    max_error, min_distance, max_distance = distance_stats(objects)
    print(
        f"api_graph_check=True no_vis={args.no_vis} count={len(objects['bobs'])} "
        f"max_length_error={max_error:.3e} distance_range=({min_distance:.6f},{max_distance:.6f})"
    )


if __name__ == "__main__":
    main()
