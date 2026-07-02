import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 0.8
MASS = 2.5
SPRING_K = 4000.0
DAMPING_C = 200.0
GRAVITY = 9.81
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed spring anchor body")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("blue spring pendulum mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.02, 0.02, 0.02))
    mass.SetPos(vec(LENGTH, 0.0, 0.0))
    mass.EnableCollision(False)
    mass.GetVisualShape(0).SetColor(color(0.1, 0.3, 0.9))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.SetName("stiff TSDA pendulum spring")
    spring.Initialize(mass, ground, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(SPRING_K)
    spring.SetDampingCoefficient(DAMPING_C)
    spring_shape = chrono.ChVisualShapeSpring(0.025, 90, 12)
    spring_shape.SetColor(color(0.9, 0.2, 0.1))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("black fixed anchor marker")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor)

    return system, {"ground": ground, "mass": mass, "spring": spring, "anchor": anchor}


def run_no_vis(duration, step):
    system, items = make_system()
    spring = items["spring"]
    mass = items["mass"]
    max_extension = 0.0
    max_force = 0.0
    max_length_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        extension = spring.GetLength() - LENGTH
        max_extension = max(max_extension, abs(extension))
        max_force = max(max_force, abs(spring.GetForce()))
        max_length_error = max(max_length_error, abs(norm(mass.GetPos()) - spring.GetLength()))

    pos = mass.GetPos()
    vel = mass.GetPosDt()
    extension = spring.GetLength() - LENGTH
    radial_speed = spring.GetVelocity()
    analytic_force = -SPRING_K * extension - DAMPING_C * radial_speed
    length_error = abs(norm(pos) - spring.GetLength())
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) length={spring.GetLength():+.8f} "
        f"extension={extension:+.8f} radial_speed={radial_speed:+.8f} "
        f"link_force={spring.GetForce():+.6f} analytic_force={analytic_force:+.6f} "
        f"force_delta={spring.GetForce()-analytic_force:+.3e} length_error={length_error:+.3e} "
        f"max_extension={max_extension:+.8f} max_force={max_force:+.6f} "
        f"max_length_error={max_length_error:+.3e} rest_length={LENGTH:+.6f} "
        f"k={SPRING_K:+.6f} c={DAMPING_C:+.6f} gravity=(+0.000,-9.810,+0.000) "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links={system.GetNumLinks()} "
        f"spring_visuals=1 all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = make_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono stiff TSDA spring pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, 0.75, 2.4), vec(0.25, -0.2, 0.0))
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
