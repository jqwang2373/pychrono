import argparse

import pychrono.core as chrono

RECORD_VARIANT = "precise"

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


def make_anchor(position, tint):
    body = chrono.ChBodyEasySphere(0.012, 1000.0, True, False)
    body.SetFixed(True)
    body.SetPos(position)
    body.GetVisualShape(0).SetColor(tint)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    anchors = [
        make_anchor(vec(0, 0, 0), color(0.15, 0.15, 0.15)),
        make_anchor(vec(LENGTH, LENGTH, 0), color(0.15, 0.15, 0.15)),
        make_anchor(vec(0, LENGTH, LENGTH), color(0.15, 0.15, 0.15)),
    ]
    for anchor in anchors:
        system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.018, 1000.0, True, False)
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.001, 0.001, 0.001))
    mass.SetPos(vec(0, LENGTH, 0))
    mass.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    distance.Initialize(mass, anchors[0], True, vec(0, 0, 0), vec(0, 0, 0), False, LENGTH)
    segment = chrono.ChVisualShapeSegment()
    segment.SetColor(color(0.95, 0.10, 0.10))
    segment.SetThickness(3)
    distance.AddVisualShape(segment)
    system.AddLink(distance)

    springs = []
    for anchor in anchors[1:]:
        spring = chrono.ChLinkTSDA()
        spring.Initialize(mass, anchor, True, vec(0, 0, 0), vec(0, 0, 0))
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
    return system, {"mass": mass, "distance": distance, "springs": springs, "anchors": anchors}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    mass = items["mass"]
    distance = items["distance"]
    springs = items["springs"]
    pos = mass.GetPos()
    distance_value = distance.GetCurrentDistance()
    spring_lengths = [spring.GetLength() for spring in springs]
    spring_forces = [spring.GetForce() for spring in springs]
    print(
        f"t={system.GetChTime():.4f} mass_pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"distance={distance_value:.6f} distance_error={distance_value - LENGTH:+.3e} "
        f"spring_lengths=({spring_lengths[0]:.6f},{spring_lengths[1]:.6f}) "
        f"spring_forces=({spring_forces[0]:+.6f},{spring_forces[1]:+.6f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono one distance constraint plus two springs")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.18, 0.25, 0.45), vec(0.04, 0.08, 0.02))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "red distance constraint + two coil TSDA springs", vec(-0.02, 0.15, 0.02), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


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
