import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"


LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
DAMPING_RATIO = 0.05
DAMPING = DAMPING_RATIO * 2.0 * math.sqrt(MASS * STIFFNESS)
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
FORCE = 80.0
STEP = 1.0e-3


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def exact_displacement(t):
    omega0 = math.sqrt(STIFFNESS / MASS)
    zeta = DAMPING / (2.0 * math.sqrt(STIFFNESS * MASS))
    omega = omega0 * math.sqrt(1.0 - zeta**2)
    static_displacement = FORCE / STIFFNESS
    c1 = INITIAL_DISPLACEMENT - static_displacement
    c2 = (INITIAL_VELOCITY + omega0 * zeta * c1) / omega
    return math.exp(-omega0 * zeta * t) * (c1 * math.cos(omega * t) + c2 * math.sin(omega * t)) + static_displacement


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("spring slider ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    rail = chrono.ChBodyEasyBox(1.2, 0.015, 0.015, 1000, True, False)
    rail.SetName("x slider guide rail")
    rail.SetFixed(True)
    rail.SetPos(vec(0.55, -0.14, 0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    anchor = chrono.ChBodyEasySphere(0.04, 1000, True, False)
    anchor.SetName("spring anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor)

    body = chrono.ChBodyEasyBox(0.11, 0.11, 0.11, 1000, True, False)
    body.SetName("forced slider mass")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetPos(vec(LENGTH + INITIAL_DISPLACEMENT, 0, 0))
    body.SetPosDt(vec(INITIAL_VELOCITY, 0, 0))
    body.GetVisualShape(0).SetColor(color(0.9, 0.55, 0.05))
    system.AddBody(body)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("x-axis prismatic guide")
    slider.Initialize(body, ground, chrono.ChFramed(vec(LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.SetName("coordinate spring damper with coil visual")
    spring.Initialize(body, ground, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.05, 80, 15)
    spring_shape.SetColor(color(0.1, 0.4, 0.85))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    force = chrono.ChForce()
    force.SetF_x(chrono.ChFunctionConst(FORCE))
    body.AddForce(force)
    return system, body, spring, slider


def simulate(duration, step):
    system, body, spring, slider = build_system()
    max_abs_error = 0.0
    max_speed = abs(body.GetPosDt().x)
    min_u = body.GetPos().x - LENGTH
    max_u = min_u
    while system.GetChTime() < duration - 1.0e-14:
        u = body.GetPos().x - LENGTH
        max_abs_error = max(max_abs_error, abs(u - exact_displacement(system.GetChTime())))
        max_speed = max(max_speed, abs(body.GetPosDt().x))
        min_u = min(min_u, u)
        max_u = max(max_u, u)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    u = body.GetPos().x - LENGTH
    max_abs_error = max(max_abs_error, abs(u - exact_displacement(system.GetChTime())))
    max_speed = max(max_speed, abs(body.GetPosDt().x))
    min_u = min(min_u, u)
    max_u = max(max_u, u)
    return system, body, spring, slider, max_abs_error, max_speed, min_u, max_u


def print_state(system, body, spring, slider, max_abs_error, max_speed, min_u, max_u):
    displacement = body.GetPos().x - LENGTH
    reference = exact_displacement(system.GetChTime())
    velocity = body.GetPosDt().x
    spring_force = -STIFFNESS * (spring.GetLength() - LENGTH) - DAMPING * spring.GetVelocity()
    print(
        f"t={system.GetChTime():.4f} u={displacement:+.8f} exact={reference:+.8f} error={displacement - reference:+.3e} "
        f"max_abs_error={max_abs_error:+.3e} velocity={velocity:+.8f} max_speed={max_speed:+.8f} "
        f"spring_length={spring.GetLength():+.8f} extension={spring.GetLength() - LENGTH:+.8f} spring_force={spring_force:+.8f} "
        f"min_u={min_u:+.8f} max_u={max_u:+.8f} mass={MASS:.3f} k={STIFFNESS:.1f} c={DAMPING:.6f} force={FORCE:.1f} "
        f"bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, body, spring, slider = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono coordinate spring-damper slider")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.5, 0.6, 1.8), vec(0.5, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
