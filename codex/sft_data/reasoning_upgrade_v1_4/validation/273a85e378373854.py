import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 0.5
WIDTH = 0.1
DENSITY = 1000.0
GRAVITY = 9.81
INITIAL_Q = -0.5 * math.pi
INITIAL_QD = 0.0
STEP = 1.0e-3


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def link_mass():
    return DENSITY * LENGTH * WIDTH * WIDTH


def inertia_about_pivot_z():
    mass = link_mass()
    inertia_com_z = mass * (LENGTH * LENGTH + WIDTH * WIDTH) / 12.0
    return inertia_com_z + mass * (0.5 * LENGTH) ** 2


def q_to_body_angle(q):
    return q + 0.5 * math.pi


def body_angle_to_q(angle):
    return angle - 0.5 * math.pi


def pendulum_rhs(q, qd):
    coeff = link_mass() * GRAVITY * 0.5 * LENGTH / inertia_about_pivot_z()
    return qd, coeff * math.sin(q)


def scalar_step(q, qd, h, method):
    if method == "euler":
        kq, kv = pendulum_rhs(q, qd)
        return q + h * kq, qd + h * kv
    if method == "midpoint":
        k1q, k1v = pendulum_rhs(q, qd)
        k2q, k2v = pendulum_rhs(q + 0.5 * h * k1q, qd + 0.5 * h * k1v)
        return q + h * k2q, qd + h * k2v
    if method == "rk4":
        k1q, k1v = pendulum_rhs(q, qd)
        k2q, k2v = pendulum_rhs(q + 0.5 * h * k1q, qd + 0.5 * h * k1v)
        k3q, k3v = pendulum_rhs(q + 0.5 * h * k2q, qd + 0.5 * h * k2v)
        k4q, k4v = pendulum_rhs(q + h * k3q, qd + h * k3v)
        return q + h * (k1q + 2 * k2q + 2 * k3q + k4q) / 6.0, qd + h * (k1v + 2 * k2v + 2 * k3v + k4v) / 6.0
    raise ValueError(method)


def scalar_integrate(duration, step):
    results = {}
    for method in ("euler", "midpoint", "rk4"):
        q = INITIAL_Q
        qd = INITIAL_QD
        time = 0.0
        while time < duration - 1.0e-14:
            h = min(step, duration - time)
            q, qd = scalar_step(q, qd, h, method)
            time += h
        results[method] = (q, qd)
    return results


def make_ground(system):
    ground = chrono.ChBody()
    ground.SetName("one-link pendulum ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    rail = chrono.ChVisualShapeBox(4.0 * LENGTH, 0.8 * WIDTH, 0.8 * WIDTH)
    rail.SetColor(color(0.44, 0.44, 0.46))
    ground.AddVisualShape(rail, chrono.ChFramed(vec(0.5 * LENGTH, -0.12, 0)))
    pivot = chrono.ChVisualShapeSphere(0.060)
    pivot.SetColor(color(0.04, 0.04, 0.045))
    ground.AddVisualShape(pivot, chrono.ChFramed(vec(0, 0, 0)))
    axis = chrono.ChVisualShapeCylinder(0.018, 0.22)
    axis.SetColor(color(0.72, 0.72, 0.74))
    ground.AddVisualShape(axis, chrono.ChFramed(vec(0, 0, 0), chrono.QUNIT))
    system.AddBody(ground)
    return ground


def add_link_markers(body):
    for local, tint in (
        (vec(-0.5 * LENGTH, 0, 0), color(0.04, 0.04, 0.045)),
        (vec(0.5 * LENGTH, 0, 0), color(0.95, 0.56, 0.08)),
        (vec(0, 0, 0), color(0.10, 0.10, 0.10)),
    ):
        marker = chrono.ChVisualShapeSphere(0.038)
        marker.SetColor(tint)
        body.AddVisualShape(marker, chrono.ChFramed(local))
    axis = chrono.ChVisualShapeCylinder(0.014, 0.16)
    axis.SetColor(color(0.70, 0.70, 0.72))
    body.AddVisualShape(axis, chrono.ChFramed(vec(-0.5 * LENGTH, 0, 0), chrono.QUNIT))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))
    ground = make_ground(system)
    body_angle = q_to_body_angle(INITIAL_Q)
    pivot = vec(0, 0, 0)
    com = pivot + vec(0.5 * LENGTH * math.cos(body_angle), 0.5 * LENGTH * math.sin(body_angle), 0)
    link = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, DENSITY, True, False)
    link.SetName("one-link kinematic-tree pendulum analogue")
    link.EnableCollision(False)
    link.SetPos(com)
    link.SetRot(chrono.QuatFromAngleZ(body_angle))
    link.SetAngVelParent(vec(0, 0, INITIAL_QD))
    link.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    add_link_markers(link)
    system.AddBody(link)
    joint = chrono.ChLinkLockRevolute()
    joint.SetName("RevoluteZ pendulum support")
    joint.Initialize(link, ground, chrono.ChFramed(pivot, chrono.QUNIT))
    system.AddLink(joint)
    tip_reference = chrono.ChBodyEasySphere(0.025, 1000.0, True, False)
    tip_reference.SetName("initial tip reference marker")
    tip_reference.SetFixed(True)
    tip_reference.EnableCollision(False)
    tip_reference.SetPos(vec(LENGTH, 0, 0))
    tip_reference.GetVisualShape(0).SetColor(color(0.92, 0.22, 0.12))
    system.AddBody(tip_reference)
    items = {"ground": ground, "link": link, "joint": joint, "pivot": pivot, "tip_reference": tip_reference}
    return system, items


def pivot_error(items):
    current = items["link"].TransformPointLocalToParent(vec(-0.5 * LENGTH, 0, 0))
    return (current - items["pivot"]).Length()


def link_q(items):
    angle_z = items["link"].GetRot().GetCardanAnglesXYZ().z
    return body_angle_to_q(angle_z)


def simulate(duration, step):
    system, items = build_system()
    max_pivot_error = 0.0
    min_y = items["link"].GetPos().y
    max_speed = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        max_pivot_error = max(max_pivot_error, pivot_error(items))
        min_y = min(min_y, items["link"].GetPos().y)
        max_speed = max(max_speed, abs(items["link"].GetAngVelParent().z))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    max_pivot_error = max(max_pivot_error, pivot_error(items))
    min_y = min(min_y, items["link"].GetPos().y)
    max_speed = max(max_speed, abs(items["link"].GetAngVelParent().z))
    return system, items, scalar_integrate(duration, step), max_pivot_error, min_y, max_speed


def print_state(system, items, scalar_results, max_pivot_error, min_y, max_speed):
    q = link_q(items)
    qd = items["link"].GetAngVelParent().z
    midpoint = items["link"].GetPos()
    rk4_q, rk4_qd = scalar_results["rk4"]
    euler_q, _euler_qd = scalar_results["euler"]
    print(
        f"t={system.GetChTime():.4f} q_chrono={q:+.8f} qd={qd:+.8f} q_rk4={rk4_q:+.8f} "
        f"rk4_delta={q - rk4_q:+.3e} euler_delta={q - euler_q:+.3e} "
        f"mid=({midpoint.x:+.8f},{midpoint.y:+.8f},{midpoint.z:+.8f}) pivot_error={pivot_error(items):+.3e} "
        f"max_pivot_error={max_pivot_error:+.3e} min_y={min_y:+.8f} max_abs_qd={max_speed:+.8f} "
        f"mass={link_mass():.6f} inertia_pivot_z={inertia_about_pivot_z():.8f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono one-link kinematic-tree pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.28, -1.25, 1.15), vec(0.12, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.5)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

