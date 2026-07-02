import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
WIDTH = 0.1
THICKNESS = 0.01
MASS_ARM = 120.0
GRAVITY = 9.81
STEP = 1.0e-3
GROUND_MOUNT = chrono.ChVector3d(0.0, -0.25 * LENGTH, 0.0)
ARM_MOUNT_LOCAL = chrono.ChVector3d(-0.25 * LENGTH, 0.0, 0.0)
HINGE_LOCAL = chrono.ChVector3d(-0.5 * LENGTH, 0.0, 0.0)
ACTUATOR_L0 = math.sqrt(2.0 * (0.25 * LENGTH) ** 2)
PISTON_AREA = 0.01
INITIAL_PRESSURE = 2.0e6
SERVO_STIFFNESS = 3.2e6
SERVO_DAMPING = 2.0e5


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def actuator_target_length(time):
    command = max(0.5, min(1.5, 1.0 - math.cos(time * math.pi)))
    return (command - 0.5) * 0.1 + ACTUATOR_L0


class HydraulicServoForce(chrono.ForceFunctor):
    def __init__(self):
        super().__init__()
        self.force = 0.0
        self.length = ACTUATOR_L0
        self.velocity = 0.0
        self.target = ACTUATOR_L0
        self.pressures = (INITIAL_PRESSURE, INITIAL_PRESSURE)
        self.valves = (0.0, 0.0)

    def evaluate(self, time, rest_length, length, vel, link):
        self.length = length
        self.velocity = vel
        self.target = actuator_target_length(time)
        error = self.target - length
        self.valves = (2.0 * error, -2.0 * error)
        self.force = SERVO_STIFFNESS * error - SERVO_DAMPING * vel
        pressure_delta = max(-1.6e7, min(1.6e7, self.force / max(PISTON_AREA, 1.0e-9)))
        self.pressures = (INITIAL_PRESSURE + 0.5 * pressure_delta, INITIAL_PRESSURE - 0.5 * pressure_delta)
        return self.force


class MutableSegment:
    def __init__(self, system, name, tint, thickness):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, a, b):
        self.shape.SetLineGeometry(chrono.ChLineSegment(a, b))
        self.body.UpdateVisualModel()


def make_sphere(system, name, radius, tint, fixed=True):
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


class HydraulicVisual:
    def __init__(self, system):
        self.barrel = MutableSegment(system, "hydraulic blue cylinder barrel", color(0.08, 0.22, 0.82), 11)
        self.rod = MutableSegment(system, "hydraulic silver piston rod", color(0.78, 0.78, 0.80), 7)
        self.target = MutableSegment(system, "hydraulic target length guide", color(0.92, 0.56, 0.08), 3)
        self.ground_mount = make_sphere(system, "hydraulic ground mount marker", 0.045, color(0.16, 0.16, 0.18))
        self.arm_mount = make_sphere(system, "hydraulic arm mount marker", 0.040, color(0.16, 0.16, 0.18))

    def update(self, ground_point, rod_point, target_length):
        axis = rod_point - ground_point
        length = axis.Length()
        if length < 1.0e-12:
            split = ground_point
            target = ground_point
        else:
            direction = vec(axis.x, axis.y, axis.z)
            direction.Normalize()
            split = ground_point + direction * min(length, max(0.45 * length, 0.62 * ACTUATOR_L0))
            target = ground_point + direction * target_length
        self.barrel.update(ground_point, split)
        self.rod.update(split, rod_point)
        self.target.update(rod_point, target)
        self.ground_mount.SetPos(ground_point)
        self.arm_mount.SetPos(rod_point)


def make_ground(system):
    ground = chrono.ChBody()
    ground.SetName("hydraulic actuator ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    floor = chrono.ChVisualShapeBox(1.45, 0.95, 0.018)
    floor.SetColor(color(0.70, 0.71, 0.69))
    floor.SetOpacity(0.32)
    ground.AddVisualShape(floor, chrono.ChFramed(vec(0.35, 0.0, -0.20)))
    hinge = chrono.ChVisualShapeCylinder(0.065, 0.18)
    hinge.SetColor(color(0.78, 0.78, 0.80))
    ground.AddVisualShape(hinge, chrono.ChFramed(vec(0.0, 0.0, 0.0)))
    mount = chrono.ChVisualShapeCylinder(0.040, 0.16)
    mount.SetColor(color(0.18, 0.18, 0.19))
    ground.AddVisualShape(mount, chrono.ChFramed(GROUND_MOUNT))
    system.AddBody(ground)
    return ground


def make_arm(system):
    arm = chrono.ChBodyEasyBox(LENGTH, WIDTH, THICKNESS, 1000.0, True, False)
    arm.SetName("hydraulic one-arm rigid body")
    arm.EnableCollision(False)
    arm.SetMass(MASS_ARM)
    arm.SetInertiaXX(vec(0.10, 10.0, 10.1))
    arm.SetPos(vec(0.5 * LENGTH, 0.0, 0.0))
    arm.GetVisualShape(0).SetColor(color(0.10, 0.42, 0.86))
    for local, radius, tint in (
        (HINGE_LOCAL, 0.045, color(0.78, 0.78, 0.80)),
        (vec(0.0, 0.0, 0.0), 0.033, color(0.92, 0.56, 0.08)),
        (ARM_MOUNT_LOCAL, 0.036, color(0.04, 0.04, 0.045)),
    ):
        marker = chrono.ChVisualShapeSphere(radius)
        marker.SetColor(tint)
        arm.AddVisualShape(marker, chrono.ChFramed(local))
    pin = chrono.ChVisualShapeCylinder(0.055, 0.14)
    pin.SetColor(color(0.78, 0.78, 0.80))
    arm.AddVisualShape(pin, chrono.ChFramed(HINGE_LOCAL))
    system.AddBody(arm)
    return arm


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))
    ground = make_ground(system)
    arm = make_arm(system)

    hinge = chrono.ChLinkLockRevolute()
    hinge.SetName("arm hinge revolute")
    hinge.Initialize(arm, ground, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.QUNIT))
    system.AddLink(hinge)

    actuator = chrono.ChLinkTSDA()
    actuator.SetName("servo hydraulic actuator force link")
    actuator.Initialize(arm, ground, True, ARM_MOUNT_LOCAL, GROUND_MOUNT)
    actuator.SetRestLength(ACTUATOR_L0)
    actuator._servo = HydraulicServoForce()
    actuator.RegisterForceFunctor(actuator._servo)
    system.AddLink(actuator)

    visual = HydraulicVisual(system)
    items = {"ground": ground, "arm": arm, "hinge": hinge, "actuator": actuator, "visual": visual}
    update_visuals(system, items)
    return system, items


def actuator_points(items):
    return items["actuator"].GetPoint2Abs(), items["actuator"].GetPoint1Abs()


def update_visuals(system, items):
    ground_point, rod_point = actuator_points(items)
    items["visual"].update(ground_point, rod_point, actuator_target_length(system.GetChTime()))


def hinge_gap(arm):
    return norm(arm.TransformPointLocalToParent(HINGE_LOCAL) - vec(0.0, 0.0, 0.0))


def run_no_vis(duration, step):
    system, items = build_system()
    actuator = items["actuator"]
    max_abs_force = 0.0
    max_length_error = 0.0
    max_hinge_gap = 0.0
    min_angle = 0.0
    max_angle = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system, items)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        angle = items["arm"].GetRot().GetCardanAnglesXYZ().z
        length_error = actuator_target_length(system.GetChTime()) - actuator.GetLength()
        max_abs_force = max(max_abs_force, abs(actuator.GetForce()))
        max_length_error = max(max_length_error, abs(length_error))
        max_hinge_gap = max(max_hinge_gap, hinge_gap(items["arm"]))
        min_angle = min(min_angle, angle)
        max_angle = max(max_angle, angle)
    update_visuals(system, items)

    arm = items["arm"]
    servo = actuator._servo
    angle = arm.GetRot().GetCardanAnglesXYZ().z
    target = actuator_target_length(system.GetChTime())
    length = actuator.GetLength()
    print(
        f"t={system.GetChTime():.4f} angle_z={angle:+.8f} angle_range=({min_angle:+.8f},{max_angle:+.8f}) "
        f"length={length:+.8f} target={target:+.8f} length_error={target - length:+.8f} max_length_error={max_length_error:+.8f} "
        f"force={actuator.GetForce():+.8f} max_abs_force={max_abs_force:+.8f} pressureA={servo.pressures[0]:+.3f} pressureB={servo.pressures[1]:+.3f} "
        f"valveA={servo.valves[0]:+.8f} valveB={servo.valves[1]:+.8f} hinge_gap={hinge_gap(arm):+.3e} max_hinge_gap={max_hinge_gap:+.3e} "
        f"mass_arm={MASS_ARM:+.6f} piston_area={PISTON_AREA:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono one-arm hydraulic actuator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.85, -1.25, 0.95), vec(0.32, -0.02, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system, items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.4)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

