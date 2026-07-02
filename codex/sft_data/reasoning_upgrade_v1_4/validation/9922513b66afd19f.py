import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

STIFFNESS = 2000.0
DAMPING = 20.0
TORQUE = 1.0
STEP = 0.001
INERTIA_Z = 1.0


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add_torsion_coil_cue(system):
    coil_body = chrono.ChBody()
    coil_body.SetName("fixed rotational coil cue")
    coil_body.SetFixed(True)
    coil_body.EnableCollision(False)
    line = chrono.ChLinePoly(140)
    for i in range(140):
        s = i / 139.0
        angle = 7.0 * 2.0 * chrono.CH_PI * s
        radius = 0.07 + 0.12 * s
        line.SetPoint(i, chrono.ChVector3d(radius * math.cos(angle), radius * math.sin(angle), 0.06))
    shape = chrono.ChVisualShapeLine()
    shape.SetLineGeometry(line)
    shape.SetThickness(3)
    shape.SetColor(color(0.02, 0.02, 0.02))
    coil_body.AddVisualShape(shape)
    system.AddBody(coil_body)
    return coil_body


def make_visible_support():
    support = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.08, 0.08, 1000.0, True, False)
    support.SetName("fixed visible z-axis hub")
    support.SetFixed(True)
    support.SetPos(chrono.ChVector3d(0.0, 0.0, 0.0))
    support.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    return support


def make_arm():
    arm = chrono.ChBody()
    arm.SetName("torsional spring arm")
    arm.SetMass(1.0)
    arm.SetInertiaXX(chrono.ChVector3d(1.0, 1.0, INERTIA_Z))
    arm.EnableCollision(False)

    arm_shape = chrono.ChVisualShapeBox(0.70, 0.08, 0.08)
    arm_shape.SetColor(color(0.12, 0.38, 0.88))
    arm.AddVisualShape(arm_shape, chrono.ChFramed(chrono.ChVector3d(0.35, 0.0, 0.0)))

    tip = chrono.ChVisualShapeSphere(0.055)
    tip.SetColor(color(0.92, 0.22, 0.12))
    arm.AddVisualShape(tip, chrono.ChFramed(chrono.ChVector3d(0.72, 0.0, 0.0)))
    return arm


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0.0, 0.0, 0.0))

    support = make_visible_support()
    system.AddBody(support)

    arm = make_arm()
    system.AddBody(arm)

    frame = chrono.ChFramed(chrono.ChVector3d(0.0, 0.0, 0.0), chrono.QUNIT)
    revolute = chrono.ChLinkLockRevolute()
    revolute.Initialize(arm, support, frame)
    revolute.ForceRz().SetActive(True)
    revolute.ForceRz().SetActuatorForceTorque(TORQUE)
    system.AddLink(revolute)

    spring = chrono.ChLinkRSDA()
    spring.Initialize(arm, support, frame)
    spring.SetRestAngle(0.0)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    rot_shape = chrono.ChVisualShapeRotSpring(0.22, 40)
    rot_shape.SetColor(color(0.02, 0.02, 0.02))
    spring.AddVisualShape(rot_shape)
    system.AddLink(spring)

    coil_cue = add_torsion_coil_cue(system)
    return system, {"support": support, "arm": arm, "revolute": revolute, "spring": spring, "coil_cue": coil_cue}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    arm = items["arm"]
    spring = items["spring"]
    angle = arm.GetRot().GetCardanAnglesXYZ().z
    omega = arm.GetAngVelLocal().z
    rsda_torque = spring.GetTorque()
    resisting_torque = -rsda_torque
    model_resisting_torque = -STIFFNESS * angle - DAMPING * omega
    print(
        f"t={system.GetChTime():.4f} angle_z={angle:+.8f} omega_z={omega:+.8f} "
        f"rsda_torque_reported={rsda_torque:+.8f} resisting_torque={resisting_torque:+.8f} "
        f"model_resisting_torque={model_resisting_torque:+.8f} "
        f"resisting_torque_error={resisting_torque - model_resisting_torque:+.3e} applied_torque={TORQUE:.3f} "
        f"static_angle=T/k={TORQUE / STIFFNESS:+.8f} k={STIFFNESS:.1f} c={DAMPING:.1f} "
        f"inertia_z={INERTIA_Z:.1f} bodies={system.GetNumBodies()} visible_bodies=3 "
        f"links={system.GetNumLinks()} revolute_axis=z spring=ChLinkRSDA "
        f"spring_visual=ChVisualShapeRotSpring all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono torsional spring-damper arm")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.6, 0.6, 1.7), chrono.ChVector3d(0.25, 0.0, 0.0))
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
