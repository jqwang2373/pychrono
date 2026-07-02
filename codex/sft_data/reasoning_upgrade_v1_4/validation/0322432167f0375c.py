import argparse

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 0.001
MASS = 1.0
INITIAL_X = 1.5
INITIAL_Y = 1.0
INITIAL_Z = 0.0
INITIAL_VX = 0.5


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def initial_pos():
    return vec(INITIAL_X, INITIAL_Y, INITIAL_Z)


def initial_vel():
    return vec(INITIAL_VX, 0.0, 0.0)


def exact_x(time):
    return INITIAL_X + INITIAL_VX * time


def add_visible_plane_reference(system):
    reference = chrono.ChBody()
    reference.SetName("visible fixed xy plane reference")
    reference.SetFixed(True)
    reference.EnableCollision(False)
    rail = chrono.ChVisualShapeBox(1.25, 0.015, 0.015)
    rail.SetColor(color(0.45, 0.45, 0.45))
    reference.AddVisualShape(rail, chrono.ChFramed(vec(1.6, 0.88, 0.0)))
    y_marker = chrono.ChVisualShapeBox(0.015, 0.35, 0.015)
    y_marker.SetColor(color(0.35, 0.35, 0.35))
    reference.AddVisualShape(y_marker, chrono.ChFramed(vec(1.0, 1.0, 0.0)))
    system.AddBody(reference)
    return reference


def add_mass(system):
    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("planar mass point")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(initial_pos())
    mass.SetPosDt(initial_vel())
    mass.GetVisualShape(0).SetColor(color(0.12, 0.60, 0.25))
    system.AddBody(mass)
    return mass


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    reference = add_visible_plane_reference(system)
    mass = add_mass(system)

    planar = chrono.ChLinkLockPlanar()
    planar.SetName("xy plane lock")
    planar.Initialize(mass, reference, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_Y))
    system.AddLink(planar)
    system.DoAssembly(0)
    return system, {"mass": mass, "reference": reference, "planar": planar}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    target_x = exact_x(system.GetChTime())
    speed_xy = (vel.x * vel.x + vel.y * vel.y) ** 0.5
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) exact_x={target_x:+.8f} "
        f"x_error={pos.x - target_x:+.3e} y={pos.y:+.8f} z_plane_error={pos.z:+.3e} "
        f"speed_xy={speed_xy:+.8f} mass={MASS:.1f} gravity=(+0.000,+0.000,+0.000) "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links={system.GetNumLinks()} "
        f"planar=ChLinkLockPlanar plane=xy all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono planar mass point")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.7, 1.35, 1.4), chrono.ChVector3d(1.7, 1.0, 0.0))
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
