import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

MASS = 1.0
SPRING_K = 2.0
SIGMA0 = 1.0e5
SIGMA1 = math.sqrt(SIGMA0)
SIGMA2 = 0.4
FC = 1.0
FS = 1.5
VS = 0.001
DRIVE_SPEED = 0.1
STEP = 1.0e-4
REFERENCE_25S = (1.9088391993013991, 9.424154586579873e-06, 1.1816795454370936e-05)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def g_stribeck(v):
    return (FC + (FS - FC) * math.exp(-((v / VS) ** 2))) / SIGMA0


def lugre_rhs(time, state):
    x, v, z = state
    drive = DRIVE_SPEED * time
    g_value = g_stribeck(v)
    z_dt = v - z * abs(v) / g_value
    friction = SIGMA0 * z + SIGMA1 * z_dt + SIGMA2 * v
    return v, (SPRING_K * (drive - x) - friction) / MASS, z_dt


def rk4_step(time, state, step):
    def add_scaled(base, slope, scale):
        return tuple(base[i] + scale * slope[i] for i in range(3))

    k1 = lugre_rhs(time, state)
    k2 = lugre_rhs(time + 0.5 * step, add_scaled(state, k1, 0.5 * step))
    k3 = lugre_rhs(time + 0.5 * step, add_scaled(state, k2, 0.5 * step))
    k4 = lugre_rhs(time + step, add_scaled(state, k3, step))
    return tuple(state[i] + step * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]) / 6.0 for i in range(3))


def forces(time, state):
    x, v, z = state
    z_dt = lugre_rhs(time, state)[2]
    spring_force = SPRING_K * (DRIVE_SPEED * time - x)
    friction = SIGMA0 * z + SIGMA1 * z_dt + SIGMA2 * v
    return spring_force, friction, z_dt, g_stribeck(v)


def integrate(duration, step):
    time = 0.0
    state = (0.0, 0.0, 0.0)
    max_abs_friction = 0.0
    max_abs_spring = 0.0
    max_abs_z = 0.0
    while time < duration - 1.0e-12:
        spring_force, friction, _z_dt, _g = forces(time, state)
        max_abs_friction = max(max_abs_friction, abs(friction))
        max_abs_spring = max(max_abs_spring, abs(spring_force))
        max_abs_z = max(max_abs_z, abs(state[2]))
        dt = min(step, duration - time)
        state = rk4_step(time, state, dt)
        time += dt
    spring_force, friction, _z_dt, _g = forces(time, state)
    max_abs_friction = max(max_abs_friction, abs(friction))
    max_abs_spring = max(max_abs_spring, abs(spring_force))
    max_abs_z = max(max_abs_z, abs(state[2]))
    return time, state, max_abs_friction, max_abs_spring, max_abs_z


def make_body(system, name, radius, tint):
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    ground = chrono.ChBody()
    ground.SetName("LuGre friction rail ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    rail = chrono.ChVisualShapeBox(2.8, 0.020, 0.018)
    rail.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(rail, chrono.ChFramed(vec(1.25, -0.17, 0)))
    system.AddBody(ground)

    drive = make_body(system, "moving drive point", 0.045, color(0.08, 0.55, 0.18))
    mass = make_body(system, "LuGre sliding mass", 0.070, color(0.12, 0.38, 0.88))
    spring = chrono.ChLinkTSDA()
    spring.SetName("visible drive spring")
    spring.Initialize(mass, drive, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(0.0)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeSpring(0.045, 110, 14)
    shape.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(shape)
    system.AddLink(spring)

    spring_arrow = chrono.ChBody()
    spring_arrow.SetName("spring-force visual arrow")
    spring_arrow.SetFixed(True)
    spring_arrow.EnableCollision(False)
    spring_shape = chrono.ChVisualShapeSegment()
    spring_shape.SetMutable(True)
    spring_shape.SetThickness(5)
    spring_shape.SetColor(color(0.92, 0.55, 0.05))
    spring_arrow.AddVisualShape(spring_shape)
    system.AddBody(spring_arrow)

    friction_arrow = chrono.ChBody()
    friction_arrow.SetName("friction-force visual arrow")
    friction_arrow.SetFixed(True)
    friction_arrow.EnableCollision(False)
    friction_shape = chrono.ChVisualShapeSegment()
    friction_shape.SetMutable(True)
    friction_shape.SetThickness(5)
    friction_shape.SetColor(color(0.72, 0.08, 0.08))
    friction_arrow.AddVisualShape(friction_shape)
    system.AddBody(friction_arrow)
    system._lugre_items = {
        "drive": drive,
        "mass": mass,
        "spring": spring,
        "spring_shape": spring_shape,
        "friction_shape": friction_shape,
        "time": 0.0,
        "state": (0.0, 0.0, 0.0),
    }
    update_visuals(system)
    return system, system._lugre_items


def set_visual_state(items, time, state):
    x, v, _z = state
    drive_x = DRIVE_SPEED * time
    spring_force, friction, _z_dt, _g = forces(time, state)
    items["drive"].SetPos(vec(drive_x, 0, 0))
    items["mass"].SetPos(vec(x, 0, 0))
    items["mass"].SetPosDt(vec(v, 0, 0))
    spring_end = vec(x + max(-0.30, min(0.30, 0.18 * spring_force)), 0.0, 0.17)
    friction_end = vec(x + max(-0.30, min(0.30, -0.18 * friction)), 0.0, -0.17)
    items["spring_shape"].SetLineGeometry(chrono.ChLineSegment(vec(x, 0, 0.17), spring_end))
    items["friction_shape"].SetLineGeometry(chrono.ChLineSegment(vec(x, 0, -0.17), friction_end))


def update_visuals(system):
    items = system._lugre_items
    target_time = system.GetChTime()
    time = items["time"]
    state = items["state"]
    while time < target_time - 1.0e-12:
        dt = min(STEP, target_time - time)
        state = rk4_step(time, state, dt)
        time += dt
    items["time"] = target_time
    items["state"] = state
    set_visual_state(items, target_time, state)


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(system)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system)
    time, state, max_abs_friction, max_abs_spring, max_abs_z = integrate(duration, step)
    return system, items, time, state, max_abs_friction, max_abs_spring, max_abs_z


def print_state(system, items, time, state, max_abs_friction, max_abs_spring, max_abs_z):
    x, v, z = state
    spring_force, friction, z_dt, g_value = forces(time, state)
    ref_error_25s = math.sqrt(sum((state[i] - REFERENCE_25S[i]) ** 2 for i in range(3))) if abs(time - 25.0) < 5.0e-7 else float("nan")
    print(
        f"t={time:.4f} x={x:+.12f} v={v:+.12e} z={z:+.12e} z_dt={z_dt:+.12e} "
        f"drive={DRIVE_SPEED * time:+.9f} spring_force={spring_force:+.9f} friction={friction:+.9f} "
        f"g_value={g_value:+.12e} max_abs_friction={max_abs_friction:+.9f} max_abs_spring={max_abs_spring:+.9f} "
        f"max_abs_z={max_abs_z:+.12e} ref25_error={ref_error_25s} sigma0={SIGMA0:.1f} sigma1={SIGMA1:.6f} sigma2={SIGMA2:.3f} "
        f"fc={FC:.3f} fs={FS:.3f} vs={VS:.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono LuGre friction ODE1 spring-mass")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.75, -2.45, 1.30), vec(0.65, 0.0, 0.0))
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

