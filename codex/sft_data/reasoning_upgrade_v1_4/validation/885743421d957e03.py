import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


STEP = 1.0e-3
LENGTH = 1.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def yaw_from_pos(pos, pivot):
    return math.atan2(-(pos.y - pivot.y), pos.x - pivot.x)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("auxref comparison ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    for z in (1.0, -1.0):
        cyl = chrono.ChVisualShapeCylinder(0.2, 0.4)
        cyl.SetColor(color(0.05, 0.05, 0.05))
        ground.AddVisualShape(cyl, chrono.ChFramed(vec(0, 0, z)))
    system.Add(ground)

    pend_body = chrono.ChBody()
    pend_body.SetName("centroidal ChBody pendulum")
    pend_body.SetMass(1.0)
    pend_body.SetInertiaXX(vec(0.2, 1, 1))
    pend_body.SetPos(vec(1, 0, 1))
    pend_body.EnableCollision(False)
    cyl1 = chrono.ChVisualShapeCylinder(0.2, 2.0)
    cyl1.SetColor(color(0.60, 0.02, 0.02))
    pend_body.AddVisualShape(cyl1, chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddBody(pend_body)

    rev1 = chrono.ChLinkLockRevolute()
    rev1.SetName("centroidal body revolute")
    rev1.Initialize(ground, pend_body, chrono.ChFramed(vec(0, 0, 1), chrono.QUNIT))
    system.AddLink(rev1)

    pend_aux = chrono.ChBodyAuxRef()
    pend_aux.SetName("auxiliary-reference pendulum")
    pend_aux.SetMass(1.0)
    pend_aux.SetInertiaXX(vec(0.2, 1, 1))
    pend_aux.EnableCollision(False)
    cyl2 = chrono.ChVisualShapeCylinder(0.2, 2.0)
    cyl2.SetColor(color(0.02, 0.04, 0.65))
    pend_aux.AddVisualShape(cyl2, chrono.ChFramed(vec(1, 0, 0), chrono.QuatFromAngleY(chrono.CH_PI_2)))
    pend_aux.SetFrameCOMToRef(chrono.ChFramed(vec(1, 0, 0), chrono.QUNIT))
    pend_aux.SetFrameRefToAbs(chrono.ChFramed(vec(0, 0, -1), chrono.QUNIT))
    system.Add(pend_aux)

    rev2 = chrono.ChLinkLockRevolute()
    rev2.SetName("auxref body revolute")
    rev2.Initialize(ground, pend_aux, chrono.ChFramed(vec(0, 0, -1), chrono.QUNIT))
    system.AddLink(rev2)
    return system, ground, pend_body, pend_aux, rev1, rev2


def simulate(duration, step):
    system, ground, pend_body, pend_aux, rev1, rev2 = build_system()
    max_len_error = 0.0
    max_angle_gap = 0.0
    max_ref_speed = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        p1 = pend_body.GetPos()
        p2 = pend_aux.GetPos()
        r2 = pend_aux.GetFrameRefToAbs().GetPos()
        len1 = (p1 - vec(0, 0, 1)).Length()
        len2 = (p2 - r2).Length()
        a1 = yaw_from_pos(p1, vec(0, 0, 1))
        a2 = yaw_from_pos(p2, r2)
        max_len_error = max(max_len_error, abs(len1 - LENGTH), abs(len2 - LENGTH))
        max_angle_gap = max(max_angle_gap, abs(a1 - a2))
        max_ref_speed = max(max_ref_speed, pend_aux.GetFrameRefToAbs().GetPosDt().Length())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    p1 = pend_body.GetPos()
    p2 = pend_aux.GetPos()
    r2 = pend_aux.GetFrameRefToAbs().GetPos()
    len1 = (p1 - vec(0, 0, 1)).Length()
    len2 = (p2 - r2).Length()
    a1 = yaw_from_pos(p1, vec(0, 0, 1))
    a2 = yaw_from_pos(p2, r2)
    max_len_error = max(max_len_error, abs(len1 - LENGTH), abs(len2 - LENGTH))
    max_angle_gap = max(max_angle_gap, abs(a1 - a2))
    max_ref_speed = max(max_ref_speed, pend_aux.GetFrameRefToAbs().GetPosDt().Length())
    return system, ground, pend_body, pend_aux, rev1, rev2, max_len_error, max_angle_gap, max_ref_speed


def print_state(system, ground, pend_body, pend_aux, rev1, rev2, max_len_error, max_angle_gap, max_ref_speed):
    p1 = pend_body.GetPos()
    v1 = pend_body.GetPosDt()
    p2 = pend_aux.GetPos()
    v2 = pend_aux.GetPosDt()
    r2 = pend_aux.GetFrameRefToAbs().GetPos()
    rv2 = pend_aux.GetFrameRefToAbs().GetPosDt()
    angle1 = yaw_from_pos(p1, vec(0, 0, 1))
    angle2 = yaw_from_pos(p2, r2)
    print(
        f"t={system.GetChTime():.4f} chbody_pos=({p1.x:+.8f},{p1.y:+.8f},{p1.z:+.8f}) "
        f"aux_com=({p2.x:+.8f},{p2.y:+.8f},{p2.z:+.8f}) aux_ref=({r2.x:+.8f},{r2.y:+.8f},{r2.z:+.8f}) "
        f"velocities=({v1.Length():+.8f},{v2.Length():+.8f},ref={rv2.Length():+.8f}) angles=({angle1:+.8f},{angle2:+.8f}) "
        f"angle_gap={abs(angle1-angle2):.3e} max_angle_gap={max_angle_gap:.3e} max_length_error={max_len_error:.3e} "
        f"max_ref_speed={max_ref_speed:+.8f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, ground, pend_body, pend_aux, rev1, rev2 = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono ChBody vs ChBodyAuxRef pendulums")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 3, 6), vec(0, -0.7, 0))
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

