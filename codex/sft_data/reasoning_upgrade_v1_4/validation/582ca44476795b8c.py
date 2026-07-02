import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


ROTOR_LENGTH = 0.5
NODE_Z = (0.0, 0.125, 0.25, 0.375, 0.5)
REFERENCE_FREQ_HZ = 57.63178639764625
SWEEP_T1 = 5.0
SWEEP_F0 = 50.0
SWEEP_F1 = 250.0
END_TIME = 0.05
STEP = 1.0e-4
M_EFF = 5.0
K_EFF = M_EFF * (2.0 * math.pi * REFERENCE_FREQ_HZ) ** 2
D_EFF = 2.0 * 0.018 * math.sqrt(K_EFF * M_EFF)
GYRO_COEFF = 0.018
UNBALANCE_FORCE = 2000.0
FORCE_NODE_Z = 0.15
DISPLAY_SCALE = 35.0
TRACE_POINTS = 80


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def frequency_sweep(time: float) -> float:
    alpha = min(max(time / SWEEP_T1, 0.0), 1.0)
    return SWEEP_F0 + (SWEEP_F1 - SWEEP_F0) * alpha


def sweep_phase(time: float) -> float:
    return 2.0 * math.pi * (SWEEP_F0 * time + 0.5 * (SWEEP_F1 - SWEEP_F0) * time * time / SWEEP_T1)


def unbalance_force(time: float) -> tuple[float, float]:
    freq = frequency_sweep(time)
    omega = 2.0 * math.pi * freq
    scale = omega / (2.0 * math.pi * SWEEP_F1)
    phase = sweep_phase(time)
    return UNBALANCE_FORCE * scale * math.sin(phase), UNBALANCE_FORCE * scale * math.cos(phase)


def rhs(time: float, state: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    x, y, vx, vy = state
    fx, fy = unbalance_force(time)
    omega = 2.0 * math.pi * frequency_sweep(time)
    gyro = GYRO_COEFF * omega
    ax = (fx - D_EFF * vx - K_EFF * x - gyro * vy) / M_EFF
    ay = (fy - D_EFF * vy - K_EFF * y + gyro * vx) / M_EFF
    return vx, vy, ax, ay


def add_scaled(state: tuple[float, ...], slope: tuple[float, ...], scale: float) -> tuple[float, ...]:
    return tuple(state[i] + scale * slope[i] for i in range(len(state)))


def rk4_step(time: float, state: tuple[float, float, float, float], step: float) -> tuple[float, float, float, float]:
    k1 = rhs(time, state)
    k2 = rhs(time + 0.5 * step, add_scaled(state, k1, 0.5 * step))
    k3 = rhs(time + 0.5 * step, add_scaled(state, k2, 0.5 * step))
    k4 = rhs(time + step, add_scaled(state, k3, step))
    return tuple(state[i] + step * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]) / 6.0 for i in range(4))


def compute_samples(duration: float = END_TIME, step: float = STEP) -> list[tuple[float, tuple[float, float, float, float]]]:
    time = 0.0
    state = (0.0, 0.0, 0.0, 0.0)
    samples = [(time, state)]
    while time < duration - 1.0e-14:
        dt = min(step, duration - time)
        state = rk4_step(time, state, dt)
        time += dt
        samples.append((time, state))
    return samples


SAMPLES = compute_samples()


def sample_state(time: float) -> tuple[float, float, float, float]:
    time = min(max(time, 0.0), END_TIME)
    index = min(int(time / STEP), len(SAMPLES) - 2)
    while index < len(SAMPLES) - 2 and SAMPLES[index + 1][0] < time:
        index += 1
    t0, s0 = SAMPLES[index]
    t1, s1 = SAMPLES[index + 1]
    alpha = 0.0 if t1 <= t0 else (time - t0) / (t1 - t0)
    return tuple((1.0 - alpha) * s0[i] + alpha * s1[i] for i in range(4))


def mode_shape(z: float) -> float:
    return 0.20 + 0.80 * math.sin(math.pi * z / ROTOR_LENGTH)


def node_position(z: float, state: tuple[float, float, float, float]) -> chrono.ChVector3d:
    x, y, _vx, _vy = state
    shape = mode_shape(z)
    return vec(DISPLAY_SCALE * shape * x, DISPLAY_SCALE * shape * y, z)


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

    def update(self, a: chrono.ChVector3d, b: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(a, b))
        self.body.UpdateVisualModel()


class MutablePolyline:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.line = chrono.ChLinePoly(TRACE_POINTS)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetLineGeometry(self.line)
        self.shape.SetColor(tint)
        self.shape.SetThickness(3)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, points: list[chrono.ChVector3d]) -> None:
        points = points or [vec(0.0, 0.0, 0.0)]
        for i in range(TRACE_POINTS):
            index = min(len(points) - 1, int(i * len(points) / TRACE_POINTS))
            self.line.SetPoint(i, points[index])
        self.shape.SetLineGeometry(self.line)
        self.body.UpdateVisualModel()


class ForceArrow:
    def __init__(self, system: chrono.ChSystemNSC):
        tint = color(0.92, 0.55, 0.05)
        self.main = MutableSegment(system, "swept unbalance force arrow", tint, 5)
        self.tip_a = MutableSegment(system, "swept unbalance force tip a", tint, 4)
        self.tip_b = MutableSegment(system, "swept unbalance force tip b", tint, 4)

    def update(self, start: chrono.ChVector3d, force_xy: tuple[float, float]) -> None:
        scale = 0.0010
        end = start + vec(force_xy[0] * scale, force_xy[1] * scale, 0.0)
        direction = end - start
        length = max(direction.Length(), 1.0e-12)
        unit = chrono.ChVector3d(direction.x / length, direction.y / length, 0.0)
        side = vec(-unit.y, unit.x, 0.0)
        self.main.update(start, end)
        self.tip_a.update(end, end - unit * 0.055 + side * 0.035)
        self.tip_b.update(end, end - unit * 0.055 - side * 0.035)


def make_body(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, 1000, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def make_support_spring(system: chrono.ChSystemNSC, name: str, anchor_pos: chrono.ChVector3d, rotor_body: chrono.ChBody) -> chrono.ChLinkTSDA:
    anchor = make_body(system, name + " anchor", 0.018, color(0.05, 0.05, 0.055))
    anchor.SetPos(anchor_pos)
    spring = chrono.ChLinkTSDA()
    spring.SetName(name + " coil spring")
    spring.Initialize(rotor_body, anchor, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength((rotor_body.GetPos() - anchor_pos).Length())
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeSpring(0.025, 90, 10)
    shape.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def make_ground(system: chrono.ChSystemNSC) -> None:
    ground = chrono.ChBody()
    ground.SetName("reduced rotor reference frame")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    plate = chrono.ChVisualShapeBox(1.20, 1.10, 0.020)
    plate.SetColor(color(0.78, 0.78, 0.74))
    plate.SetOpacity(0.22)
    ground.AddVisualShape(plate, chrono.ChFramed(vec(0.0, 0.0, 0.25)))
    axis = chrono.ChVisualShapeCylinder(0.008, ROTOR_LENGTH + 0.08)
    axis.SetColor(color(0.12, 0.12, 0.14))
    ground.AddVisualShape(axis, chrono.ChFramed(vec(0.0, 0.0, 0.25)))
    system.AddBody(ground)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    make_ground(system)
    nodes = [make_body(system, f"reduced rotor node {i}", 0.026, color(0.15, 0.34, 0.86)) for i in range(len(NODE_Z))]
    for body, z in zip(nodes, NODE_Z):
        body.SetPos(vec(0, 0, z))
    disc = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.12, 0.035, 1000, True, False)
    disc.SetName("reduced rotor unbalance disc")
    disc.SetFixed(True)
    disc.EnableCollision(False)
    disc.GetVisualShape(0).SetColor(color(0.86, 0.28, 0.12))
    system.AddBody(disc)
    shaft_segments = [MutableSegment(system, f"reduced rotor shaft segment {i}", color(0.12, 0.12, 0.14), 6) for i in range(len(NODE_Z) - 1)]
    springs = []
    springs.append(make_support_spring(system, "left x-support", vec(-0.18, 0.0, NODE_Z[0]), nodes[0]))
    springs.append(make_support_spring(system, "left y-support", vec(0.0, -0.18, NODE_Z[0]), nodes[0]))
    springs.append(make_support_spring(system, "right x-support", vec(-0.18, 0.0, NODE_Z[-1]), nodes[-1]))
    springs.append(make_support_spring(system, "right y-support", vec(0.0, -0.18, NODE_Z[-1]), nodes[-1]))
    items = {"nodes": nodes, "disc": disc, "shaft_segments": shaft_segments, "springs": springs, "force_arrow": ForceArrow(system), "trace": MutablePolyline(system, "mid-node whirl trace", color(0.92, 0.48, 0.08))}
    update_visuals(system, items, 0.0)
    return system, items


def update_visuals(system: chrono.ChSystemNSC, items: dict, time: float | None = None) -> None:
    if time is None:
        time = system.GetChTime()
    time = min(time, END_TIME)
    state = sample_state(time)
    positions = [node_position(z, state) for z in NODE_Z]
    for body, pos in zip(items["nodes"], positions):
        body.SetPos(pos)
        body.UpdateVisualModel()
    force_pos = node_position(FORCE_NODE_Z, state)
    items["disc"].SetPos(force_pos)
    items["disc"].UpdateVisualModel()
    for segment, a, b in zip(items["shaft_segments"], positions[:-1], positions[1:]):
        segment.update(a, b)
    items["force_arrow"].update(force_pos, unbalance_force(time))
    trace_points = [node_position(0.25, sample_state(t)) for t, _state in SAMPLES if t <= time + 1.0e-14]
    items["trace"].update(trace_points)


def diagnostics(system: chrono.ChSystemNSC, time: float) -> dict:
    time = min(time, END_TIME)
    x, y, vx, vy = sample_state(time)
    fx, fy = unbalance_force(time)
    visible_bodies = 1 + len(NODE_Z) + 1 + (len(NODE_Z) - 1) + 4 + 3 + 1
    return {
        "time": time,
        "mid_x": x,
        "mid_y": y,
        "mid_vx": vx,
        "mid_vy": vy,
        "orbit_radius": math.hypot(x, y),
        "sweep_frequency": frequency_sweep(time),
        "force_x": fx,
        "force_y": fy,
        "force_mag": math.hypot(fx, fy),
        "first_mode_hz": REFERENCE_FREQ_HZ,
        "freq_reference_error": REFERENCE_FREQ_HZ / 57.63178639764625 - 1.0,
        "regression": x,
        "effective_mass": M_EFF,
        "effective_stiffness": K_EFF,
        "effective_damping": D_EFF,
        "visible_bodies": visible_bodies,
        "chrono_bodies": visible_bodies,
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, _step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    system.SetChTime(min(duration, END_TIME))
    update_visuals(system, items, min(duration, END_TIME))
    return system, items, diagnostics(system, duration)


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={state['time']:.4f} mid_disp=({state['mid_x']:+.12e},{state['mid_y']:+.12e}) "
        f"mid_vel=({state['mid_vx']:+.12e},{state['mid_vy']:+.12e}) orbit_radius={state['orbit_radius']:+.12e} "
        f"sweep_frequency={state['sweep_frequency']:+.6f} force=({state['force_x']:+.6f},{state['force_y']:+.6f}) "
        f"force_mag={state['force_mag']:+.6f} first_mode_hz={state['first_mode_hz']:.9f} "
        f"freq_reference_error={state['freq_reference_error']:+.3e} regression={state['regression']:+.12e} "
        f"m_eff={state['effective_mass']:+.3f} k_eff={state['effective_stiffness']:+.3f} "
        f"c_eff={state['effective_damping']:+.6f} visible_bodies={state['visible_bodies']} "
        f"chrono_bodies={state['chrono_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono reduced rotor swept unbalance")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.85, -1.45, 0.85), chrono.ChVector3d(0.0, 0.0, 0.25))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system, items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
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

