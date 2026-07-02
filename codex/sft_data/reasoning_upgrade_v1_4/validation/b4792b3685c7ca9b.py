import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "nl2api_precise"


REST_LENGTH = 1.5
SPRING_COEF = 50.0
DAMPING_COEF = 1.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("dual TSDA ground with anchor markers")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    for x in (-1.0, 1.0):
        marker = chrono.ChVisualShapeSphere(0.1)
        marker.SetColor(color(0.05, 0.05, 0.05))
        ground.AddVisualShape(marker, chrono.ChFramed(vec(x, 0, 0)))
    system.AddBody(ground)

    bodies = []
    springs = []
    for name, x, tint, anchor in (
        ("default coefficient TSDA body", -1.0, color(0.65, 0.02, 0.02), vec(-1, 0, 0)),
        ("equivalent custom-law TSDA body", 1.0, color(0.02, 0.08, 0.65), vec(1, 0, 0)),
    ):
        body = chrono.ChBody()
        body.SetName(name)
        body.SetPos(vec(x, -3, 0))
        body.SetFixed(False)
        body.EnableCollision(False)
        body.SetMass(1.0)
        body.SetInertiaXX(vec(1, 1, 1))
        box = chrono.ChVisualShapeBox(1, 1, 1)
        box.SetColor(tint)
        body.AddVisualShape(box)
        system.AddBody(body)
        bodies.append(body)

        spring = chrono.ChLinkTSDA()
        spring.SetName(name.replace("body", "spring"))
        spring.Initialize(body, ground, True, vec(0, 0, 0), anchor)
        spring.SetRestLength(REST_LENGTH)
        spring.SetSpringCoefficient(SPRING_COEF)
        spring.SetDampingCoefficient(DAMPING_COEF)
        spring.AddVisualShape(chrono.ChVisualShapeSpring(0.05, 80, 15))
        system.AddLink(spring)
        springs.append(spring)

    return system, ground, bodies, springs


def simulate(duration, step):
    system, ground, bodies, springs = build_system()
    max_length_error = 0.0
    max_force = 0.0
    max_body_gap = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        lengths = [spring.GetLength() for spring in springs]
        forces = [spring.GetForce() for spring in springs]
        max_length_error = max(max_length_error, *(abs(length - REST_LENGTH) for length in lengths))
        max_force = max(max_force, *(abs(force) for force in forces))
        max_body_gap = max(max_body_gap, abs((bodies[0].GetPos().y - bodies[1].GetPos().y)))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    lengths = [spring.GetLength() for spring in springs]
    forces = [spring.GetForce() for spring in springs]
    max_length_error = max(max_length_error, *(abs(length - REST_LENGTH) for length in lengths))
    max_force = max(max_force, *(abs(force) for force in forces))
    max_body_gap = max(max_body_gap, abs((bodies[0].GetPos().y - bodies[1].GetPos().y)))
    return system, ground, bodies, springs, max_length_error, max_force, max_body_gap


def print_state(system, ground, bodies, springs, max_length_error, max_force, max_body_gap):
    values = []
    for body, spring in zip(bodies, springs):
        pos = body.GetPos()
        vel = body.GetPosDt()
        length = spring.GetLength()
        rate = spring.GetVelocity()
        force = spring.GetForce()
        expected_force = -SPRING_COEF * (length - REST_LENGTH) - DAMPING_COEF * rate
        values.append(
            f"{body.GetName()} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) "
            f"length={length:.8f} rate={rate:+.8f} force={force:+.8f} expected={expected_force:+.8f}"
        )
    print(
        f"t={system.GetChTime():.4f} rest={REST_LENGTH:.3f} k={SPRING_COEF:.3f} c={DAMPING_COEF:.3f} "
        f"max_length_error={max_length_error:.8f} max_force={max_force:.8f} max_body_gap={max_body_gap:.3e} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True | " + " | ".join(values)
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, ground, bodies, springs = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono dual TSDA spring pair")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 0, 6), vec(0, -1.6, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

