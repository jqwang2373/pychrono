import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

REST_LENGTH = 1.5
SPRING_COEF = 50.0
DAMPING_COEF = 1.0
MASS = 1.0
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


class LinearTsdaFunctor(chrono.ForceFunctor):
    def __init__(self):
        super().__init__()

    def evaluate(self, time, rest_length, length, velocity, link):
        return -SPRING_COEF * (length - rest_length) - DAMPING_COEF * velocity


def make_box(name, position, tint):
    body = chrono.ChBody()
    body.SetName(name)
    body.SetPos(position)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(1, 1, 1))
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeBox(0.45, 0.45, 0.45)
    shape.SetColor(tint)
    body.AddVisualShape(shape)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed anchor body")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    for x in (-1.0, 1.0):
        marker = chrono.ChVisualShapeSphere(0.10)
        marker.SetColor(color(0.08, 0.08, 0.08))
        ground.AddVisualShape(marker, chrono.ChFramed(vec(x, 0, 0)))
    system.AddBody(ground)

    built_in = make_box("built-in linear TSDA body", vec(-1, -3, 0), color(0.75, 0.08, 0.08))
    functor_body = make_box("functor linear TSDA body", vec(1, -3, 0), color(0.08, 0.20, 0.75))
    system.AddBody(built_in)
    system.AddBody(functor_body)

    spring_builtin = chrono.ChLinkTSDA()
    spring_builtin.SetName("built-in coefficient TSDA")
    spring_builtin.Initialize(built_in, ground, True, vec(0, 0, 0), vec(-1, 0, 0))
    spring_builtin.SetRestLength(REST_LENGTH)
    spring_builtin.SetSpringCoefficient(SPRING_COEF)
    spring_builtin.SetDampingCoefficient(DAMPING_COEF)
    spring_visual = chrono.ChVisualShapeSpring(0.05, 80, 15)
    spring_visual.SetColor(color(0.90, 0.18, 0.10))
    spring_builtin.AddVisualShape(spring_visual)
    system.AddLink(spring_builtin)

    force_functor = LinearTsdaFunctor()
    spring_functor = chrono.ChLinkTSDA()
    spring_functor.SetName("custom ForceFunctor TSDA")
    spring_functor.Initialize(functor_body, ground, True, vec(0, 0, 0), vec(1, 0, 0))
    spring_functor.SetRestLength(REST_LENGTH)
    spring_functor.RegisterForceFunctor(force_functor)
    functor_visual = chrono.ChVisualShapeSpring(0.05, 80, 15)
    functor_visual.SetColor(color(0.10, 0.25, 0.90))
    spring_functor.AddVisualShape(functor_visual)
    system.AddLink(spring_functor)

    return system, {
        "built_in": built_in,
        "functor_body": functor_body,
        "spring_builtin": spring_builtin,
        "spring_functor": spring_functor,
        "force_functor": force_functor,
    }


def diagnostics(system, items):
    b0 = items["built_in"]
    b1 = items["functor_body"]
    s0 = items["spring_builtin"]
    s1 = items["spring_functor"]
    return {
        "length0": s0.GetLength(),
        "length1": s1.GetLength(),
        "velocity0": s0.GetVelocity(),
        "velocity1": s1.GetVelocity(),
        "force0": s0.GetForce(),
        "force1": s1.GetForce(),
        "y0": b0.GetPos().y,
        "y1": b1.GetPos().y,
        "vy0": b0.GetPosDt().y,
        "vy1": b1.GetPosDt().y,
    }


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    data = diagnostics(system, items)
    print(
        f"t={system.GetChTime():.4f} rest={REST_LENGTH:.3f} k={SPRING_COEF:.3f} c={DAMPING_COEF:.3f} "
        f"lengths=({data['length0']:.6f},{data['length1']:.6f}) "
        f"velocities=({data['velocity0']:+.6f},{data['velocity1']:+.6f}) "
        f"forces=({data['force0']:+.6f},{data['force1']:+.6f}) "
        f"force_delta={data['force0'] - data['force1']:+.3e} "
        f"y=({data['y0']:+.6f},{data['y1']:+.6f}) vy=({data['vy0']:+.6f},{data['vy1']:+.6f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono ChLinkTSDA built-in vs ForceFunctor")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, -1.8, 6.0), vec(0, -1.6, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "built-in coefficients", vec(-1.75, -0.55, 0), color(0.65, 0.05, 0.05))
        chronoirr.drawLabel3D(vis, "custom ForceFunctor", vec(0.25, -0.55, 0), color(0.05, 0.15, 0.65))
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

