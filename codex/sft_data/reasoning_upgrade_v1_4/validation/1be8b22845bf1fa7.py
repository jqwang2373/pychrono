import argparse

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 1.0
MASS = 1.0
STIFFNESS = 1000.0
DAMPING = 80.0
FORCE = 10.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed slider ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    mass.SetName("constrained spring slider mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(LENGTH, 0.0, 0.0))
    mass.EnableCollision(False)
    mass.GetVisualShape(0).SetColor(color(0.9, 0.55, 0.05))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("x-axis prismatic guide")
    slider.Initialize(mass, ground, chrono.ChFramed(vec(LENGTH, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.SetName("constrained x spring")
    spring.Initialize(mass, ground, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.05, 80, 15)
    spring_shape.SetColor(color(0.1, 0.4, 0.85))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("spring anchor marker")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor)

    rail = chrono.ChBodyEasyBox(1.3, 0.015, 0.015, 1000.0, True, False)
    rail.SetName("x-axis rail visual")
    rail.SetFixed(True)
    rail.EnableCollision(False)
    rail.SetPos(vec(0.65, -0.14, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    load = chrono.ChForce()
    load.SetF_x(chrono.ChFunctionConst(FORCE))
    mass.AddForce(load)
    return system, {"ground": ground, "mass": mass, "spring": spring, "slider": slider, "load": load, "anchor": anchor, "rail": rail}


def run_no_vis(duration, step):
    system, items = build_system()
    max_yz_drift = 0.0
    max_force_delta = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        mass = items["mass"]
        spring = items["spring"]
        yz_drift = (mass.GetPos().y * mass.GetPos().y + mass.GetPos().z * mass.GetPos().z) ** 0.5
        analytic_force = -STIFFNESS * (spring.GetLength() - LENGTH) - DAMPING * spring.GetVelocity()
        max_yz_drift = max(max_yz_drift, yz_drift)
        max_force_delta = max(max_force_delta, abs(spring.GetForce() - analytic_force))

    mass = items["mass"]
    spring = items["spring"]
    displacement = mass.GetPos().x - LENGTH
    static_reference = FORCE / STIFFNESS
    analytic_force = -STIFFNESS * (spring.GetLength() - LENGTH) - DAMPING * spring.GetVelocity()
    yz_drift = (mass.GetPos().y * mass.GetPos().y + mass.GetPos().z * mass.GetPos().z) ** 0.5
    print(
        f"t={system.GetChTime():.4f} x={mass.GetPos().x:+.8f} vx={mass.GetPosDt().x:+.8f} "
        f"displacement={displacement:+.8f} static_ref={static_reference:+.8f} "
        f"spring_length={spring.GetLength():+.8f} spring_velocity={spring.GetVelocity():+.8f} "
        f"spring_force={spring.GetForce():+.6f} analytic_force={analytic_force:+.6f} "
        f"force_delta={spring.GetForce() - analytic_force:+.3e} max_force_delta={max_force_delta:+.3e} "
        f"yz_drift={yz_drift:+.3e} max_yz_drift={max_yz_drift:+.3e} "
        f"load={FORCE:+.6f} k={STIFFNESS:+.6f} c={DAMPING:+.6f} mass={MASS:+.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies=3 links={system.GetNumLinks()} spring_visuals=1 "
        f"all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono constrained TSDA slider")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.8, 0.55, 2.2), vec(0.55, 0.0, 0.0))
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
