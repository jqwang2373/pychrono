import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"


RADIUS = 0.2
WIDTH = 0.02
OMEGA_X = -6.0 * math.pi
OMEGA_Y = 10.0
STEP = 0.002
FRICTION = 0.9
ROLLING_FRICTION = 0.002
SPINNING_FRICTION = 0.002
RESTITUTION = 0.02


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material(friction=FRICTION, restitution=RESTITUTION):
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(friction)
    mat.SetRollingFriction(ROLLING_FRICTION)
    mat.SetSpinningFriction(SPINNING_FRICTION)
    mat.SetRestitution(restitution)
    return mat


def add_spokes(wheel):
    spoke_a = chrono.ChVisualShapeBox(0.01, 1.95 * RADIUS, 0.012)
    spoke_a.SetColor(color(0.95, 0.95, 0.95))
    wheel.AddVisualShape(spoke_a)
    spoke_b = chrono.ChVisualShapeBox(0.01, 0.012, 1.95 * RADIUS)
    spoke_b.SetColor(color(0.95, 0.95, 0.95))
    wheel.AddVisualShape(spoke_b)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, -9.81))

    ground = chrono.ChBodyEasyBox(8.0, 8.0, 0.06, 1000, True, True, make_material())
    ground.SetFixed(True)
    ground.SetPos(chrono.ChVector3d(0, 0, -0.03))
    ground.GetVisualShape(0).SetColor(color(0.42, 0.44, 0.46))
    ground.GetVisualShape(0).SetOpacity(0.45)
    system.AddBody(ground)

    wheel = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, RADIUS, WIDTH, 5000, True, True, make_material())
    wheel.SetPos(chrono.ChVector3d(1, 0, RADIUS))
    wheel.SetPosDt(chrono.ChVector3d(0, -RADIUS * OMEGA_X, 0))
    wheel.SetAngVelParent(chrono.ChVector3d(OMEGA_X, OMEGA_Y, 0))
    wheel.GetVisualShape(0).SetColor(color(0.10, 0.32, 0.85))
    add_spokes(wheel)
    system.AddBody(wheel)
    return system, wheel


def simulate(duration, step):
    system, wheel = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, wheel


def print_state(system, wheel):
    pos = wheel.GetPos()
    vel = wheel.GetPosDt()
    omega = wheel.GetAngVelParent()
    rolling_speed = -RADIUS * omega.x
    slip_error = vel.y - rolling_speed
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"vel=({vel.x:+.6f},{vel.y:+.6f},{vel.z:+.6f}) omega=({omega.x:+.6f},{omega.y:+.6f},{omega.z:+.6f}) "
        f"rolling_speed=-R*omega_x={rolling_speed:+.6f} slip_error={slip_error:+.6f} "
        f"contacts={system.GetNumContacts()} bodies={system.GetNumBodies()} radius={RADIUS:.3f} width={WIDTH:.3f} "
        f"friction={FRICTION:.3f} rolling_friction={ROLLING_FRICTION:.3f} spinning_friction={SPINNING_FRICTION:.3f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, wheel = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono rolling disc contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(2.0, -2.8, 1.35), chrono.ChVector3d(1.0, 0.0, 0.20))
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
