import argparse
import math

import pychrono.core as chrono

LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
LOAD = 80.0
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
SOURCE_STEP = 1.0e-5
DEFAULT_STEP = 1.0e-3
DIAGNOSTICS = ["displacement", "x", "velocity", "user_force", "load", "total_force", "acceleration"]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def sign(value):
    if value > 0.0:
        return 1.0
    if value < 0.0:
        return -1.0
    return 0.0


def user_force(displacement, velocity):
    return 0.5 * STIFFNESS * displacement * displacement + 10.0 * sign(velocity)


def acceleration(displacement, velocity):
    return (LOAD - user_force(displacement, velocity)) / MASS


def midpoint_step(displacement, velocity, step):
    accel = acceleration(displacement, velocity)
    mid_displacement = displacement + 0.5 * step * velocity
    mid_velocity = velocity + 0.5 * step * accel
    next_displacement = displacement + step * mid_velocity
    next_velocity = velocity + step * acceleration(mid_displacement, mid_velocity)
    return next_displacement, next_velocity


def helical_line(point_a, point_b, radius, resolution, turns):
    n = max(8, int(resolution))
    line = chrono.ChLinePoly(n)
    axis = point_b - point_a
    length = axis.Length()
    if length < 1.0e-12:
        for idx in range(n):
            line.SetPoint(idx, point_a)
        return line
    axis.Normalize()
    n1 = axis.GetOrthogonalVector()
    n1.Normalize()
    n2 = axis.Cross(n1)
    n2.Normalize()
    for idx in range(n):
        s = idx / (n - 1)
        phase = 2.0 * math.pi * turns * s
        taper = math.sin(math.pi * s)
        center = point_a + axis * (length * s)
        offset = n1 * (radius * taper * math.cos(phase)) + n2 * (radius * taper * math.sin(phase))
        line.SetPoint(idx, center + offset)
    return line


class MutableSegment:
    def __init__(self, system, name, tint, thickness=4):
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


class MutableCoil:
    def __init__(self, system):
        self.body = chrono.ChBody()
        self.body.SetName("coil_analogue_for_user_force")
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetColor(color(0.85, 0.18, 0.12))
        self.shape.SetThickness(2)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, point_a, point_b):
        self.shape.SetLineGeometry(helical_line(point_a, point_b, 0.055, 80, 12))
        self.body.UpdateVisualModel()


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("user_force_replay_ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    wall = chrono.ChVisualShapeBox(0.08, 0.56, 0.22)
    wall.SetColor(color(0.55, 0.56, 0.55))
    ground.AddVisualShape(wall, chrono.ChFramed(vec(0, 0, 0)))
    rail = chrono.ChVisualShapeBox(1.12, 0.020, 0.020)
    rail.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(rail, chrono.ChFramed(vec(0.56, -0.15, 0.0)))
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.035, 1000.0, True, False)
    anchor.SetName("fixed_anchor_marker")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.EnableCollision(False)
    anchor.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.070, 1000.0, True, False)
    mass.SetName("replayed_user_force_mass")
    mass.SetFixed(True)
    mass.EnableCollision(False)
    mass.SetPos(vec(LENGTH + INITIAL_DISPLACEMENT, 0.0, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.14, 0.40, 0.88))
    system.AddBody(mass)

    coil = MutableCoil(system)
    load_arrow = MutableSegment(system, "constant_load_arrow", color(0.94, 0.50, 0.06), 5)
    force_bar = MutableSegment(system, "nonlinear_user_force_indicator", color(0.72, 0.10, 0.10), 5)
    return system, {"anchor": anchor, "mass": mass, "coil": coil, "load_arrow": load_arrow, "force_bar": force_bar, "q": INITIAL_DISPLACEMENT, "v": INITIAL_VELOCITY}


def update_replay(objects, displacement, velocity):
    x = LENGTH + displacement
    mass = objects["mass"]
    mass.SetPos(vec(x, 0.0, 0.0))
    mass.SetPosDt(vec(velocity, 0.0, 0.0))
    mass.UpdateVisualModel()
    anchor_pos = objects["anchor"].GetPos()
    mass_pos = mass.GetPos()
    objects["coil"].update(anchor_pos, mass_pos)
    objects["load_arrow"].update(mass_pos + vec(0.0, 0.18, 0.0), mass_pos + vec(0.28, 0.18, 0.0))
    width = max(-0.34, min(0.34, user_force(displacement, velocity) / 100.0 * 0.26))
    objects["force_bar"].update(mass_pos + vec(0.0, -0.20, 0.0), mass_pos + vec(-width, -0.20, 0.0))
    objects["q"] = displacement
    objects["v"] = velocity


def integrate(duration, display_step):
    system, objects = build_model()
    time = 0.0
    q = INITIAL_DISPLACEMENT
    v = INITIAL_VELOCITY
    update_replay(objects, q, v)
    while time < duration - 1.0e-12:
        dt = min(display_step, duration - time)
        local = 0.0
        while local < dt - 1.0e-12:
            sub = min(SOURCE_STEP, dt - local)
            q, v = midpoint_step(q, v, sub)
            local += sub
        time += dt
        update_replay(objects, q, v)
        system.DoStepDynamics(dt)
    return system, objects


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = integrate(args.duration, args.step)
    q = objects["q"]
    v = objects["v"]
    f_user = user_force(q, v)
    total = LOAD - f_user
    x = objects["mass"].GetPos().x
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"displacement={q:+.9f} x={x:+.9f} velocity={v:+.9f} "
        f"user_force={f_user:+.6f} load={LOAD:+.6f} total_force={total:+.6f} "
        f"acceleration={acceleration(q, v):+.6f}"
    )


if __name__ == "__main__":
    main()
