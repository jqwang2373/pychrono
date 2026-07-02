import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
DAMPING = 8.0
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
FORCE_X = 80.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def exact_displacement(time):
    omega0 = math.sqrt(STIFFNESS / MASS)
    zeta = DAMPING / (2.0 * math.sqrt(STIFFNESS * MASS))
    omega_d = omega0 * math.sqrt(max(0.0, 1.0 - zeta * zeta))
    static_u = FORCE_X / STIFFNESS
    c1 = INITIAL_DISPLACEMENT - static_u
    c2 = (INITIAL_VELOCITY + omega0 * zeta * c1) / omega_d
    return math.exp(-omega0 * zeta * time) * (c1 * math.cos(omega_d * time) + c2 * math.sin(omega_d * time)) + static_u


def exact_velocity(time):
    h = 1.0e-6
    return (exact_displacement(time + h) - exact_displacement(time - h)) / (2.0 * h)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("coordinate spring fixed ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    mass.SetName("coordinate spring guided mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(LENGTH + INITIAL_DISPLACEMENT, 0.0, 0.0))
    mass.SetPosDt(vec(INITIAL_VELOCITY, 0.0, 0.0))
    mass.EnableCollision(False)
    mass.GetVisualShape(0).SetColor(color(0.10, 0.36, 0.90))
    system.AddBody(mass)

    guide = chrono.ChLinkLockPrismatic()
    guide.SetName("x coordinate guide")
    guide.Initialize(mass, ground, chrono.ChFramed(vec(LENGTH, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(guide)

    spring = chrono.ChLinkTSDA()
    spring.SetName("coordinate spring damper")
    spring.Initialize(mass, ground, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.052, 90, 14)
    spring_shape.SetColor(color(0.86, 0.18, 0.10))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("spring anchor marker")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    system.AddBody(anchor)

    rail = chrono.ChBodyEasyBox(1.2, 0.015, 0.015, 1000.0, True, False)
    rail.SetName("coordinate rail visual")
    rail.SetFixed(True)
    rail.EnableCollision(False)
    rail.SetPos(vec(0.55, -0.14, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    load = chrono.ChForce()
    load.SetF_x(chrono.ChFunctionConst(FORCE_X))
    mass.AddForce(load)
    return system, {"mass": mass, "spring": spring, "guide": guide, "load": load, "anchor": anchor, "rail": rail}


def run_no_vis(duration, step):
    system, items = build_system()
    mass = items["mass"]
    spring = items["spring"]
    max_abs_u_error = 0.0
    max_force_delta = 0.0
    max_yz_drift = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        displacement = mass.GetPos().x - LENGTH
        max_abs_u_error = max(max_abs_u_error, abs(displacement - exact_displacement(system.GetChTime())))
        analytic_force = -STIFFNESS * (spring.GetLength() - LENGTH) - DAMPING * spring.GetVelocity()
        max_force_delta = max(max_force_delta, abs(spring.GetForce() - analytic_force))
        max_yz_drift = max(max_yz_drift, (mass.GetPos().y * mass.GetPos().y + mass.GetPos().z * mass.GetPos().z) ** 0.5)

    displacement = mass.GetPos().x - LENGTH
    velocity = mass.GetPosDt().x
    exact_u = exact_displacement(system.GetChTime())
    exact_v = exact_velocity(system.GetChTime())
    analytic_force = -STIFFNESS * (spring.GetLength() - LENGTH) - DAMPING * spring.GetVelocity()
    zeta = DAMPING / (2.0 * math.sqrt(STIFFNESS * MASS))
    omega_d = math.sqrt(STIFFNESS / MASS) * math.sqrt(max(0.0, 1.0 - zeta * zeta))
    yz_drift = (mass.GetPos().y * mass.GetPos().y + mass.GetPos().z * mass.GetPos().z) ** 0.5
    print(
        f"t={system.GetChTime():.4f} u={displacement:+.8f} v={velocity:+.8f} "
        f"exact_u={exact_u:+.8f} exact_v={exact_v:+.8f} "
        f"u_error={displacement - exact_u:+.3e} v_error={velocity - exact_v:+.3e} "
        f"max_abs_u_error={max_abs_u_error:+.3e} spring_length={spring.GetLength():+.8f} "
        f"spring_velocity={spring.GetVelocity():+.8f} spring_force={spring.GetForce():+.6f} "
        f"analytic_force={analytic_force:+.6f} force_delta={spring.GetForce() - analytic_force:+.3e} "
        f"max_force_delta={max_force_delta:+.3e} static_u={FORCE_X / STIFFNESS:+.8f} "
        f"zeta={zeta:+.6f} omega_d={omega_d:+.6f} yz_drift={yz_drift:+.3e} max_yz_drift={max_yz_drift:+.3e} "
        f"load={FORCE_X:+.6f} k={STIFFNESS:+.6f} c={DAMPING:+.6f} mass={MASS:+.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies=3 links={system.GetNumLinks()} spring_visuals=1 "
        f"all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono coordinate spring damper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.5, 0.6, 1.8), vec(0.5, 0.0, 0.0))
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
