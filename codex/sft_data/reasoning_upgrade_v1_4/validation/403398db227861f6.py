import argparse

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

TORQUE_Z = 1.0
INERTIA_Z = 1.0
MASS = 1.0
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def add_fixed_hub(system):
    hub_body = chrono.ChBody()
    hub_body.SetName("visible fixed revolute hub")
    hub_body.SetFixed(True)
    hub_body.EnableCollision(False)
    hub = chrono.ChVisualShapeCylinder(0.11, 0.10)
    hub.SetColor(color(0.06, 0.06, 0.06))
    hub_body.AddVisualShape(hub, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.Q_ROTATE_Y_TO_Z))
    axis = chrono.ChVisualShapeCylinder(0.018, 0.34)
    axis.SetColor(color(0.02, 0.02, 0.02))
    hub_body.AddVisualShape(axis, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.Q_ROTATE_Y_TO_Z))
    system.AddBody(hub_body)
    return hub_body


def add_arm(system):
    arm_body = chrono.ChBody()
    arm_body.SetName("torque driven revolute z arm")
    arm_body.SetMass(MASS)
    arm_body.SetInertiaXX(vec(1.0, 1.0, INERTIA_Z))
    arm_body.SetPos(vec(0.0, 0.0, 0.0))
    arm_body.EnableCollision(False)
    arm = chrono.ChVisualShapeBox(0.72, 0.08, 0.08)
    arm.SetColor(color(0.15, 0.42, 0.90))
    arm_body.AddVisualShape(arm, chrono.ChFramed(vec(0.36, 0.0, 0.0)))
    tip = chrono.ChVisualShapeSphere(0.055)
    tip.SetColor(color(0.92, 0.22, 0.12))
    arm_body.AddVisualShape(tip, chrono.ChFramed(vec(0.74, 0.0, 0.0)))
    system.AddBody(arm_body)
    return arm_body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    hub = add_fixed_hub(system)
    arm = add_arm(system)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("z axis torque revolute")
    joint.Initialize(arm, hub, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.QUNIT))
    joint.ForceRz().SetActive(True)
    joint.ForceRz().SetActuatorForceTorque(TORQUE_Z)
    system.AddLink(joint)
    system.DoAssembly(0)
    return system, {"hub": hub, "arm": arm, "joint": joint}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    t = system.GetChTime()
    arm = items["arm"]
    angle_z = arm.GetRot().GetCardanAnglesXYZ().z
    omega_z = arm.GetAngVelLocal().z
    expected_omega = TORQUE_Z / INERTIA_Z * t
    expected_angle = 0.5 * TORQUE_Z / INERTIA_Z * t * t
    tip = arm.TransformPointLocalToParent(vec(0.74, 0.0, 0.0))
    print(
        f"t={t:.4f} angle_z={angle_z:+.8f} omega_z={omega_z:+.8f} torque_z={TORQUE_Z:+.3f} "
        f"expected_angle={expected_angle:+.8f} expected_omega={expected_omega:+.8f} "
        f"angle_error={angle_z - expected_angle:+.3e} omega_error={omega_z - expected_omega:+.3e} "
        f"tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f}) inertia_z={INERTIA_Z:.1f} mass={MASS:.1f} "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links={system.GetNumLinks()} joint=ChLinkLockRevolute "
        f"axis=z force_rz_active=True all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono revolute-Z torque arm")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.6, 0.55, 1.75), vec(0.25, 0.0, 0.0))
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
