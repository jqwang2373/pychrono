import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

MASS = 1.0
INITIAL_X = 1.5
INITIAL_VX = 0.5
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def exact_x(time):
    return INITIAL_X + INITIAL_VX * time


def add_visible_rail(system):
    rail = chrono.ChBody()
    rail.SetName("visible fixed x prismatic rail")
    rail.SetFixed(True)
    rail.EnableCollision(False)
    guide = chrono.ChVisualShapeBox(1.25, 0.015, 0.015)
    guide.SetColor(color(0.45, 0.45, 0.45))
    rail.AddVisualShape(guide, chrono.ChFramed(vec(1.6, -0.12, 0.0)))
    left_stop = chrono.ChVisualShapeBox(0.025, 0.08, 0.08)
    left_stop.SetColor(color(0.18, 0.18, 0.18))
    rail.AddVisualShape(left_stop, chrono.ChFramed(vec(0.98, -0.12, 0.0)))
    right_stop = chrono.ChVisualShapeBox(0.025, 0.08, 0.08)
    right_stop.SetColor(color(0.18, 0.18, 0.18))
    rail.AddVisualShape(right_stop, chrono.ChFramed(vec(2.22, -0.12, 0.0)))
    system.AddBody(rail)
    return rail


def add_mass(system):
    mass = chrono.ChBodyEasyBox(0.12, 0.08, 0.08, 1000.0, True, False)
    mass.SetName("one dimensional guided mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(INITIAL_X, 0.0, 0.0))
    mass.SetPosDt(vec(INITIAL_VX, 0.0, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)
    return mass


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    rail = add_visible_rail(system)
    mass = add_mass(system)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("x axis prismatic guide")
    slider.Initialize(mass, rail, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)
    system.DoAssembly(0)
    return system, {"rail": rail, "mass": mass, "slider": slider}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    expected = exact_x(system.GetChTime())
    speed = math.sqrt(vel.x * vel.x + vel.y * vel.y + vel.z * vel.z)
    print(
        f"t={system.GetChTime():.4f} x={pos.x:+.8f} vx={vel.x:+.8f} exact_x={expected:+.8f} "
        f"x_error={pos.x - expected:+.3e} y={pos.y:+.8f} z={pos.z:+.8f} "
        f"y_drift={pos.y:+.3e} z_drift={pos.z:+.3e} speed={speed:+.8f} "
        f"mass={MASS:.1f} gravity=(+0.000,+0.000,+0.000) bodies={system.GetNumBodies()} "
        f"visible_bodies=2 links={system.GetNumLinks()} slider=ChLinkLockPrismatic axis=x "
        f"all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono prismatic 1D mass baseline")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.7, 0.35, 1.4), vec(1.7, 0.0, 0.0))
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
