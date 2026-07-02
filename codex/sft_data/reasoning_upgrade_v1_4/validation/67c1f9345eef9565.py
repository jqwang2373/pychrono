import argparse

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 1.0
WIDTH = 0.1
MASS = 12.0
INITIAL_ANGULAR_SPEED = 2.0
GRAVITY = 9.81
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed revolute support")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    pivot = vec(-LENGTH, LENGTH, 0.0)
    pendulum = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    pendulum.SetName("rigid rectangular pendulum")
    pendulum.SetMass(MASS)
    inertia_zz = MASS * LENGTH * LENGTH / 12.0
    pendulum.SetInertiaXX(vec(0.02, inertia_zz, inertia_zz))
    pendulum.SetPos(vec(-0.5 * LENGTH, LENGTH, 0.0))
    pendulum.SetAngVelLocal(vec(0.0, 0.0, INITIAL_ANGULAR_SPEED))
    pendulum.EnableCollision(False)
    pendulum.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    system.AddBody(pendulum)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("left-end revolute pivot")
    joint.Initialize(pendulum, ground, chrono.ChFramed(pivot))
    system.AddLink(joint)

    pivot_marker = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    pivot_marker.SetName("black pivot marker")
    pivot_marker.SetFixed(True)
    pivot_marker.EnableCollision(False)
    pivot_marker.SetPos(pivot)
    pivot_marker.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(pivot_marker)

    reference = chrono.ChBodyEasyBox(1.4, 0.02, 0.02, 1000.0, True, False)
    reference.SetName("gray floor reference")
    reference.SetFixed(True)
    reference.EnableCollision(False)
    reference.SetPos(vec(-0.55, -0.08, 0.0))
    reference.GetVisualShape(0).SetColor(color(0.5, 0.5, 0.5))
    system.AddBody(reference)

    return system, {"ground": ground, "pendulum": pendulum, "joint": joint, "pivot": pivot, "pivot_marker": pivot_marker, "reference": reference}


def local_root_error(pendulum, pivot):
    root = pendulum.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    return (root - pivot).Length()


def tip_position(pendulum):
    return pendulum.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))


def run_no_vis(duration, step):
    system, items = make_system()
    pendulum = items["pendulum"]
    pivot = items["pivot"]
    inertia_pivot_z = MASS * LENGTH * LENGTH / 3.0
    initial_energy = 0.5 * inertia_pivot_z * INITIAL_ANGULAR_SPEED**2 + MASS * GRAVITY * pendulum.GetPos().y
    max_pivot_error = local_root_error(pendulum, pivot)

    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_pivot_error = max(max_pivot_error, local_root_error(pendulum, pivot))

    pos = pendulum.GetPos()
    tip = tip_position(pendulum)
    angle_z = pendulum.GetRot().GetCardanAnglesXYZ().z
    omega_z = pendulum.GetAngVelParent().z
    energy = 0.5 * inertia_pivot_z * omega_z * omega_z + MASS * GRAVITY * pos.y
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) angle_z={angle_z:+.8f} omega_z={omega_z:+.8f} "
        f"pivot_error={local_root_error(pendulum, pivot):+.3e} max_pivot_error={max_pivot_error:+.3e} "
        f"inertia_pivot_z={inertia_pivot_z:+.8f} energy_delta={energy-initial_energy:+.6e} "
        f"mass={MASS:+.6f} gravity=(+0.000,-9.810,+0.000) joint=ChLinkLockRevolute axis=z "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = make_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono rigid pendulum with revolute support")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(-0.55, 1.0, 2.5), vec(-0.55, 0.55, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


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
