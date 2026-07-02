import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3
GRAVITY = -9.81
MASS = 1.0
ROD_LENGTH = 2.0
PIVOT = chrono.ChVector3d(0.0, 0.0, 1.0)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed single pendulum support")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    bearing = chrono.ChVisualShapeCylinder(0.20, 0.40)
    bearing.SetColor(color(0.25, 0.25, 0.25))
    ground.AddVisualShape(bearing, chrono.ChFramed(PIVOT))
    system.AddBody(ground)

    pendulum = chrono.ChBody()
    pendulum.SetName("red single pendulum rod")
    pendulum.SetMass(MASS)
    pendulum.SetInertiaXX(vec(0.2, 1.0, 1.0))
    pendulum.SetPos(vec(1.0, 0.0, 1.0))
    pendulum.SetFixed(False)
    pendulum.EnableCollision(False)
    rod = chrono.ChVisualShapeCylinder(0.20, ROD_LENGTH)
    rod.SetColor(color(0.65, 0.04, 0.04))
    pendulum.AddVisualShape(rod, chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddBody(pendulum)

    revolute = chrono.ChLinkLockRevolute()
    revolute.SetName("ground pivot revolute")
    revolute.Initialize(ground, pendulum, chrono.ChFramed(PIVOT, chrono.QUNIT))
    system.AddLink(revolute)

    return system, {"ground": ground, "pendulum": pendulum, "revolute": revolute}


def pivot_error(pendulum):
    rod_root = pendulum.TransformPointLocalToParent(vec(-ROD_LENGTH / 2.0, 0, 0))
    return norm(rod_root - PIVOT)


def pendulum_angle(pendulum):
    r = pendulum.GetPos() - PIVOT
    return math.atan2(-r.y, r.x)


def energy_proxy(pendulum):
    v = pendulum.GetPosDt()
    speed2 = v.x * v.x + v.y * v.y + v.z * v.z
    return 0.5 * MASS * speed2 + MASS * 9.81 * pendulum.GetPos().y


def run_no_vis(duration, step):
    system, items = build_system()
    max_pivot_error = 0.0
    min_y = items["pendulum"].GetPos().y
    max_y = min_y
    initial_energy = energy_proxy(items["pendulum"])
    while system.GetChTime() < duration - 1e-14:
        p = items["pendulum"].GetPos()
        max_pivot_error = max(max_pivot_error, pivot_error(items["pendulum"]))
        min_y = min(min_y, p.y)
        max_y = max(max_y, p.y)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    pendulum = items["pendulum"]
    max_pivot_error = max(max_pivot_error, pivot_error(pendulum))
    angle = pendulum_angle(pendulum)
    energy = energy_proxy(pendulum)
    print(
        f"t={system.GetChTime():.4f} angle={angle:+.6f} omega_z={pendulum.GetAngVelParent().z:+.6f} "
        f"pos=({pendulum.GetPos().x:+.6f},{pendulum.GetPos().y:+.6f},{pendulum.GetPos().z:+.6f}) "
        f"vel=({pendulum.GetPosDt().x:+.6f},{pendulum.GetPosDt().y:+.6f}) "
        f"pivot_error={pivot_error(pendulum):+.3e} max_pivot_error={max_pivot_error:+.3e} "
        f"y_range=({min_y:+.6f},{max_y:+.6f}) energy_proxy={energy:+.6f} energy_drift={energy - initial_energy:+.3e}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono single revolute pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 3.0, 6.0), vec(0.5, 0, 1.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawAllLinkframes(vis, 0.8)
        chronoirr.drawLabel3D(vis, "ground revolute pivot", PIVOT + vec(0.08, 0.25, 0), color(0.05, 0.05, 0.05))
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

