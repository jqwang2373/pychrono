import argparse
import math
import pychrono.core as chrono

LENGTH = 1.0
WIDTH = 0.06
MASS = 1.0
GRAVITY = 9.81
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def distance(a, b):
    delta = a - b
    return math.sqrt(delta.x * delta.x + delta.y * delta.y + delta.z * delta.z)


def add_endpoint_marker(body, local, radius, tint):
    marker = chrono.ChVisualShapeSphere(radius)
    marker.SetColor(tint)
    body.AddVisualShape(marker, chrono.ChFramed(local))


def make_bar(name, position, tint):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 1.0))
    body.SetPos(position)
    body.GetVisualShape(0).SetColor(tint)
    add_endpoint_marker(body, vec(-0.5 * LENGTH, 0.0, 0.0), 0.035, color(0.05, 0.05, 0.05))
    add_endpoint_marker(body, vec(0.5 * LENGTH, 0.0, 0.0), 0.035, color(0.05, 0.05, 0.05))
    return body


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed_ground_pivot")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    pivot_marker = chrono.ChVisualShapeSphere(0.045)
    pivot_marker.SetColor(color(0.05, 0.05, 0.05))
    ground.AddVisualShape(pivot_marker, chrono.ChFramed(vec(-0.5 * LENGTH, 0.0, 0.0)))
    system.AddBody(ground)

    upper = make_bar("red_upper_bar", vec(0.0, 0.0, 0.0), color(0.86, 0.18, 0.12))
    lower = make_bar("blue_lower_bar", vec(1.0, 0.0, 0.0), color(0.10, 0.34, 0.85))
    system.AddBody(upper)
    system.AddBody(lower)

    ground_joint = chrono.ChLinkLockRevolute()
    ground_joint.SetName("fixed_pivot_revolute")
    ground_joint.Initialize(upper, ground, chrono.ChFramed(vec(-0.5 * LENGTH, 0.0, 0.0)))
    system.AddLink(ground_joint)

    mid_joint = chrono.ChLinkLockRevolute()
    mid_joint.SetName("middle_bar_revolute")
    mid_joint.Initialize(lower, upper, chrono.ChFramed(vec(0.5 * LENGTH, 0.0, 0.0)))
    system.AddLink(mid_joint)

    return system, {"ground": ground, "upper": upper, "lower": lower, "joints": [ground_joint, mid_joint]}


def diagnostics(objects):
    upper = objects["upper"]
    lower = objects["lower"]
    pivot_world = vec(-0.5 * LENGTH, 0.0, 0.0)
    upper_left = upper.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    upper_right = upper.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    lower_left = lower.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    lower_right = lower.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    return {
        "pivot_gap": distance(upper_left, pivot_world),
        "mid_gap": distance(upper_right, lower_left),
        "tip": lower_right,
        "upper_pos": upper.GetPos(),
        "lower_pos": lower.GetPos(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    data = diagnostics(objects)
    upper = data["upper_pos"]
    lower = data["lower_pos"]
    tip = data["tip"]
    print(
        f"api_graph_check=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"joint_count={len(objects['joints'])} pivot_gap={data['pivot_gap']:.3e} mid_gap={data['mid_gap']:.3e} "
        f"upper=({upper.x:+.5f},{upper.y:+.5f},{upper.z:+.5f}) "
        f"lower=({lower.x:+.5f},{lower.y:+.5f},{lower.z:+.5f}) "
        f"tip=({tip.x:+.5f},{tip.y:+.5f},{tip.z:+.5f})"
    )


if __name__ == "__main__":
    main()
