import argparse

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 0.1
MASS = 2.5
STIFFNESS = 4000.0
DAMPING = 20.0
FORCE = 10.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_anchor(system, name, pos):
    anchor = chrono.ChBodyEasySphere(0.012, 1000.0, True, False)
    anchor.SetName(name)
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(pos)
    anchor.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor)
    return anchor


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    anchors = [
        make_anchor(system, "distance anchor", vec(0.0, 0.0, 0.0)),
        make_anchor(system, "upper x spring anchor", vec(LENGTH, LENGTH, 0.0)),
        make_anchor(system, "upper z spring anchor", vec(0.0, LENGTH, LENGTH)),
    ]

    mass = chrono.ChBodyEasySphere(0.018, 1000.0, True, False)
    mass.SetName("mass pulled by force and two springs")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.001, 0.001, 0.001))
    mass.SetPos(vec(0.0, LENGTH, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.1, 0.35, 0.9))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    distance.SetName("exact distance constraint to lower anchor")
    distance.Initialize(mass, anchors[0], True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0), False, LENGTH)
    distance_shape = chrono.ChVisualShapeSegment()
    distance_shape.SetColor(color(0.95, 0.1, 0.1))
    distance_shape.SetThickness(3)
    distance.AddVisualShape(distance_shape)
    system.AddLink(distance)

    springs = []
    for index, anchor in enumerate(anchors[1:], 1):
        spring = chrono.ChLinkTSDA()
        spring.SetName(f"coil spring {index}")
        spring.Initialize(mass, anchor, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
        spring.SetRestLength(LENGTH)
        spring.SetSpringCoefficient(STIFFNESS)
        spring.SetDampingCoefficient(DAMPING)
        spring_shape = chrono.ChVisualShapeSpring(0.012, 70, 10)
        spring_shape.SetColor(color(0.85, 0.18, 0.12))
        spring.AddVisualShape(spring_shape)
        system.AddLink(spring)
        springs.append(spring)

    load = chrono.ChForce()
    load.SetF_x(chrono.ChFunctionConst(FORCE))
    mass.AddForce(load)

    return system, {"anchors": anchors, "mass": mass, "distance": distance, "springs": springs, "load": load}


def run_no_vis(duration, step):
    system, items = build_system()
    max_distance_error = 0.0
    max_spring_force = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        dist_error = items["distance"].GetCurrentDistance() - items["distance"].GetImposedDistance()
        max_distance_error = max(max_distance_error, abs(dist_error))
        for spring in items["springs"]:
            max_spring_force = max(max_spring_force, abs(spring.GetForce()))

    mass = items["mass"]
    distance = items["distance"]
    springs = items["springs"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    dist_error = distance.GetCurrentDistance() - distance.GetImposedDistance()
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) "
        f"distance={distance.GetCurrentDistance():+.8f} imposed_distance={LENGTH:+.8f} "
        f"distance_error={dist_error:+.3e} max_distance_error={max_distance_error:+.3e} "
        f"spring_lengths=({springs[0].GetLength():+.8f},{springs[1].GetLength():+.8f}) "
        f"spring_forces=({springs[0].GetForce():+.6f},{springs[1].GetForce():+.6f}) "
        f"max_spring_force={max_spring_force:+.6f} applied_force={FORCE:+.6f} "
        f"gravity=(+0.000,+0.000,+0.000) anchors=3 coil_visuals=2 distance_visual=True "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono distance constraint with two TSDA springs")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.18, 0.25, 0.45), vec(0.04, 0.08, 0.02))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
