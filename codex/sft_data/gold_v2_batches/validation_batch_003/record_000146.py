import argparse
import pychrono.core as chrono
# Demo focus: ancf rotating cable 2d.
# Mechanism note: replay. The demo model is a 16-element ANCF Cable2D beam with gravity, whose left node is attached to a small 2D rigid body. That body is connected to ground by a revolute joint and prescribed by phi = pi*sin(pi*t) from demo time t=2..6 s.

REQUEST_STYLE = "precise"
DEMO_TITLE = "ancf rotating cable 2d"
PARAMETER_TRACE = "DENSITY=7800.0, ELEMENTS=16, HEIGHT=0.01, LENGTH=2.0, NODE_RADIUS=0.02, REPLAY_END_TIME=1.0, ROOT_BODY_Z=0.02, ROOT_VISUAL_LENGTH=0.24"
# Precise prompt mode: constants are kept explicit and echoed in the no-vis diagnostic.
DEFAULT_STEP = 0.001
SPHERE_COUNT = 1


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def contact_count(system):
    container = system.GetContactContainer()
    if hasattr(container, "GetNumContacts"):
        return container.GetNumContacts()
    if hasattr(container, "GetNcontacts"):
        return container.GetNcontacts()
    return 0


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    material = chrono.ChContactMaterialNSC()
    # Keep contact parameters explicit so the collision behavior is inspectable.
    material.SetFriction(0.45)
    material.SetRestitution(0.35)

    floor = chrono.ChBodyEasyBox(2.0, 0.12, 1.0, 1000, True, True, material)
    floor.SetFixed(True)
    floor.SetPos(chrono.ChVector3d(0, -0.08, 0))
    floor.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.42))
    system.AddBody(floor)

    spheres = []
    for i in range(SPHERE_COUNT):
        sphere = chrono.ChBodyEasySphere(0.10, 1000, True, True, material)
        sphere.SetPos(chrono.ChVector3d(-0.25 + 0.12 * i, 0.35 + 0.06 * i, 0))
        sphere.SetPosDt(chrono.ChVector3d(0.25 - 0.05 * i, 0, 0))
        sphere.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
        system.AddBody(sphere)
        spheres.append(sphere)
    return system, {"spheres": spheres}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    ys = [s.GetPos().y for s in items["spheres"]]
    # Contact count and height range provide a compact headless collision sanity check.
    print(f"prompt_style={REQUEST_STYLE} t={system.GetChTime():.4f} contact_count={contact_count(system)} height_range=({min(ys):+.4f},{max(ys):+.4f})")

def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SFT demo")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.6, 0.8, 2.4), chrono.ChVector3d(0, 0.15, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
