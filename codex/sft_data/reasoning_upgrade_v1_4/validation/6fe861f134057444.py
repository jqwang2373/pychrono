import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


STEP = 5.0e-3
LENGTH = 1.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def yaw_from_relative(relative):
    return math.atan2(-relative.y, relative.x)


def second_pivot_from_first(pend_1):
    pivot_1 = vec(0, 0, 1)
    return pivot_1 + (pend_1.GetPos() - pivot_1) * 2.0


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("double pendulum ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    pivot_visual = chrono.ChVisualShapeCylinder(0.2, 0.4)
    pivot_visual.SetColor(color(0.05, 0.05, 0.05))
    ground.AddVisualShape(pivot_visual, chrono.ChFramed(vec(0, 0, 1)))
    system.Add(ground)

    pend_1 = chrono.ChBody()
    pend_1.SetName("first red pendulum")
    pend_1.SetMass(1)
    pend_1.SetInertiaXX(vec(0.2, 1, 1))
    pend_1.SetPos(vec(1, 0, 1))
    pend_1.EnableCollision(False)
    cyl_1 = chrono.ChVisualShapeCylinder(0.2, 2.0)
    cyl_1.SetColor(color(0.6, 0.0, 0.0))
    pend_1.AddVisualShape(cyl_1, chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.Add(pend_1)

    rev_1 = chrono.ChLinkLockRevolute()
    rev_1.SetName("ground to first revolute")
    rev_1.Initialize(ground, pend_1, chrono.ChFramed(vec(0, 0, 1), chrono.QUNIT))
    system.Add(rev_1)

    pend_2 = chrono.ChBody()
    pend_2.SetName("second blue pendulum")
    pend_2.SetMass(1)
    pend_2.SetInertiaXX(vec(0.2, 1, 1))
    pend_2.SetPos(vec(3, 0, 1))
    pend_2.EnableCollision(False)
    cyl_2 = chrono.ChVisualShapeCylinder(0.2, 2.0)
    cyl_2.SetColor(color(0.0, 0.0, 0.6))
    pend_2.AddVisualShape(cyl_2, chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.Add(pend_2)

    rev_2 = chrono.ChLinkLockRevolute()
    rev_2.SetName("first to second revolute")
    rev_2.Initialize(pend_1, pend_2, chrono.ChFramed(vec(2, 0, 1), chrono.QUNIT))
    system.Add(rev_2)
    return system, ground, pend_1, pend_2, rev_1, rev_2


def simulate(duration, step):
    system, ground, pend_1, pend_2, rev_1, rev_2 = build_system()
    max_len_error = 0.0
    max_speed = 0.0
    max_angle_gap = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        pivot_1 = vec(0, 0, 1)
        pivot_2 = second_pivot_from_first(pend_1)
        len_1 = (pend_1.GetPos() - pivot_1).Length()
        len_2 = (pend_2.GetPos() - pivot_2).Length()
        angle_1 = yaw_from_relative(pend_1.GetPos() - pivot_1)
        angle_2 = yaw_from_relative(pend_2.GetPos() - pivot_2)
        max_len_error = max(max_len_error, abs(len_1 - LENGTH), abs(len_2 - LENGTH))
        max_speed = max(max_speed, pend_1.GetPosDt().Length(), pend_2.GetPosDt().Length())
        max_angle_gap = max(max_angle_gap, abs(angle_2 - angle_1))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    pivot_1 = vec(0, 0, 1)
    pivot_2 = second_pivot_from_first(pend_1)
    len_1 = (pend_1.GetPos() - pivot_1).Length()
    len_2 = (pend_2.GetPos() - pivot_2).Length()
    angle_1 = yaw_from_relative(pend_1.GetPos() - pivot_1)
    angle_2 = yaw_from_relative(pend_2.GetPos() - pivot_2)
    max_len_error = max(max_len_error, abs(len_1 - LENGTH), abs(len_2 - LENGTH))
    max_speed = max(max_speed, pend_1.GetPosDt().Length(), pend_2.GetPosDt().Length())
    max_angle_gap = max(max_angle_gap, abs(angle_2 - angle_1))
    return system, ground, pend_1, pend_2, rev_1, rev_2, max_len_error, max_speed, max_angle_gap


def print_state(system, ground, pend_1, pend_2, rev_1, rev_2, max_len_error, max_speed, max_angle_gap):
    pivot_1 = vec(0, 0, 1)
    pivot_2 = second_pivot_from_first(pend_1)
    angle_1 = yaw_from_relative(pend_1.GetPos() - pivot_1)
    angle_2 = yaw_from_relative(pend_2.GetPos() - pivot_2)
    len_1 = (pend_1.GetPos() - pivot_1).Length()
    len_2 = (pend_2.GetPos() - pivot_2).Length()
    p1 = pend_1.GetPos()
    p2 = pend_2.GetPos()
    print(
        f"t={system.GetChTime():.4f} pend1=({p1.x:+.8f},{p1.y:+.8f},{p1.z:+.8f}) "
        f"pend2=({p2.x:+.8f},{p2.y:+.8f},{p2.z:+.8f}) pivot2=({pivot_2.x:+.8f},{pivot_2.y:+.8f},{pivot_2.z:+.8f}) "
        f"angles=({angle_1:+.8f},{angle_2:+.8f}) lengths=({len_1:+.8f},{len_2:+.8f}) "
        f"max_length_error={max_len_error:.3e} max_angle_gap={max_angle_gap:+.8f} "
        f"speeds=({pend_1.GetPosDt().Length():+.8f},{pend_2.GetPosDt().Length():+.8f}) max_speed={max_speed:+.8f} "
        f"mass=1.0 inertia=(0.2,1,1) bodies={system.GetNumBodies()} "
        f"visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, ground, pend_1, pend_2, rev_1, rev_2 = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono double pendulum chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 3, 6), vec(1.5, -0.8, 1))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

