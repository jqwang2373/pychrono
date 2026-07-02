import argparse
import math
import pychrono.core as chrono

LENGTH = 0.8
MASS = 2.5
SPRING = 4000.0
DAMPING = 200.0
GRAVITY = 9.81
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))
    objects = {"system": system}

    ground = chrono.ChBody()
    ground.SetName("ground_anchor")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor_marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor_marker.SetName("visible_anchor_marker")
    anchor_marker.SetFixed(True)
    anchor_marker.SetPos(vec(0.0, 0.0, 0.0))
    system.AddBody(anchor_marker)

    bob = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    bob.SetName("spring_bob")
    bob.SetMass(MASS)
    bob.SetInertiaXX(vec(0.02, 0.02, 0.02))
    bob.SetPos(vec(LENGTH, 0.0, 0.0))
    system.AddBody(bob)

    spring = chrono.ChLinkTSDA()
    spring.SetName("coil_tsda_spring_damper")
    spring.Initialize(bob, ground, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(SPRING)
    spring.SetDampingCoefficient(DAMPING)
    spring.AddVisualShape(chrono.ChVisualShapeSpring(0.035, 90, 12))
    system.AddLink(spring)

    reference = chrono.ChBodyEasyBox(1.15 * LENGTH, 0.018, 0.018, 1000.0, True, False)
    reference.SetName("rest_length_reference")
    reference.SetFixed(True)
    reference.SetPos(vec(0.5 * LENGTH, -0.16, 0.0))
    system.AddBody(reference)

    objects.update({"ground": ground, "anchor": anchor_marker, "bob": bob, "spring": spring, "reference": reference})
    return system, objects


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-12:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    bob = objects["bob"]
    spring = objects["spring"]
    pos = bob.GetPos()
    vel = bob.GetPosDt()
    length = spring.GetLength()
    stretch = length - LENGTH
    speed = math.sqrt(vel.x * vel.x + vel.y * vel.y + vel.z * vel.z)
    print(
        f"api_sketch_only=True no_vis={args.no_vis} length={length:.6f} "
        f"stretch={stretch:+.6e} spring_force={spring.GetForce():+.6f} "
        f"pos=({pos.x:+.5f},{pos.y:+.5f},{pos.z:+.5f}) speed={speed:.6f}"
    )


if __name__ == "__main__":
    main()
