import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "precise"


STIFFNESS = 2000.0
DAMPING = 20.0
TORQUE = 1.0
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add_fixed_torsion_coil(system):
    coil_body = chrono.ChBody()
    coil_body.SetName("torsional coil visual")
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


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    body = chrono.ChBody()
    body.SetName("torsion arm")
    body.SetMass(1.0)
    body.SetInertiaXX(chrono.ChVector3d(1, 1, 1))
    body.EnableCollision(False)
    arm = chrono.ChVisualShapeBox(0.70, 0.08, 0.08)
    arm.SetColor(color(0.12, 0.38, 0.88))
    body.AddVisualShape(arm, chrono.ChFramed(chrono.ChVector3d(0.35, 0, 0)))
    tip = chrono.ChVisualShapeSphere(0.055)
    tip.SetColor(color(0.92, 0.22, 0.12))
    body.AddVisualShape(tip, chrono.ChFramed(chrono.ChVector3d(0.72, 0, 0)))
    system.AddBody(body)

    frame = chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.QUNIT)
    revolute = chrono.ChLinkLockRevolute()
    revolute.Initialize(body, ground, frame)
    revolute.ForceRz().SetActive(True)
    revolute.ForceRz().SetActuatorForceTorque(TORQUE)
    system.AddLink(revolute)

    spring = chrono.ChLinkRSDA()
    spring.Initialize(body, ground, frame)
    spring.SetRestAngle(0.0)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    rot_shape = chrono.ChVisualShapeRotSpring(0.22, 40)
    rot_shape.SetColor(color(0.02, 0.02, 0.02))
    spring.AddVisualShape(rot_shape)
    system.AddLink(spring)
    add_fixed_torsion_coil(system)
    return system, body, revolute, spring


def simulate(duration, step):
    system, body, revolute, spring = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, body, revolute, spring


def print_state(system, body, revolute, spring):
    angle = body.GetRot().GetCardanAnglesXYZ().z
    omega = body.GetAngVelLocal().z
    static_angle = TORQUE / STIFFNESS
    print(
        f"t={system.GetChTime():.4f} angle_z={angle:+.8f} omega_z={omega:+.8f} "
        f"spring_torque={spring.GetTorque():+.8f} applied_torque={TORQUE:.3f} "
        f"static_angle=T/k={static_angle:+.8f} k={STIFFNESS:.1f} c={DAMPING:.1f} "
        f"bodies={system.GetNumBodies()} links=2"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, body, revolute, spring = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono torsional spring-damper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.6, 0.6, 1.7), chrono.ChVector3d(0.25, 0, 0))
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
