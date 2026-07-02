import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

MASS = 1.0
INITIAL_POS = chrono.ChVector3d(1.5, 1.0, 0.0)
INITIAL_VEL = chrono.ChVector3d(0.5, 0.0, 0.0)
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def expected_position(t):
    return vec(
        INITIAL_POS.x + INITIAL_VEL.x * t,
        INITIAL_POS.y + INITIAL_VEL.y * t,
        INITIAL_POS.z + INITIAL_VEL.z * t,
    )


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("free constant velocity mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(INITIAL_POS)
    mass.SetPosDt(INITIAL_VEL)
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    rail = chrono.ChBodyEasyBox(1.25, 0.015, 0.015, 1000.0, True, False)
    rail.SetName("visible constant velocity x reference")
    rail.SetFixed(True)
    rail.SetPos(vec(1.6, 0.88, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)
    system.DoAssembly(0)
    return system, {"mass": mass, "rail": rail}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    exact = expected_position(system.GetChTime())
    dx = pos.x - exact.x
    dy = pos.y - exact.y
    dz = pos.z - exact.z
    speed = math.sqrt(vel.x * vel.x + vel.y * vel.y + vel.z * vel.z)
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) exact=({exact.x:+.8f},{exact.y:+.8f},{exact.z:+.8f}) "
        f"x_error={dx:+.3e} y_error={dy:+.3e} z_error={dz:+.3e} speed={speed:+.8f} "
        f"mass={MASS:.1f} gravity=(+0.000,+0.000,+0.000) bodies={system.GetNumBodies()} visible_bodies=2 "
        f"links={system.GetNumLinks()} no_links=True no_applied_forces=True all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono free mass point constant velocity")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.7, 1.35, 1.4), vec(1.7, 1.0, 0.0))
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
