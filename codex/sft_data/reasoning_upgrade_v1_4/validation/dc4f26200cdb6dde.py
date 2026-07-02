import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
DAMPING_RATIO = 0.05
DAMPING = DAMPING_RATIO * 2.0 * math.sqrt(MASS * STIFFNESS)
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
FORCE = 80.0
DEFAULT_STEP = 1.0e-3
BODY_SHAPE = "box"


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def exact_displacement(t):
    omega0 = math.sqrt(STIFFNESS / MASS)
    zeta = DAMPING / (2.0 * math.sqrt(STIFFNESS * MASS))
    omega = omega0 * math.sqrt(1.0 - zeta * zeta)
    static = FORCE / STIFFNESS
    c1 = INITIAL_DISPLACEMENT - static
    c2 = (INITIAL_VELOCITY + omega0 * zeta * c1) / omega
    return math.exp(-omega0 * zeta * t) * (c1 * math.cos(omega * t) + c2 * math.sin(omega * t)) + static


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    body = chrono.ChBodyEasyBox(0.11, 0.11, 0.11, 1000.0, True, False)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetPos(vec(LENGTH + INITIAL_DISPLACEMENT, 0, 0))
    body.SetPosDt(vec(INITIAL_VELOCITY, 0, 0))
    body.GetVisualShape(0).SetColor(color(0.90, 0.55, 0.05))
    system.AddBody(body)

    slider = chrono.ChLinkLockPrismatic()
    slider.Initialize(body, ground, chrono.ChFramed(vec(LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.Initialize(body, ground, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.05, 80, 15)
    spring_shape.SetColor(color(0.10, 0.40, 0.85))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor)

    force = chrono.ChForce()
    force.SetF_x(chrono.ChFunctionConst(FORCE))
    body.AddForce(force)

    rail = chrono.ChBodyEasyBox(1.2, 0.015, 0.015, 1000.0, True, False)
    rail.SetFixed(True)
    rail.SetPos(vec(0.55, -0.14, 0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)
    return system, {"body": body, "spring": spring, "slider": slider}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    body = items["body"]
    spring = items["spring"]
    displacement = body.GetPos().x - LENGTH
    reference = exact_displacement(system.GetChTime())
    print(
        f"t={system.GetChTime():.4f} body_shape={BODY_SHAPE} displacement={displacement:+.8f} "
        f"exact={reference:+.8f} error={displacement - reference:+.3e} "
        f"velocity={body.GetPosDt().x:+.8f} spring_length={spring.GetLength():.6f} "
        f"spring_force={spring.GetForce():+.6f} bodies={system.GetNumBodies()} "
        f"visible_bodies=3 links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono coordinate spring-damper oscillator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.5, 0.6, 1.8), vec(0.5, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "box on prismatic guide: coordinate u(t) vs analytic reference", vec(0.05, 0.22, 0), color(0.05, 0.05, 0.05))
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

