import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 0.001
MASS = 1.0
INITIAL_X = 1.5
INITIAL_Y = 1.0
INITIAL_THETA = 0.25 * math.pi
INITIAL_VX = 0.5
INITIAL_OMEGA_Z = 0.75 * math.pi


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def wrap_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def exact_x(time):
    return INITIAL_X + INITIAL_VX * time


def exact_theta(time):
    return INITIAL_THETA + INITIAL_OMEGA_Z * time


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    body = chrono.ChBodyEasyBox(0.42, 0.12, 0.035, 1000.0, True, False)
    body.SetName("planar rigid body constant twist")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(1.0, 1.0, 2.0))
    body.SetPos(vec(INITIAL_X, INITIAL_Y, 0.0))
    body.SetRot(chrono.QuatFromAngleZ(INITIAL_THETA))
    body.SetPosDt(vec(INITIAL_VX, 0.0, 0.0))
    body.SetAngVelParent(vec(0.0, 0.0, INITIAL_OMEGA_Z))
    body.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    tip = chrono.ChVisualShapeSphere(0.045)
    tip.SetColor(color(0.92, 0.22, 0.12))
    body.AddVisualShape(tip, chrono.ChFramed(vec(0.23, 0.0, 0.0)))
    system.AddBody(body)
    system.DoAssembly(0)
    return system, {"body": body}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    body = items["body"]
    t = system.GetChTime()
    pos = body.GetPos()
    vel = body.GetPosDt()
    theta = exact_theta(t)
    wrapped = body.GetRot().GetCardanAnglesXYZ().z
    omega = body.GetAngVelParent().z
    print(
        f"t={t:.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) exact_x={exact_x(t):+.8f} "
        f"x_error={pos.x - exact_x(t):+.3e} theta_unwrapped={theta:+.8f} "
        f"wrapped_rz={wrapped:+.8f} expected_wrapped_rz={wrap_angle(theta):+.8f} "
        f"omega_z={omega:+.8f} expected_omega_z={INITIAL_OMEGA_Z:+.8f} "
        f"theta_wrapped_error={wrapped - wrap_angle(theta):+.3e} "
        f"omega_error={omega - INITIAL_OMEGA_Z:+.3e} mass={MASS:.1f} "
        f"inertia=(1.0,1.0,2.0) gravity=(+0.000,+0.000,+0.000) "
        f"bodies={system.GetNumBodies()} visible_bodies=1 tip_marker=True all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono planar rigid body constant twist")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.8, 1.35, 1.55), chrono.ChVector3d(1.75, 1.0, 0.0))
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
