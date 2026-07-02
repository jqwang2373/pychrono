import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

HALF_LENGTH = 0.5
HALF_WIDTH = 0.05
LENGTH = 2.0 * HALF_LENGTH
WIDTH = 2.0 * HALF_WIDTH
MASS_RIGID = 12.0
MASS_POINT = 2.0
INERTIA_RIGID_ZZ = MASS_RIGID * LENGTH * LENGTH / 12.0
OMEGA0 = 4.0
MASS_RELEASE_TIME = 0.1
SUPPORT_RELEASE_TIME = 0.3
STEP = 5.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


PENDULUM_CENTER = vec(-0.5, 0.0, 0.0)
PIVOT = vec(-1.0, 0.0, 0.0)


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def add_pendulum_markers(body):
    for x, radius, tint in (
        (-HALF_LENGTH, 0.045, color(0.06, 0.06, 0.06)),
        (0.0, 0.035, color(0.95, 0.95, 0.95)),
        (HALF_LENGTH, 0.045, color(0.06, 0.06, 0.06)),
    ):
        marker = chrono.ChVisualShapeSphere(radius)
        marker.SetColor(tint)
        body.AddVisualShape(marker, chrono.ChFramed(vec(x, 0.0, 0.0)))


def make_pendulum():
    pendulum = chrono.ChBodyEasyBox(LENGTH, WIDTH, 0.07, 1000.0, True, False)
    pendulum.SetName("switching constraint rigid pendulum")
    pendulum.SetMass(MASS_RIGID)
    pendulum.SetInertiaXX(vec(0.02, 0.02, INERTIA_RIGID_ZZ))
    pendulum.SetPos(PENDULUM_CENTER)
    pendulum.SetPosDt(vec(0.0, OMEGA0 * HALF_LENGTH, 0.0))
    pendulum.SetAngVelLocal(vec(0.0, 0.0, OMEGA0))
    pendulum.EnableCollision(False)
    pendulum.GetVisualShape(0).SetColor(color(0.10, 0.32, 0.86))
    add_pendulum_markers(pendulum)
    return pendulum


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    support = chrono.ChBodyEasyBox(0.18, 0.18, 0.08, 1000.0, True, False)
    support.SetName("switching constraint support")
    support.SetFixed(True)
    support.EnableCollision(False)
    support.SetPos(PIVOT)
    support.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(support)

    reference = chrono.ChBodyEasyBox(3.0, 0.018, 0.018, 1000.0, True, False)
    reference.SetName("release timeline reference")
    reference.SetFixed(True)
    reference.EnableCollision(False)
    reference.SetPos(vec(-1.0, -0.36, 0.0))
    reference.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(reference)

    pendulum = make_pendulum()
    system.AddBody(pendulum)

    point_mass = chrono.ChBodyEasySphere(0.075, 1000.0, True, False)
    point_mass.SetName("released point mass")
    point_mass.SetMass(MASS_POINT)
    point_mass.SetInertiaXX(vec(0.004, 0.004, 0.004))
    point_mass.SetPos(PENDULUM_CENTER)
    point_mass.SetPosDt(vec(0.0, OMEGA0 * HALF_LENGTH, 0.0))
    point_mass.EnableCollision(False)
    point_mass.GetVisualShape(0).SetColor(color(0.94, 0.64, 0.08))
    system.AddBody(point_mass)

    support_joint = chrono.ChLinkLockRevolute()
    support_joint.SetName("support revolute released at 0.3 s")
    support_joint.Initialize(pendulum, support, chrono.ChFramed(PIVOT))
    system.AddLink(support_joint)

    mass_coupling = chrono.ChLinkLockSpherical()
    mass_coupling.SetName("point mass spherical coupling released at 0.1 s")
    mass_coupling.Initialize(point_mass, pendulum, chrono.ChFramed(PENDULUM_CENTER))
    system.AddLink(mass_coupling)

    return system, {
        "pendulum": pendulum,
        "point_mass": point_mass,
        "support_joint": support_joint,
        "mass_coupling": mass_coupling,
        "mass_released": False,
        "support_released": False,
    }


def apply_switches(system, items):
    time = system.GetChTime()
    if time > MASS_RELEASE_TIME and not items["mass_released"]:
        items["mass_coupling"].SetDisabled(True)
        items["mass_released"] = True
    if time > SUPPORT_RELEASE_TIME and not items["support_released"]:
        items["support_joint"].SetDisabled(True)
        items["support_released"] = True


def pivot_error(pendulum):
    current = pendulum.TransformPointLocalToParent(vec(-HALF_LENGTH, 0.0, 0.0))
    return norm(current - PIVOT)


def run_no_vis(duration, step):
    system, items = build_system()
    max_mass_separation = 0.0
    max_pivot_error_before_release = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        apply_switches(system, items)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        separation = norm(items["point_mass"].GetPos() - items["pendulum"].GetPos())
        max_mass_separation = max(max_mass_separation, separation)
        if not items["support_released"]:
            max_pivot_error_before_release = max(max_pivot_error_before_release, pivot_error(items["pendulum"]))
    apply_switches(system, items)

    pendulum = items["pendulum"]
    point_mass = items["point_mass"]
    angle_z = pendulum.GetRot().GetCardanAnglesXYZ().z
    separation = norm(point_mass.GetPos() - pendulum.GetPos())
    print(
        f"t={system.GetChTime():.4f} pendulum=({pendulum.GetPos().x:+.8f},{pendulum.GetPos().y:+.8f},{pendulum.GetPos().z:+.8f}) "
        f"mass=({point_mass.GetPos().x:+.8f},{point_mass.GetPos().y:+.8f},{point_mass.GetPos().z:+.8f}) "
        f"angle_z={angle_z:+.8f} omega_z={pendulum.GetAngVelLocal().z:+.8f} "
        f"mass_coupled={int(not items['mass_coupling'].IsDisabled())} support_active={int(not items['support_joint'].IsDisabled())} "
        f"mass_release={MASS_RELEASE_TIME:+.6f} support_release={SUPPORT_RELEASE_TIME:+.6f} "
        f"mass_separation={separation:+.8f} max_mass_separation={max_mass_separation:+.8f} "
        f"pivot_error={pivot_error(pendulum):+.3e} max_pivot_error_before_release={max_pivot_error_before_release:+.3e} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono switching constraint pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(-0.7, 0.45, 2.4), vec(-0.7, -0.25, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        apply_switches(system, items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

