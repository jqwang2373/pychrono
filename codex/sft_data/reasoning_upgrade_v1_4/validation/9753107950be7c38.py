import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3
ROD_LENGTH = 2.0
PIVOT_BODY = chrono.ChVector3d(0, 0, 1)
PIVOT_AUX = chrono.ChVector3d(0, 0, -1)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def distance(a, b):
    d = a - b
    return math.sqrt(d.x * d.x + d.y * d.y + d.z * d.z)


def add_bearing_visual(body, pos, tint):
    shape = chrono.ChVisualShapeCylinder(0.2, 0.4)
    shape.SetColor(tint)
    body.AddVisualShape(shape, chrono.ChFramed(pos, chrono.QUNIT))


def make_centroidal_pendulum(system, ground):
    pendulum = chrono.ChBody()
    pendulum.SetName("centroidal-frame pendulum")
    pendulum.SetMass(1.0)
    pendulum.SetInertiaXX(vec(0.2, 1.0, 1.0))
    pendulum.SetPos(PIVOT_BODY + vec(ROD_LENGTH / 2.0, 0, 0))
    pendulum.EnableCollision(False)
    rod = chrono.ChVisualShapeCylinder(0.16, ROD_LENGTH)
    rod.SetColor(color(0.72, 0.12, 0.08))
    pendulum.AddVisualShape(rod, chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddBody(pendulum)

    revolute = chrono.ChLinkLockRevolute()
    revolute.SetName("centroidal body revolute")
    revolute.Initialize(ground, pendulum, chrono.ChFramed(PIVOT_BODY, chrono.QUNIT))
    system.AddLink(revolute)
    return pendulum, revolute


def make_auxref_pendulum(system, ground):
    pendulum = chrono.ChBodyAuxRef()
    pendulum.SetName("auxiliary-reference pendulum")
    pendulum.SetMass(1.0)
    pendulum.SetInertiaXX(vec(0.2, 1.0, 1.0))
    pendulum.EnableCollision(False)
    # The body reference frame is placed at the pin; the COM is offset from it.
    pendulum.SetFrameCOMToRef(chrono.ChFramed(vec(ROD_LENGTH / 2.0, 0, 0), chrono.QUNIT))
    pendulum.SetFrameRefToAbs(chrono.ChFramed(PIVOT_AUX, chrono.QUNIT))
    rod = chrono.ChVisualShapeCylinder(0.16, ROD_LENGTH)
    rod.SetColor(color(0.08, 0.16, 0.72))
    pendulum.AddVisualShape(rod, chrono.ChFramed(vec(ROD_LENGTH / 2.0, 0, 0), chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.Add(pendulum)

    revolute = chrono.ChLinkLockRevolute()
    revolute.SetName("aux-ref body revolute")
    revolute.Initialize(ground, pendulum, chrono.ChFramed(PIVOT_AUX, chrono.QUNIT))
    system.AddLink(revolute)
    return pendulum, revolute


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed ground with two pivots")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    add_bearing_visual(ground, PIVOT_BODY, color(0.20, 0.20, 0.20))
    add_bearing_visual(ground, PIVOT_AUX, color(0.20, 0.20, 0.20))
    system.Add(ground)

    body_pendulum, body_joint = make_centroidal_pendulum(system, ground)
    aux_pendulum, aux_joint = make_auxref_pendulum(system, ground)
    return system, {
        "ground": ground,
        "body_pendulum": body_pendulum,
        "aux_pendulum": aux_pendulum,
        "body_joint": body_joint,
        "aux_joint": aux_joint,
    }


def pendulum_angle_from_com(com, pivot):
    rel = com - pivot
    return math.atan2(-rel.y, rel.x)


def run_no_vis(duration, step):
    system, items = build_system()
    max_body_pivot_error = 0.0
    max_aux_ref_error = 0.0
    max_com_delta = 0.0
    while system.GetChTime() < duration - 1e-14:
        body_root = items["body_pendulum"].TransformPointLocalToParent(vec(-ROD_LENGTH / 2.0, 0, 0))
        aux_ref = items["aux_pendulum"].GetFrameRefToAbs().GetPos()
        body_err = distance(body_root, PIVOT_BODY)
        aux_err = distance(aux_ref, PIVOT_AUX)
        body_rel = items["body_pendulum"].GetPos() - PIVOT_BODY
        aux_rel = items["aux_pendulum"].GetPos() - PIVOT_AUX
        com_delta = distance(body_rel, aux_rel)
        max_body_pivot_error = max(max_body_pivot_error, body_err)
        max_aux_ref_error = max(max_aux_ref_error, aux_err)
        max_com_delta = max(max_com_delta, com_delta)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    body_root = items["body_pendulum"].TransformPointLocalToParent(vec(-ROD_LENGTH / 2.0, 0, 0))
    aux_ref = items["aux_pendulum"].GetFrameRefToAbs().GetPos()
    body_err = distance(body_root, PIVOT_BODY)
    aux_err = distance(aux_ref, PIVOT_AUX)
    body_rel = items["body_pendulum"].GetPos() - PIVOT_BODY
    aux_rel = items["aux_pendulum"].GetPos() - PIVOT_AUX
    com_delta = distance(body_rel, aux_rel)
    max_body_pivot_error = max(max_body_pivot_error, body_err)
    max_aux_ref_error = max(max_aux_ref_error, aux_err)
    max_com_delta = max(max_com_delta, com_delta)
    print(
        f"t={system.GetChTime():.4f} body_com=({items['body_pendulum'].GetPos().x:+.6f},{items['body_pendulum'].GetPos().y:+.6f},{items['body_pendulum'].GetPos().z:+.6f}) "
        f"aux_com=({items['aux_pendulum'].GetPos().x:+.6f},{items['aux_pendulum'].GetPos().y:+.6f},{items['aux_pendulum'].GetPos().z:+.6f}) "
        f"aux_ref=({aux_ref.x:+.6f},{aux_ref.y:+.6f},{aux_ref.z:+.6f}) "
        f"angles=({pendulum_angle_from_com(items['body_pendulum'].GetPos(), PIVOT_BODY):+.6f},{pendulum_angle_from_com(items['aux_pendulum'].GetPos(), PIVOT_AUX):+.6f}) "
        f"errors=(body_pivot {body_err:.3e}, aux_ref {aux_err:.3e}, com_delta {com_delta:.3e}) "
        f"max_errors=({max_body_pivot_error:.3e},{max_aux_ref_error:.3e},{max_com_delta:.3e})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono ChBody versus ChBodyAuxRef pendulums")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 4, 7), vec(0, 0, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "red: centroidal frame, blue: reference frame at pin", vec(-1.4, 1.1, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
