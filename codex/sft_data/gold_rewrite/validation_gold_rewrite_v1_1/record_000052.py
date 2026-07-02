import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "precise"


STEP = 0.001
MASS = 1.0
INITIAL_X = 1.5
INITIAL_Y = 1.0
INITIAL_THETA = 0.25 * math.pi
INITIAL_VX = 0.5
INITIAL_OMEGA_Z = 0.75 * math.pi


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def wrap_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def exact_x(t):
    return INITIAL_X + INITIAL_VX * t


def exact_theta(t):
    return INITIAL_THETA + INITIAL_OMEGA_Z * t


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    body = chrono.ChBodyEasyBox(0.42, 0.12, 0.035, 1000, True, False)
    body.SetName("planar rigid body")
    body.SetMass(MASS)
    body.SetInertiaXX(chrono.ChVector3d(1, 1, 2))
    body.SetPos(chrono.ChVector3d(INITIAL_X, INITIAL_Y, 0))
    body.SetRot(chrono.QuatFromAngleZ(INITIAL_THETA))
    body.SetPosDt(chrono.ChVector3d(INITIAL_VX, 0, 0))
    body.SetAngVelParent(chrono.ChVector3d(0, 0, INITIAL_OMEGA_Z))
    body.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    marker = chrono.ChVisualShapeSphere(0.045)
    marker.SetColor(color(0.92, 0.22, 0.12))
    body.AddVisualShape(marker, chrono.ChFramed(chrono.ChVector3d(0.23, 0, 0)))
    system.AddBody(body)
    return system, body


def simulate(duration, step):
    system, body = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, body


def print_state(system, body):
    t = system.GetChTime()
    pos = body.GetPos()
    vel = body.GetPosDt()
    theta = exact_theta(t)
    wrapped = body.GetRot().GetCardanAnglesXYZ().z
    omega = body.GetAngVelParent().z
    print(
        f"t={t:.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) exact_x={exact_x(t):+.8f} "
        f"x_error={pos.x - exact_x(t):+.3e} theta_unwrapped={theta:+.8f} wrapped_rz={wrapped:+.8f} "
        f"omega_z={omega:+.8f} theta_wrapped_error={wrapped - wrap_angle(theta):+.3e} bodies={system.GetNumBodies()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, body = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono planar rigid body 2D")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.8, 1.35, 1.55), chrono.ChVector3d(1.75, 1.0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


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
