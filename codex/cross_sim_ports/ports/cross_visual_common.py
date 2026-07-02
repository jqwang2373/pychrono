import math

import pychrono.core as chrono


def vec(x, y, z):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add(a, b):
    return vec(a.x + b.x, a.y + b.y, a.z + b.z)


def sub(a, b):
    return vec(a.x - b.x, a.y - b.y, a.z - b.z)


def scale(a, s):
    return vec(a.x * s, a.y * s, a.z * s)


def lerp(a, b, s):
    return a + (b - a) * s


def smoothstep(s):
    s = max(0.0, min(1.0, s))
    return s * s * (3.0 - 2.0 * s)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def distance(a, b):
    d = sub(a, b)
    return math.sqrt(d.x * d.x + d.y * d.y + d.z * d.z)


def make_box(system, name, size, pos, tint, opacity=None):
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    if opacity is not None:
        body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def make_sphere(system, name, radius, pos, tint, opacity=None):
    body = chrono.ChBodyEasySphere(radius, 1000, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    if opacity is not None:
        body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def make_cylinder(system, name, axis, radius, length, pos, tint, opacity=None):
    body = chrono.ChBodyEasyCylinder(axis, radius, length, 1000, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(pos)
    body.GetVisualShape(0).SetColor(tint)
    if opacity is not None:
        body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def make_segment(system, name, point_a, point_b, tint, thickness=2):
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeSegment()
    shape.SetLineGeometry(chrono.ChLineSegment(point_a, point_b))
    shape.SetColor(tint)
    shape.SetThickness(thickness)
    body.AddVisualShape(shape)
    system.AddBody(body)
    return body


class MutableSegment:
    def __init__(self, system, name, tint, thickness=3):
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

    def update(self, point_a, point_b):
        self.shape.SetLineGeometry(chrono.ChLineSegment(point_a, point_b))
        self.body.UpdateVisualModel()


def set_rod_between(body, point_a, point_b):
    center = scale(add(point_a, point_b), 0.5)
    delta = sub(point_b, point_a)
    angle_y = math.atan2(delta.x, delta.z)
    body.SetPos(center)
    body.SetRot(chrono.QuatFromAngleY(angle_y))
    body.UpdateVisualModel()


def add_checker_ground(system, name, x_min, x_max, y_min, y_max, z=0.0, spacing=0.25):
    ground = make_box(
        system,
        name,
        (x_max - x_min, y_max - y_min, 0.025),
        vec(0.5 * (x_min + x_max), 0.5 * (y_min + y_max), z - 0.0125),
        color(0.70, 0.71, 0.69),
        opacity=0.42,
    )

    i = 0
    x = x_min
    while x <= x_max + 1.0e-9:
        make_segment(
            system,
            f"{name} x grid {i}",
            vec(x, y_min, z + 0.002),
            vec(x, y_max, z + 0.002),
            color(0.43, 0.43, 0.43),
            1,
        )
        x += spacing
        i += 1

    j = 0
    y = y_min
    while y <= y_max + 1.0e-9:
        make_segment(
            system,
            f"{name} y grid {j}",
            vec(x_min, y, z + 0.002),
            vec(x_max, y, z + 0.002),
            color(0.43, 0.43, 0.43),
            1,
        )
        y += spacing
        j += 1
    return ground


def add_axis_marker(body, scale_value=0.12):
    specs = [
        (vec(0.5 * scale_value, 0, 0), chrono.Q_ROTATE_Z_TO_X, color(0.92, 0.10, 0.08)),
        (vec(0, 0.5 * scale_value, 0), chrono.Q_ROTATE_Z_TO_Y, color(0.10, 0.58, 0.18)),
        (vec(0, 0, 0.5 * scale_value), chrono.QUNIT, color(0.10, 0.24, 0.86)),
    ]
    for pos, rot, tint in specs:
        shape = chrono.ChVisualShapeCylinder(0.005, scale_value)
        shape.SetColor(tint)
        body.AddVisualShape(shape, chrono.ChFramed(pos, rot))


def run_irrlicht(system, title, update_fn, duration, step, camera, target, log_fn=None, log_interval=0.5):
    import pychrono.irrlicht as chronoirr

    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle(title)
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(camera, target)
    vis.AddTypicalLights()

    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_fn(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        if log_fn is not None and system.GetChTime() >= next_log:
            log_fn(system)
            next_log += log_interval
        system.DoStepDynamics(step)
    update_fn(system)
