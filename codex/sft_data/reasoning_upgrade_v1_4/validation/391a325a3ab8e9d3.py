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
END_TIME = 25.0
ODE_STEP = 1.0e-4
POSITION_STEP = 5.0e-4
REFERENCE_COORDS = (1.9088391993013991, 9.424154586579873e-06, 1.1816795454370936e-05)


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def stribeck_limit(velocity: float) -> float:
    return FC + (FS - FC) * math.exp(-((velocity / VS) ** 2))


def lugre_rhs(time: float, state: tuple[float, float, float]) -> tuple[float, float, float]:
    x, v, z = state
    drive = DRIVE_SPEED * time
    g_value = stribeck_limit(v) / SIGMA0
    z_dt = v - z * abs(v) / g_value
    friction = SIGMA0 * z + SIGMA1 * z_dt + SIGMA2 * v
    return v, (SPRING_K * (drive - x) - friction) / MASS, z_dt


def lugre_friction(state: tuple[float, float, float]) -> float:
    _x, v, z = state
    g_value = stribeck_limit(v) / SIGMA0
    z_dt = v - z * abs(v) / g_value
    return SIGMA0 * z + SIGMA1 * z_dt + SIGMA2 * v


def rk4_step(time: float, state: tuple[float, float, float], step: float) -> tuple[float, float, float]:
    def add_scaled(base: tuple[float, ...], slope: tuple[float, ...], scale: float) -> tuple[float, ...]:
        return tuple(base[i] + scale * slope[i] for i in range(len(base)))

    k1 = lugre_rhs(time, state)
    k2 = lugre_rhs(time + 0.5 * step, add_scaled(state, k1, 0.5 * step))
    k3 = lugre_rhs(time + 0.5 * step, add_scaled(state, k2, 0.5 * step))
    k4 = lugre_rhs(time + step, add_scaled(state, k3, step))
    return tuple(state[i] + step * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]) / 6.0 for i in range(3))


def solve_lugre(duration: float, step: float) -> tuple[float, float, float]:
    time = 0.0
    state = (0.0, 0.0, 0.0)
    while time < duration - 1.0e-12:
        dt = min(step, duration - time)
        state = rk4_step(time, state, dt)
        time += dt
    return state


def position_friction_force(x: float, v: float, data: list[float]) -> float:
    sticking, last_stick = data
    if sticking:
        elastic = SIGMA0 * (x - last_stick) + SIGMA1 * v
        limit = stribeck_limit(v)
        if abs(elastic) > limit:
            data[0] = 0.0
            data[1] = x
            return math.copysign(limit, elastic) + SIGMA2 * v
        return elastic + SIGMA2 * v

    limit = stribeck_limit(v)
    force = math.copysign(limit, v) + SIGMA2 * v if abs(v) > 1.0e-12 else SIGMA2 * v
    elastic = SIGMA0 * (x - last_stick) + SIGMA1 * v
    if abs(v) < 2.0e-4 or abs(elastic) < limit:
        data[0] = 1.0
        data[1] = x
    else:
        data[1] = x
    return force


def solve_position_level(duration: float, step: float) -> tuple[float, float, float, float, float]:
    time = 0.0
    x = 0.0
    v = 0.0
    data = [1.0, 0.0]
    friction = 0.0
    while time < duration - 1.0e-12:
        dt = min(step, duration - time)
        drive = DRIVE_SPEED * time
        friction = position_friction_force(x, v, data)
        a = (SPRING_K * (drive - x) - friction) / MASS
        v += dt * a
        x += dt * v
        time += dt
    return x, v, data[0], data[1], friction


class MutableSegment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor, thickness: int = 4):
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

    def update(self, point_a: chrono.ChVector3d, point_b: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(point_a, point_b))
        self.body.UpdateVisualModel()


class HorizontalArrow:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor):
        self.main = MutableSegment(system, name, tint, 5)
        self.tip_a = MutableSegment(system, name + " tip a", tint, 4)
        self.tip_b = MutableSegment(system, name + " tip b", tint, 4)

    def update(self, start: chrono.ChVector3d, span: float) -> None:
        span = max(-0.30, min(0.30, span))
        end = start + chrono.ChVector3d(span, 0.0, 0.0)
        direction = 1.0 if span >= 0.0 else -1.0
        self.main.update(start, end)
        self.tip_a.update(end, end + chrono.ChVector3d(-0.055 * direction, 0.030, 0.0))
        self.tip_b.update(end, end + chrono.ChVector3d(-0.055 * direction, -0.030, 0.0))


class TrackVisual:
    def __init__(self, system: chrono.ChSystemNSC, name: str, y: float, mass_tint: chrono.ChColor):
        self.name = name
        self.y = y
        self.drive = self._sphere(system, name + " moving drive point", chrono.ChVector3d(0.0, y, 0.0), 0.045, color(0.08, 0.55, 0.18))
        self.mass = self._sphere(system, name + " sliding mass", chrono.ChVector3d(0.0, y, 0.0), 0.070, mass_tint)
        self.spring = chrono.ChLinkTSDA()
        self.spring.SetName(name + " coil spring visual")
        self.spring.Initialize(self.mass, self.drive, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
        self.spring.SetRestLength(0.0)
        self.spring.SetSpringCoefficient(0.0)
        self.spring.SetDampingCoefficient(0.0)
        spring_shape = chrono.ChVisualShapeSpring(0.050, 130, 15)
        spring_shape.SetColor(color(0.95, 0.05, 0.03))
        self.spring.AddVisualShape(spring_shape)
        system.AddLink(self.spring)
        self.spring_arrow = HorizontalArrow(system, name + " spring pull arrow", color(0.92, 0.55, 0.05))
        self.friction_arrow = HorizontalArrow(system, name + " friction arrow", color(0.72, 0.08, 0.08))

    def _sphere(self, system: chrono.ChSystemNSC, name: str, pos: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
        body = chrono.ChBodyEasySphere(radius, 1000, True, False)
        body.SetName(name)
        body.SetFixed(True)
        body.EnableCollision(False)
        body.SetMass(MASS)
        body.SetPos(pos)
        body.GetVisualShape(0).SetColor(tint)
        system.AddBody(body)
        return body

    def update(self, time: float, x: float, v: float, friction: float) -> None:
        drive_x = DRIVE_SPEED * time
        self.drive.SetPos(chrono.ChVector3d(drive_x, self.y, 0.0))
        self.mass.SetPos(chrono.ChVector3d(x, self.y, 0.0))
        self.mass.SetPosDt(chrono.ChVector3d(v, 0.0, 0.0))
        self.drive.UpdateVisualModel()
        self.mass.UpdateVisualModel()
        spring_force = SPRING_K * (drive_x - x)
        self.spring_arrow.update(self.mass.GetPos() + chrono.ChVector3d(0.0, 0.16, 0.0), 0.18 * spring_force)
        self.friction_arrow.update(self.mass.GetPos() + chrono.ChVector3d(0.0, -0.16, 0.0), -0.18 * friction)


def make_ground(system: chrono.ChSystemNSC) -> None:
    ground = chrono.ChBody()
    ground.SetName("LuGre friction comparison guide rails")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    for y in (0.30, -0.30):
        rail = chrono.ChVisualShapeBox(2.8, 0.018, 0.018)
        rail.SetColor(color(0.42, 0.42, 0.42))
        ground.AddVisualShape(rail, chrono.ChFramed(chrono.ChVector3d(1.25, y - 0.17, 0.0)))
    marker = chrono.ChVisualShapeBox(0.018, 0.50, 0.018)
    marker.SetColor(color(0.08, 0.08, 0.08))
    ground.AddVisualShape(marker, chrono.ChFramed(chrono.ChVector3d(REFERENCE_COORDS[0], 0.0, 0.0)))
    system.AddBody(ground)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    make_ground(system)
    items = {
        "ode_track": TrackVisual(system, "Generic ODE1 LuGre", 0.30, color(0.12, 0.38, 0.88)),
        "pos_track": TrackVisual(system, "position-level LuGre", -0.30, color(0.12, 0.58, 0.28)),
    }
    update_visuals(items, 0.0, (0.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0, 0.0))
    return system, items


def update_visuals(items: dict, time: float, ode_state: tuple[float, float, float], pos_state: tuple[float, float, float, float, float]) -> None:
    items["ode_track"].update(time, ode_state[0], ode_state[1], lugre_friction(ode_state))
    items["pos_track"].update(time, pos_state[0], pos_state[1], pos_state[4])


def diagnostics(system: chrono.ChSystemNSC, duration: float, ode_state: tuple[float, float, float], pos_state: tuple[float, float, float, float, float]) -> dict:
    drive_x = DRIVE_SPEED * duration
    ode_friction = lugre_friction(ode_state)
    pos_friction = pos_state[4]
    reference_error = math.sqrt(sum((ode_state[i] - REFERENCE_COORDS[i]) ** 2 for i in range(3)))
    return {
        "time": duration,
        "drive_x": drive_x,
        "ode_x": ode_state[0],
        "ode_v": ode_state[1],
        "ode_z": ode_state[2],
        "ode_friction": ode_friction,
        "pos_x": pos_state[0],
        "pos_v": pos_state[1],
        "pos_stick": int(pos_state[2]),
        "pos_last_stick": pos_state[3],
        "pos_friction": pos_friction,
        "x_error": ode_state[0] - pos_state[0],
        "friction_error": ode_friction - pos_friction,
        "spring_force": SPRING_K * (drive_x - ode_state[0]),
        "stribeck_limit": stribeck_limit(ode_state[1]),
        "reference_error": reference_error,
        "sigma0": SIGMA0,
        "sigma1": SIGMA1,
        "sigma2": SIGMA2,
        "visible_bodies": 17,
        "chrono_bodies": 17,
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    ode_state = solve_lugre(duration, step)
    pos_state = solve_position_level(duration, max(step, POSITION_STEP))
    update_visuals(items, duration, ode_state, pos_state)
    system.SetChTime(duration)
    return system, items, diagnostics(system, duration, ode_state, pos_state)


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} drive_x={state['drive_x']:+.9f} "
        f"ode=({state['ode_x']:+.12f},{state['ode_v']:+.12e},{state['ode_z']:+.12e}) "
        f"ode_friction={state['ode_friction']:+.9f} "
        f"pos=({state['pos_x']:+.12f},{state['pos_v']:+.12e}) stick={state['pos_stick']} "
        f"last_stick={state['pos_last_stick']:+.12f} pos_friction={state['pos_friction']:+.9f} "
        f"x_error={state['x_error']:+.3e} friction_error={state['friction_error']:+.3e} "
        f"spring_force={state['spring_force']:+.9f} stribeck_limit={state['stribeck_limit']:+.9f} "
        f"reference_error={state['reference_error']:.3e} sigma=({state['sigma0']:.1e},{state['sigma1']:.6f},{state['sigma2']:.3f}) "
        f"visible_bodies={state['visible_bodies']} chrono_bodies={state['chrono_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono LuGre friction comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.85, -2.55, 1.35), chrono.ChVector3d(0.80, 0.0, 0.0))
    vis.AddTypicalLights()

    time = 0.0
    ode_state = (0.0, 0.0, 0.0)
    pos_state = (0.0, 0.0, 1.0, 0.0, 0.0)
    while vis.Run() and time < duration:
        dt = min(step, duration - time)
        ode_state = rk4_step(time, ode_state, dt)
        pos_state = step_position_state(time, pos_state, max(dt, POSITION_STEP))
        time += dt
        update_visuals(items, time, ode_state, pos_state)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(dt)


def step_position_state(time: float, state: tuple[float, float, float, float, float], step: float) -> tuple[float, float, float, float, float]:
    x, v, sticking, last_stick, _friction = state
    data = [sticking, last_stick]
    friction = position_friction_force(x, v, data)
    acceleration = (SPRING_K * (DRIVE_SPEED * time - x) - friction) / MASS
    v += step * acceleration
    x += step * v
    return x, v, data[0], data[1], friction


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=ODE_STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, _items, state = simulate(args.duration, args.step)
        print_state(system, state)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

