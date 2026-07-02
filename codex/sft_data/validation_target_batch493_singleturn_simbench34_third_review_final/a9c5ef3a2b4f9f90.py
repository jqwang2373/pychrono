import argparse
import math
import pychrono.core as chrono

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


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed_anchor")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    mass = chrono.ChBodyEasyBox(0.11, 0.11, 0.11, 1000.0, True, False)
    mass.SetName("orange_slider_box_mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(LENGTH + INITIAL_DISPLACEMENT, 0.0, 0.0))
    mass.SetPosDt(vec(INITIAL_VELOCITY, 0.0, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.90, 0.55, 0.05))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("x_axis_prismatic_guide")
    slider.Initialize(mass, ground, chrono.ChFramed(vec(LENGTH, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.SetName("coil_tsda_spring_damper")
    spring.Initialize(mass, ground, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.05, 80, 15)
    spring_shape.SetColor(color(0.10, 0.40, 0.85))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    anchor_marker = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor_marker.SetName("dark_spring_anchor_marker")
    anchor_marker.SetFixed(True)
    anchor_marker.SetPos(vec(0.0, 0.0, 0.0))
    anchor_marker.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor_marker)

    rail = chrono.ChBodyEasyBox(1.2, 0.015, 0.015, 1000.0, True, False)
    rail.SetName("thin_gray_guide_rail")
    rail.SetFixed(True)
    rail.SetPos(vec(0.55, -0.14, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    force = chrono.ChForce()
    force.SetF_x(chrono.ChFunctionConst(FORCE))
    mass.AddForce(force)

    return system, {"mass": mass, "spring": spring, "slider": slider}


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
    spring = objects["spring"]
    displacement = mass.GetPos().x - LENGTH
    exact = exact_displacement(system.GetChTime())
    print(
        f"api_graph_check=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"body_shape={BODY_SHAPE} displacement={displacement:+.8f} exact={exact:+.8f} "
        f"error={displacement - exact:+.3e} velocity={mass.GetPosDt().x:+.8f} "
        f"spring_length={spring.GetLength():.6f} spring_force={spring.GetForce():+.6f}"
    )


if __name__ == "__main__":
    main()
