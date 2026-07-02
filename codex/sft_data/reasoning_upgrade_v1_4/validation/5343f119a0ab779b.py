import argparse
import pychrono.core as chrono

LENGTH = 1.0
MASS = 1.0
STIFFNESS = 1000.0
DAMPING = 80.0
FORCE = 10.0
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed_ground_anchor")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    mass.SetName("orange_sliding_mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(LENGTH, 0.0, 0.0))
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

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("dark_anchor_marker")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor)

    rail = chrono.ChBodyEasyBox(1.3, 0.015, 0.015, 1000.0, True, False)
    rail.SetName("x_axis_guide_rail_visual")
    rail.SetFixed(True)
    rail.SetPos(vec(0.65, -0.14, 0.0))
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
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    displacement = pos.x - LENGTH
    static_reference = FORCE / STIFFNESS
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"displacement={displacement:+.6f} static_ref={static_reference:+.6f} "
        f"spring_length={spring.GetLength():.6f} spring_force={spring.GetForce():+.6f} "
        f"transverse=({pos.y:+.3e},{pos.z:+.3e}) vx={vel.x:+.6f}"
    )


if __name__ == "__main__":
    main()
