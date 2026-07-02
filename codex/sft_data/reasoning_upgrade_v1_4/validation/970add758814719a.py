import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

RADIUS = 0.25
WIDTH = 0.25
MARKER_RADIUS = 0.02
PLANE_LENGTH = 0.3
X_FACTOR = 5
N_PLANE = 6
OMEGA_Y = 10.0
STEP = 1.0e-3


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def make_material():
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(0.1)
    material.SetKn(2.0e4)
    material.SetGn(10.0)
    material.SetKt(2.0e4)
    material.SetGt(10.0)
    material.SetRestitution(0.02)
    return material


def add_spokes(cylinder):
    spoke_x = chrono.ChVisualShapeBox(1.85 * RADIUS, 0.012, 0.012)
    spoke_x.SetColor(color(0.95, 0.95, 0.95))
    cylinder.AddVisualShape(spoke_x, chrono.ChFramed(vec(0, -0.54 * WIDTH, 0)))
    spoke_z = chrono.ChVisualShapeBox(0.012, 0.012, 1.85 * RADIUS)
    spoke_z.SetColor(color(0.95, 0.95, 0.95))
    cylinder.AddVisualShape(spoke_z, chrono.ChFramed(vec(0, -0.54 * WIDTH, 0)))


def build_system():
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    material = make_material()

    bed_plate = chrono.ChBodyEasyBox(PLANE_LENGTH * X_FACTOR, PLANE_LENGTH, 0.01, 1000, True, False)
    bed_plate.SetName("contact sphere bed reference plate")
    bed_plate.SetFixed(True)
    bed_plate.SetPos(vec(0.5 * PLANE_LENGTH * X_FACTOR, 0, -0.04))
    bed_plate.GetVisualShape(0).SetColor(color(0.48, 0.50, 0.52))
    bed_plate.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(bed_plate)

    spheres = []
    for ix in range(N_PLANE * X_FACTOR + 1):
        for iy in range(N_PLANE + 1):
            x = (ix / N_PLANE) * PLANE_LENGTH
            y = (iy / N_PLANE - 0.5) * PLANE_LENGTH
            sphere = chrono.ChBodyEasySphere(MARKER_RADIUS, 1000, True, True, material)
            sphere.SetName(f"fixed contact marker {ix}-{iy}")
            sphere.SetFixed(True)
            sphere.SetPos(vec(x, y, -MARKER_RADIUS))
            sphere.GetVisualShape(0).SetColor(color(0.62, 0.62, 0.64))
            system.AddBody(sphere)
            spheres.append(sphere)

    cylinder = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, RADIUS, WIDTH, 200, True, True, material)
    cylinder.SetName("rolling cylinder on sphere bed")
    cylinder.SetPos(vec(0, 0, RADIUS))
    cylinder.SetPosDt(vec(OMEGA_Y * RADIUS, 0, 0))
    cylinder.SetAngVelParent(vec(0, OMEGA_Y, 0))
    cylinder.GetVisualShape(0).SetColor(color(0.18, 0.38, 0.82))
    add_spokes(cylinder)
    system.AddBody(cylinder)
    return system, cylinder, spheres


def simulate(duration, step):
    system, cylinder, spheres = build_system()
    max_contacts = 0
    max_slip = 0.0
    min_height = cylinder.GetPos().z
    max_omega_y = abs(cylinder.GetAngVelParent().y)
    while system.GetChTime() < duration - 1.0e-14:
        vel = cylinder.GetPosDt()
        omega = cylinder.GetAngVelParent()
        roll_speed = RADIUS * omega.y
        max_slip = max(max_slip, abs(vel.x - roll_speed))
        min_height = min(min_height, cylinder.GetPos().z)
        max_omega_y = max(max_omega_y, abs(omega.y))
        max_contacts = max(max_contacts, system.GetNumContacts())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    vel = cylinder.GetPosDt()
    omega = cylinder.GetAngVelParent()
    max_slip = max(max_slip, abs(vel.x - RADIUS * omega.y))
    min_height = min(min_height, cylinder.GetPos().z)
    max_omega_y = max(max_omega_y, abs(omega.y))
    max_contacts = max(max_contacts, system.GetNumContacts())
    return system, cylinder, spheres, max_contacts, max_slip, min_height, max_omega_y


def print_state(system, cylinder, spheres, max_contacts, max_slip, min_height, max_omega_y):
    pos = cylinder.GetPos()
    vel = cylinder.GetPosDt()
    omega = cylinder.GetAngVelParent()
    roll_speed = RADIUS * omega.y
    slip = vel.x - roll_speed
    qnorm = math.sqrt(pos.Length2() + vel.Length2() + omega.Length2())
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) omega_y={omega.y:+.8f} roll_speed={roll_speed:+.8f} "
        f"slip={slip:+.8f} max_slip={max_slip:+.8f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"contact_spheres={len(spheres)} min_height={min_height:+.8f} max_omega_y={max_omega_y:+.8f} "
        f"qnorm={qnorm:.8f} radius={RADIUS:.3f} width={WIDTH:.3f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, cylinder, spheres = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono cylinder rolling on contact-sphere bed")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.5, -0.9, 0.75), vec(0.75, 0, 0.12))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.5)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

