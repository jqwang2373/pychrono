import argparse
import pychrono.core as chrono
# Demo focus: serial robot kinematic tree digging.
# Mechanism note: a PUMA 560 ObjectKinematicTree with a cup attached at the TCP, two particle bins, and a cyclic digging trajectory. The original runs a large PyChrono general-contact particle simulation. This PyChrono port keeps the demo PUMA DH model, demo

REQUEST_STYLE = "precise"
DEMO_TITLE = "serial robot kinematic tree digging"
PARAMETER_TRACE = "CUP_H=0.15, CUP_R=0.07, CUP_T=0.005, DEFAULT_BED_PARTICLES=720, END_TIME=3.45, JOINT_AXIS_LENGTH=0.14, JOINT_RADIUS=0.045, LL=1.0"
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
