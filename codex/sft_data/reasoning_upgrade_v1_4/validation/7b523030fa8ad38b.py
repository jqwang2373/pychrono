import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 1.0
WIDTH = 0.1
DENSITY = 1000.0
GRAVITY = 9.81
BASE_OFFSET_X = 0.5
INITIAL_Q = 0.0
INITIAL_QD = 0.0
STEP = 0.0005


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def link_mass():
    return DENSITY * LENGTH * WIDTH * WIDTH


def inertia_about_pivot_z():
    mass = link_mass()
    inertia_com_z = mass * (LENGTH * LENGTH + WIDTH * WIDTH) / 12.0
    return inertia_com_z + mass * (0.5 * LENGTH) ** 2


def pendulum_rhs(q, qd):
    coeff = link_mass() * GRAVITY * 0.5 * LENGTH / inertia_about_pivot_z()
    return qd, -coeff * math.cos(q)


def scalar_step(q, qd, h):
    k1q, k1v = pendulum_rhs(q, qd)
    k2q, k2v = pendulum_rhs(q + 0.5 * h * k1q, qd + 0.5 * h * k1v)
    k3q, k3v = pendulum_rhs(q + 0.5 * h * k2q, qd + 0.5 * h * k2v)
    k4q, k4v = pendulum_rhs(q + h * k3q, qd + h * k3v)
    q_new = q + h * (k1q + 2.0 * k2q + 2.0 * k3q + k4q) / 6.0
    qd_new = qd + h * (k1v + 2.0 * k2v + 2.0 * k3v + k4v) / 6.0
    return q_new, qd_new


def scalar_integrate(duration, step):
    q = INITIAL_Q
    qd = INITIAL_QD
    time = 0.0
    while time < duration - 1.0e-14:
        h = min(step, duration - time)
        q, qd = scalar_step(q, qd, h)
        time += h
    return q, qd


def add_link_markers(body):
    for local, tint in (
        (chrono.ChVector3d(-0.5 * LENGTH, 0, 0), color(0.04, 0.04, 0.045)),
        (chrono.ChVector3d(0, 0, 0), color(0.10, 0.10, 0.10)),
        (chrono.ChVector3d(0.5 * LENGTH, 0, 0), color(0.95, 0.56, 0.08)),
    ):
        marker = chrono.ChVisualShapeSphere(0.040)
        marker.SetColor(tint)
        body.AddVisualShape(marker, chrono.ChFramed(local))


def make_ground(system, pivot):
    ground = chrono.ChBody()
    ground.SetName("one-link revolute base")
    ground.SetFixed(True)
    ground.EnableCollision(False)

    rail = chrono.ChVisualShapeBox(1.65, 0.055, 0.055)
    rail.SetColor(color(0.44, 0.44, 0.46))
    ground.AddVisualShape(rail, chrono.ChFramed(chrono.ChVector3d(BASE_OFFSET_X + 0.25, -0.13, 0)))

    base_marker = chrono.ChVisualShapeSphere(0.036)
    base_marker.SetColor(color(0.50, 0.50, 0.52))
    ground.AddVisualShape(base_marker, chrono.ChFramed(chrono.ChVector3d(0, 0, 0)))

    pivot_sphere = chrono.ChVisualShapeSphere(0.060)
    pivot_sphere.SetColor(color(0.04, 0.04, 0.045))
    ground.AddVisualShape(pivot_sphere, chrono.ChFramed(pivot))
    system.AddBody(ground)
    return ground


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -GRAVITY, 0))

    pivot = chrono.ChVector3d(BASE_OFFSET_X, 0, 0)
    ground = make_ground(system, pivot)

    com = pivot + chrono.ChVector3d(0.5 * LENGTH * math.cos(INITIAL_Q), 0.5 * LENGTH * math.sin(INITIAL_Q), 0)
    link = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, DENSITY, True, False)
    link.SetName("one-link revolute body")
    link.EnableCollision(False)
    link.SetPos(com)
    link.SetRot(chrono.QuatFromAngleZ(INITIAL_Q))
    link.SetAngVelParent(chrono.ChVector3d(0, 0, INITIAL_QD))
    link.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    add_link_markers(link)
    system.AddBody(link)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("base revolute z joint")
    joint.Initialize(link, ground, chrono.ChFramed(pivot, chrono.QUNIT))
    system.AddLink(joint)
    system.DoAssembly(0)
    return system, {"ground": ground, "link": link, "joint": joint, "pivot": pivot}


def link_angle(items):
    return items["link"].GetRot().GetCardanAnglesXYZ().z


def pivot_error(items):
    current = items["link"].TransformPointLocalToParent(chrono.ChVector3d(-0.5 * LENGTH, 0, 0))
    return (current - items["pivot"]).Length()


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    q_ref, qd_ref = scalar_integrate(system.GetChTime(), STEP)
    q = link_angle(items)
    qd = items["link"].GetAngVelParent().z
    tip = items["link"].TransformPointLocalToParent(chrono.ChVector3d(0.5 * LENGTH, 0, 0))
    print(
        f"t={system.GetChTime():.4f} q={q:+.9f} q_ref={q_ref:+.9f} "
        f"q_error={q - q_ref:+.3e} qd={qd:+.8f} qd_ref={qd_ref:+.8f} "
        f"tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f}) pivot_error={pivot_error(items):.3e} "
        f"mass={link_mass():.6f} inertia_pivot_z={inertia_about_pivot_z():.6f} "
        f"gravity=(+0.000,-9.810,+0.000) joint=ChLinkLockRevolute axis=z "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links=1 all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono one-link revolute tree")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.55, -1.65, 1.15), chrono.ChVector3d(0.55, -0.25, 0.0))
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
