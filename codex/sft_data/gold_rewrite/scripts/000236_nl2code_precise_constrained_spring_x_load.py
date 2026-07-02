import argparse

import pychrono.core as chrono

RECORD_VARIANT = "precise"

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


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(LENGTH, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.90, 0.55, 0.05))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.Initialize(mass, ground, chrono.ChFramed(vec(LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.Initialize(mass, ground, True, vec(0, 0, 0), vec(0, 0, 0))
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

    rail = chrono.ChBodyEasyBox(1.3, 0.015, 0.015, 1000.0, True, False)
    rail.SetFixed(True)
    rail.SetPos(vec(0.65, -0.14, 0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    force = chrono.ChForce()
    force.SetF_x(chrono.ChFunctionConst(FORCE))
    mass.AddForce(force)
    return system, {"mass": mass, "spring": spring, "slider": slider}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    mass = items["mass"]
    spring = items["spring"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    displacement = pos.x - LENGTH
    static_reference = FORCE / STIFFNESS
    print(
        f"t={system.GetChTime():.4f} displacement={displacement:+.6f} "
        f"static_ref={static_reference:+.6f} spring_length={spring.GetLength():.6f} "
        f"spring_force={spring.GetForce():+.6f} transverse=({pos.y:+.3e},{pos.z:+.3e}) "
        f"vx={vel.x:+.6f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono constrained spring with constant load")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.8, 0.55, 2.2), vec(0.55, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "prismatic guide locks transverse coordinates", vec(0.15, 0.24, 0), color(0.05, 0.05, 0.05))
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
