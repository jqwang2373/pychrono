import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "batch001_000003_06_nl2code_precise"

LENGTH = 0.8
MASS = 2.5
SPRING = 4000.0
DAMPING = 200.0
GRAVITY = 9.81
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor)

    body = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 0.02))
    body.SetPos(vec(LENGTH, 0, 0))
    body.GetVisualShape(0).SetColor(color(0.10, 0.30, 0.90))
    system.AddBody(body)

    spring = chrono.ChLinkTSDA()
    spring.Initialize(body, ground, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(SPRING)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 90, 12)
    spring_shape.SetColor(color(0.90, 0.20, 0.10))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    reference = chrono.ChBodyEasyBox(1.15 * LENGTH, 0.018, 0.018, 1000.0, True, False)
    reference.SetFixed(True)
    reference.SetPos(vec(0.5 * LENGTH, -0.16, 0))
    reference.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(reference)

    return system, {"body": body, "spring": spring}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    body = items["body"]
    spring = items["spring"]
    pos = body.GetPos()
    vel = body.GetPosDt()
    length = spring.GetLength()
    stretch = length - LENGTH
    force = spring.GetForce()
    speed = math.sqrt(vel.x * vel.x + vel.y * vel.y + vel.z * vel.z)
    print(
        f"variant={RECORD_VARIANT} t={system.GetChTime():.4f} length={length:.6f} stretch={stretch:+.6e} "
        f"spring_force={force:+.6f} pos=({pos.x:+.5f},{pos.y:+.5f},{pos.z:+.5f}) "
        f"speed={speed:.6f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono stiff spring pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 0.75, 2.4), vec(0.35, -0.20, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(
            vis,
            "ChLinkTSDA: F = -k(x-L0) - c*v",
            vec(-0.55, 0.35, 0),
            color(0.05, 0.05, 0.05),
        )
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
