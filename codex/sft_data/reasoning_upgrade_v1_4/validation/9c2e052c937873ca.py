import argparse

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

MASS = 5.0
STIFFNESS = 5000.0
DAMPING = 80.0
LOAD = 1.0
STEP = 0.001
RAIL_POS = chrono.ChVector3d(0.07, -0.13, 0.0)


class NonlinearCoordinateSpring(chrono.ForceFunctor):
    def __init__(self):
        super().__init__()

    def evaluate(self, time, rest_length, length, vel, link):
        u = length - rest_length
        return nonlinear_force(u, vel)


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def nonlinear_force(u, v):
    return -(0.1 * STIFFNESS * u + STIFFNESS * u**3 + DAMPING * v)


def rail_local(world_point):
    return vec(world_point.x - RAIL_POS.x, world_point.y - RAIL_POS.y, world_point.z - RAIL_POS.z)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    rail = chrono.ChBodyEasyBox(0.22, 0.012, 0.012, 1000.0, True, False)
    rail.SetName("visible fixed x guide rail")
    rail.SetFixed(True)
    rail.SetPos(RAIL_POS)
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    mass = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    mass.SetName("nonlinear coordinate mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(0.0, 0.0, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("x axis prismatic guide")
    slider.Initialize(mass, rail, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.SetName("physical nonlinear coordinate TSDA")
    spring.Initialize(mass, rail, True, vec(0.0, 0.0, 0.0), rail_local(vec(0.0, 0.0, 0.0)))
    spring.SetRestLength(0.0)
    spring._force_functor = NonlinearCoordinateSpring()
    spring.RegisterForceFunctor(spring._force_functor)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 80, 10)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    load = chrono.ChForce()
    load.SetF_x(chrono.ChFunctionConst(LOAD))
    mass.AddForce(load)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.SetName("offset zero force coil visual")
    visual_spring.Initialize(mass, rail, True, vec(0.0, 0.13, 0.0), rail_local(vec(0.0, 0.38, 0.0)))
    visual_spring.SetRestLength(0.25)
    visual_spring.SetSpringCoefficient(0.0)
    visual_spring.SetDampingCoefficient(0.0)
    visual_shape = chrono.ChVisualShapeSpring(0.045, 90, 10)
    visual_shape.SetColor(color(0.85, 0.18, 0.12))
    visual_spring.AddVisualShape(visual_shape)
    system.AddLink(visual_spring)
    system.DoAssembly(0)
    return system, {"rail": rail, "mass": mass, "slider": slider, "spring": spring, "visual_spring": visual_spring, "load": load}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    spring = items["spring"]
    visual_spring = items["visual_spring"]
    x = mass.GetPos().x
    vx = mass.GetPosDt().x
    analytic = nonlinear_force(x, vx)
    reported = spring.GetForce()
    print(
        f"t={system.GetChTime():.4f} x={x:+.8f} vx={vx:+.8f} spring_length={spring.GetLength():+.8f} "
        f"spring_force_reported={reported:+.8f} analytic_force={analytic:+.8f} force_error={reported - analytic:+.3e} "
        f"load={LOAD:+.1f} force_balance_x={analytic + LOAD:+.6f} k_linear={0.1 * STIFFNESS:.1f} "
        f"k_cubic={STIFFNESS:.1f} damping={DAMPING:.1f} visual_spring_length={visual_spring.GetLength():+.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links={system.GetNumLinks()} slider=ChLinkLockPrismatic "
        f"spring=ChLinkTSDA force_functor=NonlinearCoordinateSpring all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono nonlinear coordinate spring")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.10, 0.28, 0.62), vec(0.05, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    print_state(system, items)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
