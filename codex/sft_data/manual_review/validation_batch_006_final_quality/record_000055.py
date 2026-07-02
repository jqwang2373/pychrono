import argparse

import pychrono as chrono

RECORD_VARIANT = "precise"


TORQUE_Z = 1.0
STEP = 0.001
INERTIA_Z = 1.0


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    body = chrono.ChBody()
    body.SetName("revolute z arm")
    body.SetMass(1.0)
    body.SetInertiaXX(chrono.ChVector3d(1, 1, INERTIA_Z))
    body.SetPos(chrono.ChVector3d(0, 0, 0))
    body.EnableCollision(False)

    arm = chrono.ChVisualShapeBox(0.72, 0.08, 0.08)
    arm.SetColor(color(0.15, 0.42, 0.90))
    body.AddVisualShape(arm, chrono.ChFramed(chrono.ChVector3d(0.36, 0, 0)))
    hub = chrono.ChVisualShapeCylinder(0.10, 0.08)
    hub.SetColor(color(0.10, 0.10, 0.10))
    body.AddVisualShape(hub, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.Q_ROTATE_Y_TO_Z))
    tip = chrono.ChVisualShapeSphere(0.055)
    tip.SetColor(color(0.92, 0.22, 0.12))
    body.AddVisualShape(tip, chrono.ChFramed(chrono.ChVector3d(0.74, 0, 0)))
    system.AddBody(body)

    joint = chrono.ChLinkLockRevolute()
    joint.Initialize(body, ground, chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.QUNIT))
    joint.ForceRz().SetActive(True)
    joint.ForceRz().SetActuatorForceTorque(TORQUE_Z)
    system.AddLink(joint)
    return system, body, joint


def simulate(duration, step):
    system, body, joint = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, body, joint


def print_state(system, body, joint):
    t = system.GetChTime()
    angle_z = body.GetRot().GetCardanAnglesXYZ().z
    omega_z = body.GetAngVelLocal().z
    expected_omega = TORQUE_Z / INERTIA_Z * t
    expected_angle = 0.5 * TORQUE_Z / INERTIA_Z * t * t
    print(
        f"t={t:.4f} angle_z={angle_z:+.8f} omega_z={omega_z:+.8f} torque_z={TORQUE_Z:+.3f} "
        f"expected_angle={expected_angle:+.8f} expected_omega={expected_omega:+.8f} "
        f"angle_error={angle_z - expected_angle:+.3e} omega_error={omega_z - expected_omega:+.3e} "
        f"bodies={system.GetNumBodies()} links=1"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, body, joint = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono revolute-z torque")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.6, 0.55, 1.75), chrono.ChVector3d(0.25, 0, 0))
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
