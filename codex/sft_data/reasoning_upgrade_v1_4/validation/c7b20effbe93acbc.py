import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

STEP = 1.0e-3
DYNAMIC_FRICTION = 40.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def clamp(value, low, high):
    return max(low, min(high, float(value)))


def smoothstep(u):
    u = clamp(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def state_at(time):
    v_band = 4.0 + 3.0 * math.sin(0.35 * time) ** 2
    static_offset = 3.0 + 7.0 * smoothstep(min(time / 2.0, 1.0))
    stiffness = 400.0 + 220.0 * math.sin(0.55 * time) ** 2
    rel_damping = 0.002 + 0.018 * math.sin(0.40 * time) ** 2
    displacement = 0.065 * math.sin(10.0 * time) * math.exp(-0.03 * time)
    velocity = 0.065 * 10.0 * math.cos(10.0 * time) * math.exp(-0.03 * time)
    sign = 1.0 if velocity >= 0.0 else -1.0
    friction_force = (DYNAMIC_FRICTION + static_offset * math.exp(-abs(velocity) / 0.1)) * sign
    add_force = 1.0 if math.sin(0.60 * time) > 0.0 else 0.0
    return {
        "v_band": v_band,
        "static_offset": static_offset,
        "stiffness": stiffness,
        "rel_damping": rel_damping,
        "u": displacement,
        "v": velocity,
        "friction": friction_force,
        "add_force": add_force,
    }


def make_arrow(system, name, tint):
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeSegment()
    shape.SetMutable(True)
    shape.SetThickness(5)
    shape.SetColor(tint)
    body.AddVisualShape(shape)
    system.AddBody(body)
    return body, shape


def make_body_box(system, name, size, position, tint, opacity=1.0):
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(position)
    body.GetVisualShape(0).SetColor(tint)
    body.GetVisualShape(0).SetOpacity(opacity)
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    ground = chrono.ChBody()
    ground.SetName("Stribeck friction spring anchor")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    anchor_shape = chrono.ChVisualShapeSphere(0.035)
    anchor_shape.SetColor(color(0.04, 0.04, 0.05))
    ground.AddVisualShape(anchor_shape)
    system.AddBody(ground)

    band = make_body_box(system, "moving belt band visual", (1.35, 0.18, 0.025), vec(0.15, 0, -0.02), color(0.72, 0.72, 0.74), 0.60)
    mass = make_body_box(system, "Stribeck friction mass", (0.10, 0.10, 0.10), vec(0.5, 0, 0.035), color(0.18, 0.46, 0.74), 0.94)

    spring = chrono.ChLinkTSDA()
    spring.SetName("visible coordinate spring")
    spring.Initialize(mass, ground, True, vec(0, 0, 0), vec(0, 0, 0.035))
    spring.SetRestLength(0.5)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    spring_shape = chrono.ChVisualShapeSpring(0.028, 90, 7)
    spring_shape.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    friction_arrow = make_arrow(system, "Stribeck friction force arrow", color(0.88, 0.08, 0.08))
    load_arrow = make_arrow(system, "optional external load arrow", color(0.92, 0.50, 0.06))
    system._stribeck_items = {"ground": ground, "band": band, "mass": mass, "spring": spring, "friction_arrow": friction_arrow, "load_arrow": load_arrow}
    update_visuals(system)
    return system, system._stribeck_items


def update_visuals(system):
    items = system._stribeck_items
    data = state_at(system.GetChTime())
    pos = vec(0.5 + data["u"], 0, 0.035)
    items["mass"].SetPos(pos)
    items["mass"].SetPosDt(vec(data["v"], 0, 0))
    items["band"].SetPos(vec(0.15 + 0.08 * math.sin(data["v_band"] * system.GetChTime()), 0, -0.02))

    friction_start = pos + vec(0, -0.15, 0)
    friction_end = friction_start + vec(-0.22 * data["friction"] / 50.0, 0, 0)
    items["friction_arrow"][1].SetLineGeometry(chrono.ChLineSegment(friction_start, friction_end))
    load_start = pos + vec(0, 0.15, 0)
    load_end = load_start + vec(0.20 * data["add_force"], 0, 0)
    items["load_arrow"][1].SetLineGeometry(chrono.ChLineSegment(load_start, load_end))


def simulate(duration, step):
    system, items = build_system()
    max_abs_u = 0.0
    max_abs_friction = 0.0
    max_band_speed = 0.0
    max_spring_length = items["spring"].GetLength()
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(system)
        data = state_at(system.GetChTime())
        max_abs_u = max(max_abs_u, abs(data["u"]))
        max_abs_friction = max(max_abs_friction, abs(data["friction"]))
        max_band_speed = max(max_band_speed, abs(data["v_band"]))
        max_spring_length = max(max_spring_length, items["spring"].GetLength())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    return system, items, max_abs_u, max_abs_friction, max_band_speed, max_spring_length


def print_state(system, items, max_abs_u, max_abs_friction, max_band_speed, max_spring_length):
    data = state_at(system.GetChTime())
    print(
        f"t={system.GetChTime():.4f} v_band={data['v_band']:+.8f} dynamic_friction={DYNAMIC_FRICTION:.1f} "
        f"static_offset={data['static_offset']:+.8f} stiffness={data['stiffness']:+.8f} rel_damping={data['rel_damping']:+.8f} "
        f"u={data['u']:+.8f} v={data['v']:+.8f} friction={data['friction']:+.8f} add_force={data['add_force']:.0f} "
        f"spring_length={items['spring'].GetLength():+.8f} max_spring_length={max_spring_length:+.8f} "
        f"max_abs_u={max_abs_u:+.8f} max_abs_friction={max_abs_friction:+.8f} max_band_speed={max_band_speed:+.8f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono interactive Stribeck friction mass")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.15, -1.75, 1.10), vec(0.45, 0.0, 0.0))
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

