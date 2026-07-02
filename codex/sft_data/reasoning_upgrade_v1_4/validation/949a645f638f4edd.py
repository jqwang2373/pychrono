import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 1.0
WIDTH = 0.10
MASS = 12.0
GRAVITY = 9.81
STIFFNESS = 5.0e5
DAMPING = 5.0e3
STEP = 1.0e-3
ROWS = [
    ("COM-at-body-origin row", 0.42, 0.00, (0.10, 0.42, 0.88)),
    ("offset-COM row", 0.00, 0.22, (0.88, 0.14, 0.10)),
    ("3D COM row", -0.42, 0.44, (0.14, 0.62, 0.22)),
]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def diagonal_matrix(values):
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for index, value in enumerate(values):
        matrix.SetItem(index, index, float(value))
    return matrix


def yaw_z(body):
    q = body.GetRot()
    return math.atan2(2.0 * (q.e0 * q.e3 + q.e1 * q.e2), 1.0 - 2.0 * (q.e2 * q.e2 + q.e3 * q.e3))


def make_anchor(system, y_offset, z_offset):
    anchor = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    anchor.SetName(f"bushing pendulum support anchor z{z_offset:.2f}")
    anchor.SetFixed(True)
    anchor.SetPos(vec(-LENGTH, LENGTH + y_offset, z_offset))
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)
    return anchor


def make_pendulum(system, label, y_offset, z_offset, tint):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(label)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.03, MASS / 12.0 * LENGTH * LENGTH, MASS / 12.0 * LENGTH * LENGTH))
    body.SetPos(vec(-0.5 * LENGTH, LENGTH + y_offset, z_offset))
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(*tint))
    joint_marker = chrono.ChVisualShapeSphere(0.055)
    joint_marker.SetColor(color(0.08, 0.08, 0.08))
    body.AddVisualShape(joint_marker, chrono.ChFramed(vec(-0.5 * LENGTH, 0, 0)))
    com_marker = chrono.ChVisualShapeSphere(0.040)
    com_marker.SetColor(color(0.96, 0.84, 0.10))
    body.AddVisualShape(com_marker)
    system.AddBody(body)
    return body


class BodySegmentVisual:
    def __init__(self, system, body, tint):
        self.source_body = body
        self.local_a = vec(-0.5 * LENGTH, 0, 0)
        self.local_b = vec(0.5 * LENGTH, 0, 0)
        self.body = chrono.ChBody()
        self.body.SetName(f"{body.GetName()} centerline visual")
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(8)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)
        self.update()

    def update(self):
        point_a = self.source_body.TransformPointLocalToParent(self.local_a)
        point_b = self.source_body.TransformPointLocalToParent(self.local_b)
        self.shape.SetLineGeometry(chrono.ChLineSegment(point_a, point_b))
        self.body.UpdateVisualModel()


class BodyBeadVisual:
    def __init__(self, system, body, tint):
        self.source_body = body
        self.local_points = [vec(-0.45 * LENGTH + i * 0.18 * LENGTH, 0, 0) for i in range(6)]
        self.beads = []
        for index, _point in enumerate(self.local_points):
            bead = chrono.ChBodyEasySphere(0.038, 1000.0, True, False)
            bead.SetName(f"{body.GetName()} body bead {index + 1}")
            bead.SetFixed(True)
            bead.EnableCollision(False)
            bead.GetVisualShape(0).SetColor(tint)
            system.AddBody(bead)
            self.beads.append(bead)
        self.update()

    def update(self):
        for bead, local_point in zip(self.beads, self.local_points):
            bead.SetPos(self.source_body.TransformPointLocalToParent(local_point))


def add_body_visual_trackers(system, body, tint):
    if not hasattr(system, "_bushing_row_visuals"):
        system._bushing_row_visuals = []
    system._bushing_row_visuals.append(BodySegmentVisual(system, body, tint))
    system._bushing_row_visuals.append(BodyBeadVisual(system, body, tint))


def add_support_bushing(system, anchor_body, pendulum, y_offset, z_offset):
    frame = chrono.ChFramed(vec(-LENGTH, LENGTH + y_offset, z_offset), chrono.QUNIT)
    stiffness = diagonal_matrix([STIFFNESS, STIFFNESS, 0, 0, 0, 0])
    damping = diagonal_matrix([DAMPING, DAMPING, 0, 0, 0, 0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName(f"xy support bushing z{z_offset:.2f}")
    bushing.Initialize(anchor_body, pendulum, frame, stiffness, damping)
    system.AddLink(bushing)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.SetName(f"visible support coil z{z_offset:.2f}")
    visual_spring.Initialize(pendulum, anchor_body, True, vec(-0.5 * LENGTH, 0, 0), vec(0, 0, 0))
    visual_spring.SetRestLength(visual_spring.GetLength())
    visual_spring.SetSpringCoefficient(0.0)
    visual_spring.SetDampingCoefficient(0.0)
    spring_shape = chrono.ChVisualShapeSpring(0.045, 70, 8)
    spring_shape.SetColor(color(0.90, 0.20, 0.08))
    visual_spring.AddVisualShape(spring_shape)
    system.AddLink(visual_spring)
    return bushing, visual_spring


def add_gravity_load(body):
    force = chrono.ChForce()
    force.SetF_y(chrono.ChFunctionConst(-MASS * GRAVITY))
    body.AddForce(force)
    return force


def update_visuals(system):
    for visual in getattr(system, "_bushing_row_visuals", []):
        visual.update()


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    plate = chrono.ChBodyEasyBox(1.55, 1.45, 0.035, 1000.0, True, False)
    plate.SetName("bushing-row reference plate")
    plate.SetFixed(True)
    plate.SetPos(vec(-0.45, 0.55, -0.05))
    plate.GetVisualShape(0).SetColor(color(0.80, 0.80, 0.76))
    plate.GetVisualShape(0).SetOpacity(0.16)
    system.AddBody(plate)

    bodies = []
    bushings = []
    visual_springs = []
    for label, y_offset, z_offset, tint in ROWS:
        anchor = make_anchor(system, y_offset, z_offset)
        body = make_pendulum(system, label, y_offset, z_offset, tint)
        add_body_visual_trackers(system, body, color(*tint))
        add_gravity_load(body)
        bushing, visual_spring = add_support_bushing(system, anchor, body, y_offset, z_offset)
        bodies.append(body)
        bushings.append(bushing)
        visual_springs.append(visual_spring)
    update_visuals(system)
    return system, bodies, bushings, visual_springs


def simulate(duration, step):
    system, bodies, bushings, visual_springs = build_system()
    max_abs_phi = 0.0
    min_com_y = min(body.GetPos().y for body in bodies)
    max_speed = 0.0
    max_spring_extension = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system)
        phis = [yaw_z(body) for body in bodies]
        max_abs_phi = max(max_abs_phi, *(abs(phi) for phi in phis))
        min_com_y = min(min_com_y, *(body.GetPos().y for body in bodies))
        max_speed = max(max_speed, *(body.GetPosDt().Length() for body in bodies))
        max_spring_extension = max(max_spring_extension, *(abs(spring.GetLength() - spring.GetRestLength()) for spring in visual_springs))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    phis = [yaw_z(body) for body in bodies]
    max_abs_phi = max(max_abs_phi, *(abs(phi) for phi in phis))
    min_com_y = min(min_com_y, *(body.GetPos().y for body in bodies))
    max_speed = max(max_speed, *(body.GetPosDt().Length() for body in bodies))
    max_spring_extension = max(max_spring_extension, *(abs(spring.GetLength() - spring.GetRestLength()) for spring in visual_springs))
    return system, bodies, bushings, visual_springs, max_abs_phi, min_com_y, max_speed, max_spring_extension


def print_state(system, bodies, bushings, visual_springs, max_abs_phi, min_com_y, max_speed, max_spring_extension):
    phis = [yaw_z(body) for body in bodies]
    coms = [body.GetPos() for body in bodies]
    spring_extensions = [spring.GetLength() - spring.GetRestLength() for spring in visual_springs]
    metric = sum(phis) + sum(math.sqrt(pos.x * pos.x + pos.y * pos.y + pos.z * pos.z) for pos in coms)
    print(
        f"t={system.GetChTime():.4f} phis=({phis[0]:+.8f},{phis[1]:+.8f},{phis[2]:+.8f}) "
        f"com0=({coms[0].x:+.8f},{coms[0].y:+.8f},{coms[0].z:+.8f}) "
        f"com1=({coms[1].x:+.8f},{coms[1].y:+.8f},{coms[1].z:+.8f}) "
        f"com2=({coms[2].x:+.8f},{coms[2].y:+.8f},{coms[2].z:+.8f}) "
        f"spring_extensions=({spring_extensions[0]:+.8e},{spring_extensions[1]:+.8e},{spring_extensions[2]:+.8e}) "
        f"max_abs_phi={max_abs_phi:+.8f} min_com_y={min_com_y:+.8f} max_speed={max_speed:+.8f} "
        f"max_spring_extension={max_spring_extension:+.8e} metric={metric:+.8f} "
        f"k={STIFFNESS:.1f} c={DAMPING:.1f} mass={MASS:.1f} bushings={len(bushings)} "
        f"visual_springs={len(visual_springs)} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, bodies, bushings, visual_springs = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono rigid-body bushing row comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(-0.35, 1.0, 4.0), vec(-0.45, 1.0, 0.18))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

