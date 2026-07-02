import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3
MIN_ANGLE = 0.0
MAX_ANGLE = 0.75 * math.pi
PENDULUM_LENGTH = 1.5


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed revolute limit support")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    bearing = chrono.ChVisualShapeCylinder(0.05, 0.45)
    bearing.SetColor(color(0.22, 0.22, 0.22))
    ground.AddVisualShape(bearing)
    system.AddBody(ground)

    pendulum = chrono.ChBody()
    pendulum.SetName("limited red pendulum")
    pendulum.SetMass(1.0)
    pendulum.SetInertiaXX(vec(0.2, 1, 1))
    pendulum.SetPos(vec(PENDULUM_LENGTH, 0, 0))
    pendulum.SetFixed(False)
    pendulum.EnableCollision(False)
    rod = chrono.ChVisualShapeCylinder(0.20, 2.92)
    rod.SetColor(color(0.65, 0.04, 0.04))
    pendulum.AddVisualShape(rod, chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddBody(pendulum)

    revolute = chrono.ChLinkLockRevolute()
    revolute.SetName("revolute joint with Rz limits")
    revolute.LimitRz().SetActive(True)
    revolute.LimitRz().SetMin(MIN_ANGLE)
    revolute.LimitRz().SetMax(MAX_ANGLE)
    revolute.Initialize(ground, pendulum, chrono.ChFramed(chrono.VNULL, chrono.QUNIT))
    system.AddLink(revolute)

    return system, {"ground": ground, "pendulum": pendulum, "revolute": revolute}


def pendulum_angle(body):
    pos = body.GetPos()
    return math.atan2(-pos.y, pos.x)


def run_no_vis(duration, step):
    system, items = build_system()
    min_seen = pendulum_angle(items["pendulum"])
    max_seen = min_seen
    while system.GetChTime() < duration - 1e-14:
        angle = pendulum_angle(items["pendulum"])
        min_seen = min(min_seen, angle)
        max_seen = max(max_seen, angle)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    angle = pendulum_angle(items["pendulum"])
    min_seen = min(min_seen, angle)
    max_seen = max(max_seen, angle)
    omega_z = items["pendulum"].GetAngVelParent().z
    low_margin = angle - MIN_ANGLE
    high_margin = MAX_ANGLE - angle
    print(
        f"t={system.GetChTime():.4f} angle={angle:+.6f} omega_z={omega_z:+.6f} "
        f"limits=({MIN_ANGLE:+.6f},{MAX_ANGLE:+.6f}) margins=({low_margin:+.6f},{high_margin:+.6f}) "
        f"range_seen=({min_seen:+.6f},{max_seen:+.6f}) pos=({items['pendulum'].GetPos().x:+.6f},{items['pendulum'].GetPos().y:+.6f}) "
        f"limit_violation={max(0.0, MIN_ANGLE - min_seen, max_seen - MAX_ANGLE):+.3e}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono revolute joint with rotation limits")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(-2.2, 1.6, 5.0), vec(0, 0, 0))
    vis.AddTypicalLights()

    p0 = vec(0, 0, 0)
    p_min = vec(math.cos(MIN_ANGLE), -math.sin(MIN_ANGLE), 0)
    p_max = vec(math.cos(MAX_ANGLE), -math.sin(MAX_ANGLE), 0)

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawSegment(vis, p0, p0 + p_min * 4.0)
        chronoirr.drawSegment(vis, p0, p0 + p_max * 4.0)
        chronoirr.drawLabel3D(vis, "Rz limits", vec(-0.45, 0.35, 0), color(0.05, 0.05, 0.05))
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

