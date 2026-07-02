import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
WIDTH = 0.1
DENSITY = 5000.0
GRAVITY = 9.81
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def body_mass():
    return DENSITY * LENGTH * WIDTH * WIDTH


def inertia_com_z():
    return body_mass() * (LENGTH * LENGTH + WIDTH * WIDTH) / 12.0


def inertia_pivot_z():
    return inertia_com_z() + body_mass() * (0.5 * LENGTH) ** 2


def add_markers(link):
    for x, radius, tint in (
        (-0.5 * LENGTH, 0.045, color(0.06, 0.06, 0.06)),
        (0.0, 0.032, color(0.95, 0.95, 0.95)),
        (0.5 * LENGTH, 0.045, color(0.06, 0.06, 0.06)),
    ):
        marker = chrono.ChVisualShapeSphere(radius)
        marker.SetColor(tint)
        link.AddVisualShape(marker, chrono.ChFramed(vec(x, 0.0, 0.0)))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed revolute tutorial ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    link = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, DENSITY, True, False)
    link.SetName("revolute tutorial rigid link")
    link.SetPos(vec(0.5 * LENGTH, 0.0, 0.0))
    link.EnableCollision(False)
    link.GetVisualShape(0).SetColor(color(0.92, 0.32, 0.24))
    add_markers(link)
    system.AddBody(link)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("origin revolute joint about z")
    joint.Initialize(link, ground, chrono.ChFramed(vec(0.0, 0.0, 0.0)))
    system.AddLink(joint)

    pivot = chrono.ChBodyEasySphere(0.05, 1000.0, True, False)
    pivot.SetName("visible pivot marker")
    pivot.SetFixed(True)
    pivot.EnableCollision(False)
    pivot.SetPos(vec(0.0, 0.0, 0.0))
    pivot.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(pivot)

    return system, {"link": link, "joint": joint, "ground": ground}


def mechanical_energy(link):
    return body_mass() * GRAVITY * link.GetPos().y + 0.5 * inertia_pivot_z() * link.GetAngVelLocal().z ** 2


def pivot_error(link):
    current = link.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    return norm(current)


def run_no_vis(duration, step):
    system, items = build_system()
    link = items["link"]
    initial_energy = mechanical_energy(link)
    max_pivot_error = 0.0
    max_abs_angle = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_pivot_error = max(max_pivot_error, pivot_error(link))
        max_abs_angle = max(max_abs_angle, abs(link.GetRot().GetCardanAnglesXYZ().z))

    angle_z = link.GetRot().GetCardanAnglesXYZ().z
    tip = link.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    print(
        f"t={system.GetChTime():.4f} angle_z={angle_z:+.8f} omega_z={link.GetAngVelLocal().z:+.8f} "
        f"tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) com=({link.GetPos().x:+.8f},{link.GetPos().y:+.8f},{link.GetPos().z:+.8f}) "
        f"pivot_error={pivot_error(link):+.3e} max_pivot_error={max_pivot_error:+.3e} max_abs_angle={max_abs_angle:+.8f} "
        f"energy_delta={mechanical_energy(link) - initial_energy:+.6e} mass={body_mass():+.6f} inertia_pivot_z={inertia_pivot_z():+.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono revolute rigid link tutorial")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.45, 0.45, 2.0), vec(0.35, -0.20, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=4.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

