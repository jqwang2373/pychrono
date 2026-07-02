import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "precise"

LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
LOAD = 80.0
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
SOURCE_STEP = 1.0e-5
DEFAULT_STEP = 1.0e-3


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


def spring_user_force(displacement, velocity):
    return 0.5 * STIFFNESS * displacement * displacement + 10.0 * sign(velocity)


def acceleration(displacement, velocity):
    return (LOAD - spring_user_force(displacement, velocity)) / MASS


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
    if length < 1e-12:
        for i in range(n):
            line.SetPoint(i, point_a)
        return line
    axis.Normalize()
    n1 = axis.GetOrthogonalVector()
    n1.Normalize()
    n2 = axis.Cross(n1)
    n2.Normalize()
    for i in range(n):
        s = i / (n - 1)
        phase = 2.0 * math.pi * turns * s
        taper = math.sin(math.pi * s)
        center = point_a + axis * (length * s)
        offset = n1 * (radius * taper * math.cos(phase)) + n2 * (radius * taper * math.sin(phase))
        line.SetPoint(i, center + offset)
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
    def __init__(self, system, tint):
        self.body = chrono.ChBody()
        self.body.SetName("user-force spring coil replay")
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(2)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, point_a, point_b):
        self.shape.SetLineGeometry(helical_line(point_a, point_b, 0.055, 100, 13))
        self.body.UpdateVisualModel()


class LoadArrowVisual:
    def __init__(self, system):
        tint = color(0.94, 0.50, 0.06)
        self.arrow = MutableSegment(system, "constant load arrow", tint, 5)
        self.tip_a = MutableSegment(system, "constant load arrow tip a", tint, 4)
        self.tip_b = MutableSegment(system, "constant load arrow tip b", tint, 4)

    def update(self, mass_position):
        start = mass_position + vec(0.0, 0.18, 0.0)
        end = start + vec(0.28, 0.0, 0.0)
        self.arrow.update(start, end)
        self.tip_a.update(end, end + vec(-0.055, 0.030, 0.0))
        self.tip_b.update(end, end + vec(-0.055, -0.030, 0.0))


class NonlinearForceVisual:
    def __init__(self, system):
        self.bar = MutableSegment(system, "nonlinear user-force indicator", color(0.72, 0.10, 0.10), 5)

    def update(self, mass_position, force_value):
        width = max(-0.34, min(0.34, force_value / 100.0 * 0.26))
        start = mass_position + vec(0.0, -0.20, 0.0)
        self.bar.update(start, start - vec(width, 0.0, 0.0))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("user-force spring ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    wall = chrono.ChVisualShapeBox(0.08, 0.56, 0.22)
    wall.SetColor(color(0.55, 0.56, 0.55))
    ground.AddVisualShape(wall, chrono.ChFramed(vec(0, 0, 0)))
    rail = chrono.ChVisualShapeBox(1.12, 0.020, 0.020)
    rail.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(rail, chrono.ChFramed(vec(0.56, -0.15, 0.0)))
    rest_marker = chrono.ChVisualShapeBox(0.015, 0.16, 0.020)
    rest_marker.SetColor(color(0.10, 0.10, 0.10))
    ground.AddVisualShape(rest_marker, chrono.ChFramed(vec(LENGTH, -0.15, 0.0)))
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.035, 1000.0, True, False)
    anchor.SetName("user-force spring anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.EnableCollision(False)
    anchor.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.070, 1000.0, True, False)
    mass.SetName("user-force spring mass point")
    mass.SetFixed(True)
    mass.EnableCollision(False)
    mass.SetPos(vec(LENGTH + INITIAL_DISPLACEMENT, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.14, 0.40, 0.88))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.SetName("visual analogue for nonlinear user spring")
    spring.Initialize(mass, ground, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    spring_shape = chrono.ChVisualShapeSpring(0.055, 80, 13)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    items = {
        "time": 0.0,
        "q": INITIAL_DISPLACEMENT,
        "v": INITIAL_VELOCITY,
        "ground": ground,
        "anchor": anchor,
        "mass": mass,
        "spring": spring,
        "coil": MutableCoil(system, color(0.85, 0.18, 0.12)),
        "load_arrow": LoadArrowVisual(system),
        "nonlinear_force": NonlinearForceVisual(system),
    }
    set_mass_state(items, 0.0, INITIAL_DISPLACEMENT, INITIAL_VELOCITY)
    update_visuals(items)
    return system, items


def set_mass_state(items, time, displacement, velocity):
    items["time"] = time
    items["q"] = displacement
    items["v"] = velocity
    x = LENGTH + displacement
    items["mass"].SetPos(vec(x, 0, 0))
    items["mass"].SetPosDt(vec(velocity, 0, 0))
    items["mass"].UpdateVisualModel()


def update_visuals(items):
    mass_pos = items["mass"].GetPos()
    anchor_pos = items["anchor"].GetPos()
    force_value = spring_user_force(items["q"], items["v"])
    items["coil"].update(anchor_pos, mass_pos)
    items["load_arrow"].update(mass_pos)
    items["nonlinear_force"].update(mass_pos, force_value)


def integrate_to(duration, display_step):
    system, items = build_system()
    time = 0.0
    q = INITIAL_DISPLACEMENT
    v = INITIAL_VELOCITY
    while time < duration - 1e-12:
        dt = min(display_step, duration - time)
        local = 0.0
        while local < dt - 1e-12:
            sub = min(SOURCE_STEP, dt - local)
            q, v = midpoint_step(q, v, sub)
            local += sub
        time += dt
        set_mass_state(items, time, q, v)
        update_visuals(items)
        system.DoStepDynamics(dt)
    return system, items


def run_no_vis(duration, step):
    system, items = integrate_to(duration, step)
    q = items["q"]
    v = items["v"]
    spring_force = spring_user_force(q, v)
    total_force = LOAD - spring_force
    p = items["mass"].GetPos()
    print(
        f"t={system.GetChTime():.4f} displacement={q:+.9f} x={p.x:+.9f} "
        f"velocity={v:+.9f} user_force={spring_force:+.6f} "
        f"load={LOAD:+.6f} total_force={total_force:+.6f} "
        f"acceleration={acceleration(q, v):+.6f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono nonlinear user-force spring replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.58, -1.16, 0.72), vec(0.55, 0.0, 0.0))
    vis.AddTypicalLights()

    time = 0.0
    q = INITIAL_DISPLACEMENT
    v = INITIAL_VELOCITY
    while vis.Run() and time < duration - 1e-12:
        dt = min(step, duration - time)
        local = 0.0
        while local < dt - 1e-12:
            sub = min(SOURCE_STEP, dt - local)
            q, v = midpoint_step(q, v, sub)
            local += sub
        time += dt
        set_mass_state(items, time, q, v)
        update_visuals(items)
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "F_user = 0.5*k*q^2 + 10*sign(v)", vec(0.06, 0.30, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(dt)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
