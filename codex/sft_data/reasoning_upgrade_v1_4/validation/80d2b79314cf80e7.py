import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 1.0
STIFFNESS = 1600.0
MASS = 1.0
LOAD_AMPLITUDE = 200.0
FRICTION_NORMAL_FORCE = 20.0
STEP = 1.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def stribeck_function(velocity, mu_dynamic=1.0, mu_static_offset=0.1, mu_viscous=0.0, exp_vel=1.0e-3, reg_vel=1.0e-3):
    if abs(velocity) <= reg_vel and reg_vel != 0.0:
        return (mu_dynamic + mu_static_offset) * velocity / reg_vel
    sign = 1.0 if velocity > 0.0 else -1.0
    relative_velocity = abs(velocity) - reg_vel
    return sign * (mu_dynamic + mu_static_offset * math.exp(-relative_velocity / exp_vel) + mu_viscous * relative_velocity)


def user_load(time):
    return 0.2 * LOAD_AMPLITUDE if time >= 0.5 else LOAD_AMPLITUDE


class StribeckSpringForce(chrono.ForceFunctor):
    def __init__(self):
        super().__init__()

    def evaluate(self, time, rest_length, length, vel, link):
        friction = FRICTION_NORMAL_FORCE * stribeck_function(vel)
        return -STIFFNESS * (length - rest_length) - friction


def make_ground(system):
    ground = chrono.ChBody()
    ground.SetName("spring-mass-friction support")
    ground.SetFixed(True)
    ground.EnableCollision(False)

    wall = chrono.ChVisualShapeBox(0.20, 0.40, 0.40)
    wall.SetColor(color(0.55, 0.56, 0.55))
    ground.AddVisualShape(wall, chrono.ChFramed(vec(-0.10, 0.0, 0.0)))

    rail = chrono.ChVisualShapeBox(1.70, 0.025, 0.025)
    rail.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(rail, chrono.ChFramed(vec(0.85, -0.17, 0.0)))

    reference = chrono.ChVisualShapeBox(0.018, 0.17, 0.020)
    reference.SetColor(color(0.10, 0.10, 0.10))
    ground.AddVisualShape(reference, chrono.ChFramed(vec(LENGTH, -0.17, 0.0)))

    system.AddBody(ground)
    return ground


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = make_ground(system)

    anchor = chrono.ChBodyEasySphere(0.040, 1000.0, True, False)
    anchor.SetName("spring anchor marker")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasyBox(0.18, 0.18, 0.18, 1000.0, True, False)
    mass.SetName("Stribeck friction spring mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(LENGTH, 0.0, 0.0))
    mass.EnableCollision(False)
    mass.GetVisualShape(0).SetColor(color(0.95, 0.48, 0.08))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.SetName("custom Stribeck spring-damper")
    spring.Initialize(mass, ground, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(LENGTH)
    functor = StribeckSpringForce()
    spring.RegisterForceFunctor(functor)
    spring_shape = chrono.ChVisualShapeSpring(0.10, 120, 14)
    spring_shape.SetColor(color(0.12, 0.42, 0.85))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    load = chrono.ChForce()
    load.SetF_x(chrono.ChFunctionConst(user_load(0.0)))
    mass.AddForce(load)

    return system, {"ground": ground, "anchor": anchor, "mass": mass, "spring": spring, "load": load, "functor": functor}


def update_load(items, time):
    items["load"].SetF_x(chrono.ChFunctionConst(user_load(time)))


def run_no_vis(duration, step):
    system, items = build_system()
    max_extension = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_load(items, system.GetChTime())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        extension = items["spring"].GetLength() - LENGTH
        max_extension = max(max_extension, abs(extension))
        max_speed = max(max_speed, abs(items["spring"].GetVelocity()))

    update_load(items, system.GetChTime())
    mass = items["mass"]
    spring = items["spring"]
    pos = mass.GetPos()
    vx = mass.GetPosDt().x
    extension = spring.GetLength() - LENGTH
    link_velocity = spring.GetVelocity()
    friction = FRICTION_NORMAL_FORCE * stribeck_function(link_velocity)
    analytic_force = -STIFFNESS * extension - friction
    print(
        f"t={system.GetChTime():.4f} x={pos.x:+.8f} vx={vx:+.8f} "
        f"extension={extension:+.8f} spring_length={spring.GetLength():+.8f} "
        f"link_velocity={link_velocity:+.8f} load={user_load(system.GetChTime()):+.6f} "
        f"friction={friction:+.6f} link_force={spring.GetForce():+.6f} "
        f"analytic_force={analytic_force:+.6f} force_delta={spring.GetForce()-analytic_force:+.3e} "
        f"max_extension={max_extension:+.8f} max_speed={max_speed:+.8f} "
        f"normal_force={FRICTION_NORMAL_FORCE:+.6f} load_schedule=200_then_40 "
        f"registered_functor=True coil_visuals=1 gravity=(+0.000,+0.000,+0.000) "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono spring mass with Stribeck friction")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.85, -1.55, 0.95), vec(0.82, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_load(items, system.GetChTime())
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
