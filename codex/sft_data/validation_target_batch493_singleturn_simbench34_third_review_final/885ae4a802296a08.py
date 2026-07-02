import argparse
import pychrono.core as chrono

LENGTH = 0.1
MASS = 2.5
STIFFNESS = 4000.0
DAMPING = 20.0
FORCE = 10.0
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_anchor(name, position, tint):
    anchor = chrono.ChBodyEasySphere(0.012, 1000.0, True, False)
    anchor.SetName(name)
    anchor.SetFixed(True)
    anchor.SetPos(position)
    anchor.GetVisualShape(0).SetColor(tint)
    return anchor


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    anchors = [
        make_anchor("anchor0_distance_origin", vec(0.0, 0.0, 0.0), color(0.15, 0.15, 0.15)),
        make_anchor("anchor1_tsda", vec(LENGTH, LENGTH, 0.0), color(0.15, 0.15, 0.15)),
        make_anchor("anchor2_tsda", vec(0.0, LENGTH, LENGTH), color(0.15, 0.15, 0.15)),
    ]
    for anchor in anchors:
        system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.018, 1000.0, True, False)
    mass.SetName("moving_mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.001, 0.001, 0.001))
    mass.SetPos(vec(0.0, LENGTH, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    distance.SetName("exact_distance_to_anchor0")
    distance.Initialize(mass, anchors[0], True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0), False, LENGTH)
    segment = chrono.ChVisualShapeSegment()
    segment.SetColor(color(0.95, 0.10, 0.10))
    segment.SetThickness(3)
    distance.AddVisualShape(segment)
    system.AddLink(distance)

    springs = []
    for index, anchor in enumerate(anchors[1:], 1):
        spring = chrono.ChLinkTSDA()
        spring.SetName(f"coil_tsda_spring_{index}")
        spring.Initialize(mass, anchor, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
        spring.SetRestLength(LENGTH)
        spring.SetSpringCoefficient(STIFFNESS)
        spring.SetDampingCoefficient(DAMPING)
        spring_shape = chrono.ChVisualShapeSpring(0.012, 70, 10)
        spring_shape.SetColor(color(0.85, 0.18, 0.12))
        spring.AddVisualShape(spring_shape)
        system.AddLink(spring)
        springs.append(spring)

    force = chrono.ChForce()
    force.SetF_x(chrono.ChFunctionConst(FORCE))
    mass.AddForce(force)
    return system, {"mass": mass, "anchors": anchors, "distance": distance, "springs": springs}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    mass = objects["mass"]
    distance = objects["distance"]
    springs = objects["springs"]
    pos = mass.GetPos()
    distance_value = distance.GetCurrentDistance()
    spring_lengths = [spring.GetLength() for spring in springs]
    spring_forces = [spring.GetForce() for spring in springs]
    print(
        f"api_graph_check=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"mass_position=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"distance={distance_value:.6f} distance_error={distance_value - LENGTH:+.3e} "
        f"spring_lengths=({spring_lengths[0]:.6f},{spring_lengths[1]:.6f}) "
        f"spring_forces=({spring_forces[0]:+.6f},{spring_forces[1]:+.6f})"
    )


if __name__ == "__main__":
    main()
