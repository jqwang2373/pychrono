import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
WIDTH = 0.1
MASS_ARM = 120.0
GRAVITY = 9.81
STEP = 1.0e-3
HINGE_LOCAL = chrono.ChVector3d(-0.5 * LENGTH, 0.0, 0.0)
ARM_END_LOCAL = chrono.ChVector3d(0.5 * LENGTH, 0.0, 0.0)
ACT1_GROUND_MOUNT = chrono.ChVector3d(0.0, -0.25 * LENGTH - 0.5 * WIDTH, 0.0)
ACT1_ARM_MOUNT = chrono.ChVector3d(-0.25 * LENGTH, -0.5 * WIDTH, 0.0)
ACT2_ARM1_MOUNT = chrono.ChVector3d(0.25 * LENGTH, -0.5 * WIDTH, 0.0)
ACT2_ARM2_MOUNT = chrono.ChVector3d(-0.25 * LENGTH, -0.5 * WIDTH, 0.0)
ACT1_L0 = math.sqrt(2.0 * (0.25 * LENGTH) ** 2)
ACT2_L0 = math.sqrt(2.0 * (0.25 * LENGTH - 0.5 * WIDTH) ** 2)
PISTON_AREA = 0.01
INITIAL_PRESSURE = 2.0e6
SERVO_STIFFNESS = 3.2e6
SERVO_DAMPING = 2.0e5
HYDRAULIC_VISUAL_OFFSET = chrono.ChVector3d(0.0, 0.0, 0.105)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def target_command(time, frequency_scale):
    return max(0.5, min(1.5, 1.0 - math.cos(frequency_scale * math.pi * time)))


def actuator1_target_length(time):
    return (target_command(time, 1.0) - 0.5) * 0.15 + ACT1_L0


def actuator2_target_length(time):
    return (target_command(time, 2.0) - 0.5) * 0.20 + ACT2_L0


class HydraulicServoForce(chrono.ForceFunctor):
    def __init__(self, target_function):
        super().__init__()
        self.target_function = target_function
        self.force = 0.0
        self.length = target_function(0.0)
        self.velocity = 0.0
        self.target = target_function(0.0)
        self.pressures = (INITIAL_PRESSURE, INITIAL_PRESSURE)
        self.valves = (0.0, 0.0)

    def evaluate(self, time, rest_length, length, vel, link):
        self.length = length
        self.velocity = vel
        self.target = self.target_function(time)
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


def make_sphere(system, name, radius, tint):
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


class HydraulicVisual:
    def __init__(self, system, name, barrel_radius, rod_radius, tint):
        self.barrel = MutableSegment(system, f"{name} cylinder barrel", tint, max(4, int(barrel_radius * 220)))
        self.rod = MutableSegment(system, f"{name} piston rod", color(0.78, 0.78, 0.80), max(3, int(rod_radius * 220)))
        self.target = MutableSegment(system, f"{name} target guide", color(0.92, 0.56, 0.08), 3)
        self.base = make_sphere(system, f"{name} base marker", max(0.018, barrel_radius * 0.75), color(0.16, 0.16, 0.18))
        self.rod_marker = make_sphere(system, f"{name} rod marker", max(0.015, rod_radius * 0.95), color(0.16, 0.16, 0.18))

    def update(self, point_base, point_rod, target_length):
        point_base = point_base + HYDRAULIC_VISUAL_OFFSET
        point_rod = point_rod + HYDRAULIC_VISUAL_OFFSET
        axis = point_rod - point_base
        length = axis.Length()
        if length < 1.0e-12:
            split = point_base
            target = point_base
        else:
            direction = vec(axis.x, axis.y, axis.z)
            direction.Normalize()
            split = point_base + direction * min(length, max(0.56 * length, target_length * 0.50))
            target = point_base + direction * target_length
        self.barrel.update(point_base, split)
        self.rod.update(split, point_rod)
        self.target.update(point_rod, target)
        self.base.SetPos(point_base)
        self.rod_marker.SetPos(point_rod)


def make_ground(system):
    ground = chrono.ChBody()
    ground.SetName("hydraulic two-arm ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    floor = chrono.ChVisualShapeBox(2.0, 1.55, 0.018)
    floor.SetColor(color(0.70, 0.71, 0.69))
    floor.SetOpacity(0.30)
    ground.AddVisualShape(floor, chrono.ChFramed(vec(0.72, -0.34, -0.22)))
    hinge = chrono.ChVisualShapeCylinder(0.065, 0.18)
    hinge.SetColor(color(0.78, 0.78, 0.80))
    ground.AddVisualShape(hinge, chrono.ChFramed(vec(0.0, 0.0, 0.0)))
    mount = chrono.ChVisualShapeCylinder(0.040, 0.16)
    mount.SetColor(color(0.18, 0.18, 0.19))
    ground.AddVisualShape(mount, chrono.ChFramed(ACT1_GROUND_MOUNT))
    system.AddBody(ground)
    return ground


def add_local_sphere(body, local, radius, tint):
    shape = chrono.ChVisualShapeSphere(radius)
    shape.SetColor(tint)
    body.AddVisualShape(shape, chrono.ChFramed(local))


def add_local_cylinder(body, local, radius, height, tint):
    shape = chrono.ChVisualShapeCylinder(radius, height)
    shape.SetColor(tint)
    body.AddVisualShape(shape, chrono.ChFramed(local))


def make_arm(system, name, position, rotation, outer_mount):
    arm = chrono.ChBodyEasyBox(LENGTH, 0.75 * WIDTH, 1.4 * WIDTH, 1000.0, True, False)
    arm.SetName(name)
    arm.EnableCollision(False)
    arm.SetMass(MASS_ARM)
    arm.SetInertiaXX(vec(0.12, 10.0, 10.1))
    arm.SetPos(position)
    arm.SetRot(rotation)
    arm.GetVisualShape(0).SetColor(color(0.10, 0.42, 0.86))
    add_local_cylinder(arm, HINGE_LOCAL, 0.055, 0.15, color(0.10, 0.42, 0.86))
    add_local_cylinder(arm, HINGE_LOCAL, 0.025, 0.16, color(0.78, 0.78, 0.80))
    add_local_sphere(arm, vec(0.0, 0.0, 0.0), 0.030, color(0.92, 0.56, 0.08))
    add_local_sphere(arm, HINGE_LOCAL, 0.032, color(0.78, 0.78, 0.80))
    add_local_sphere(arm, ARM_END_LOCAL, 0.030, color(0.78, 0.78, 0.80))
    add_local_sphere(arm, ACT1_ARM_MOUNT, 0.026, color(0.04, 0.04, 0.045))
    if outer_mount:
        add_local_sphere(arm, ACT2_ARM1_MOUNT, 0.026, color(0.04, 0.04, 0.045))
    system.AddBody(arm)
    return arm


def add_revolute(system, body_a, body_b, frame, name):
    joint = chrono.ChLinkLockRevolute()
    joint.SetName(name)
    joint.Initialize(body_a, body_b, frame)
    system.AddLink(joint)
    return joint


def add_actuator(system, name, rod_body, base_body, rod_local, base_local, rest_length, target_function):
    actuator = chrono.ChLinkTSDA()
    actuator.SetName(name)
    actuator.Initialize(rod_body, base_body, True, rod_local, base_local)
    actuator.SetRestLength(rest_length)
    actuator._servo = HydraulicServoForce(target_function)
    actuator.RegisterForceFunctor(actuator._servo)
    system.AddLink(actuator)
    return actuator


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))
    ground = make_ground(system)
    arm1 = make_arm(system, "hydraulic first arm", vec(0.5 * LENGTH, 0.0, 0.0), chrono.QUNIT, True)
    arm2 = make_arm(system, "hydraulic second arm", vec(LENGTH, -0.5 * LENGTH, 0.0), chrono.QuatFromAngleZ(-0.5 * math.pi), False)
    ground_joint = add_revolute(system, arm1, ground, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.QUNIT), "ground hinge")
    elbow_joint = add_revolute(system, arm2, arm1, chrono.ChFramed(vec(LENGTH, 0.0, 0.0), chrono.QUNIT), "elbow hinge")
    actuator1 = add_actuator(system, "ground-to-arm hydraulic actuator", arm1, ground, ACT1_ARM_MOUNT, ACT1_GROUND_MOUNT, ACT1_L0, actuator1_target_length)
    actuator2 = add_actuator(system, "arm-to-arm hydraulic actuator", arm2, arm1, ACT2_ARM2_MOUNT, ACT2_ARM1_MOUNT, ACT2_L0, actuator2_target_length)
    visual1 = HydraulicVisual(system, "actuator1", 0.55 * WIDTH, 0.30 * WIDTH, color(0.92, 0.45, 0.10))
    visual2 = HydraulicVisual(system, "actuator2", 0.45 * WIDTH, 0.20 * WIDTH, color(0.96, 0.55, 0.12))
    items = {"ground": ground, "arm1": arm1, "arm2": arm2, "ground_joint": ground_joint, "elbow_joint": elbow_joint, "actuator1": actuator1, "actuator2": actuator2, "visual1": visual1, "visual2": visual2}
    update_visuals(system, items)
    return system, items


def actuator_points(actuator):
    return actuator.GetPoint2Abs(), actuator.GetPoint1Abs()


def update_visuals(system, items):
    base1, rod1 = actuator_points(items["actuator1"])
    base2, rod2 = actuator_points(items["actuator2"])
    time = system.GetChTime()
    items["visual1"].update(base1, rod1, actuator1_target_length(time))
    items["visual2"].update(base2, rod2, actuator2_target_length(time))


def ground_gap(arm1):
    return norm(arm1.TransformPointLocalToParent(HINGE_LOCAL) - vec(0.0, 0.0, 0.0))


def elbow_gap(arm1, arm2):
    p1 = arm1.TransformPointLocalToParent(ARM_END_LOCAL)
    p2 = arm2.TransformPointLocalToParent(HINGE_LOCAL)
    return norm(p1 - p2)


def run_no_vis(duration, step):
    system, items = build_system()
    max_ground_gap = 0.0
    max_elbow_gap = 0.0
    max_len_error1 = 0.0
    max_len_error2 = 0.0
    max_force1 = 0.0
    max_force2 = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system, items)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        t = system.GetChTime()
        actuator1 = items["actuator1"]
        actuator2 = items["actuator2"]
        max_ground_gap = max(max_ground_gap, ground_gap(items["arm1"]))
        max_elbow_gap = max(max_elbow_gap, elbow_gap(items["arm1"], items["arm2"]))
        max_len_error1 = max(max_len_error1, abs(actuator1_target_length(t) - actuator1.GetLength()))
        max_len_error2 = max(max_len_error2, abs(actuator2_target_length(t) - actuator2.GetLength()))
        max_force1 = max(max_force1, abs(actuator1.GetForce()))
        max_force2 = max(max_force2, abs(actuator2.GetForce()))
    update_visuals(system, items)
    t = system.GetChTime()
    a1 = items["actuator1"]
    a2 = items["actuator2"]
    s1 = a1._servo
    s2 = a2._servo
    ang1 = items["arm1"].GetRot().GetCardanAnglesXYZ().z
    ang2 = items["arm2"].GetRot().GetCardanAnglesXYZ().z
    print(
        f"t={t:.4f} angles=({ang1:+.8f},{ang2:+.8f}) lengths=({a1.GetLength():+.8f},{a2.GetLength():+.8f}) "
        f"targets=({actuator1_target_length(t):+.8f},{actuator2_target_length(t):+.8f}) length_errors=({actuator1_target_length(t)-a1.GetLength():+.8f},{actuator2_target_length(t)-a2.GetLength():+.8f}) "
        f"max_length_errors=({max_len_error1:+.8f},{max_len_error2:+.8f}) forces=({a1.GetForce():+.8f},{a2.GetForce():+.8f}) max_forces=({max_force1:+.8f},{max_force2:+.8f}) "
        f"pressures1=({s1.pressures[0]:+.3f},{s1.pressures[1]:+.3f}) pressures2=({s2.pressures[0]:+.3f},{s2.pressures[1]:+.3f}) "
        f"valves=({s1.valves[0]:+.8f},{s1.valves[1]:+.8f};{s2.valves[0]:+.8f},{s2.valves[1]:+.8f}) ground_gap={ground_gap(items['arm1']):+.3e} elbow_gap={elbow_gap(items['arm1'], items['arm2']):+.3e} "
        f"max_ground_gap={max_ground_gap:+.3e} max_elbow_gap={max_elbow_gap:+.3e} arm_mass={MASS_ARM:+.6f} piston_area={PISTON_AREA:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono two-arm hydraulic actuator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.35, -1.95, 1.20), vec(0.72, -0.35, 0.0))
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
    parser.add_argument("--duration", type=float, default=1.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

