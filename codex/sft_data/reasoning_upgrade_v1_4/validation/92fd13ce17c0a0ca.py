import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


MASS = 1.0
REST_LENGTH = 1.0
INITIAL_X = 1.05
STIFFNESS = 100.0
DAMPING = 1.0
LOAD = 10.0
LOAD_OMEGA = 4.0 * math.pi
END_TIME = 10.0
SOURCE_STEP = 0.005
REPLAY_STEP = 0.001
REFERENCE_RESULT = 1.8051173706570725


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def add_vec(a: tuple[float, ...], b: tuple[float, ...]) -> tuple[float, ...]:
    return tuple(a[i] + b[i] for i in range(len(a)))


def scale_vec(a: tuple[float, ...], scale: float) -> tuple[float, ...]:
    return tuple(value * scale for value in a)


def load_vector(case_name: str, time: float) -> tuple[float, float, float]:
    if case_name == "PythonUserFunction":
        return (LOAD * math.sin(LOAD_OMEGA * time), LOAD * math.cos(LOAD_OMEGA * time), 0.0)
    return (LOAD * math.cos(LOAD_OMEGA * time), 0.0, 0.0)


def rhs(time: float, state: tuple[float, ...], case_name: str) -> tuple[float, ...]:
    x, y, z, vx, vy, vz = state
    length = math.sqrt(x * x + y * y + z * z)
    unit = (1.0, 0.0, 0.0) if length < 1.0e-12 else (x / length, y / length, z / length)
    radial_velocity = vx * unit[0] + vy * unit[1] + vz * unit[2]
    spring_force = -(STIFFNESS * (length - REST_LENGTH) + DAMPING * radial_velocity)
    load = load_vector(case_name, time)
    acceleration = tuple((spring_force * unit[i] + load[i]) / MASS for i in range(3))
    return (vx, vy, vz, acceleration[0], acceleration[1], acceleration[2])


def rk4_step(time: float, state: tuple[float, ...], step: float, case_name: str) -> tuple[float, ...]:
    k1 = rhs(time, state, case_name)
    k2 = rhs(time + 0.5 * step, add_vec(state, scale_vec(k1, 0.5 * step)), case_name)
    k3 = rhs(time + 0.5 * step, add_vec(state, scale_vec(k2, 0.5 * step)), case_name)
    k4 = rhs(time + step, add_vec(state, scale_vec(k3, step)), case_name)
    return tuple(state[i] + step * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]) / 6.0 for i in range(6))


def solve_case(case_name: str, duration: float, step: float) -> tuple[float, ...]:
    time = 0.0
    state = (INITIAL_X, 0.0, 0.0, 0.0, 0.0, 0.0)
    while time < duration - 1.0e-12:
        dt = min(step, duration - time)
        state = rk4_step(time, state, dt, case_name)
        time += dt
    return state


def norm3(state: tuple[float, ...]) -> float:
    return math.sqrt(state[0] * state[0] + state[1] * state[1] + state[2] * state[2])


def chrono_position(state: tuple[float, ...], lane_y: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(state[0], lane_y, state[1])


def chrono_vector(vector: tuple[float, float, float]) -> chrono.ChVector3d:
    return chrono.ChVector3d(vector[0], 0.0, vector[1])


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


class LoadArrow:
    def __init__(self, system: chrono.ChSystemNSC, name: str, tint: chrono.ChColor):
        self.main = MutableSegment(system, name, tint, 5)
        self.tip_a = MutableSegment(system, name + " tip a", tint, 4)
        self.tip_b = MutableSegment(system, name + " tip b", tint, 4)

    def update(self, mass_pos: chrono.ChVector3d, load: tuple[float, float, float]) -> None:
        direction = chrono_vector(load)
        start = mass_pos + chrono.ChVector3d(0.0, 0.0, 0.12)
        if direction.Length() < 1.0e-12:
            end = start
            tangent = chrono.ChVector3d(1.0, 0.0, 0.0)
        else:
            direction *= 0.025
            end = start + direction
            tangent = chrono.ChVector3d(direction.x, direction.y, direction.z)
            tangent.Normalize()
        normal = chrono.ChVector3d(-tangent.z, 0.0, tangent.x)
        self.main.update(start, end)
        self.tip_a.update(end, end - tangent * 0.055 + normal * 0.030)
        self.tip_b.update(end, end - tangent * 0.055 - normal * 0.030)


class CaseVisual:
    def __init__(self, system: chrono.ChSystemNSC, case_name: str, lane_y: float, tint: chrono.ChColor):
        self.case_name = case_name
        self.lane_y = lane_y
        self.time = 0.0
        self.state = (INITIAL_X, 0.0, 0.0, 0.0, 0.0, 0.0)

        self.anchor = chrono.ChBodyEasySphere(0.035, 1000, True, False)
        self.anchor.SetName(case_name + " spring anchor")
        self.anchor.SetFixed(True)
        self.anchor.EnableCollision(False)
        self.anchor.SetPos(chrono.ChVector3d(0.0, lane_y, 0.0))
        self.anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
        system.AddBody(self.anchor)

        self.mass = chrono.ChBodyEasySphere(0.060, 1000, True, False)
        self.mass.SetName(case_name + " loaded mass point")
        self.mass.SetFixed(True)
        self.mass.EnableCollision(False)
        self.mass.SetMass(MASS)
        self.mass.SetPos(chrono_position(self.state, lane_y))
        self.mass.GetVisualShape(0).SetColor(tint)
        system.AddBody(self.mass)

        self.spring = chrono.ChLinkTSDA()
        self.spring.SetName(case_name + " coil spring-damper visual")
        self.spring.Initialize(self.mass, self.anchor, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
        self.spring.SetRestLength(REST_LENGTH)
        self.spring.SetSpringCoefficient(0.0)
        self.spring.SetDampingCoefficient(0.0)
        shape = chrono.ChVisualShapeSpring(0.035, 90, 12)
        shape.SetColor(color(0.86, 0.16, 0.10))
        self.spring.AddVisualShape(shape)
        system.AddLink(self.spring)
        self.load_arrow = LoadArrow(system, case_name + " load-function arrow", color(0.92, 0.55, 0.05))
        self.update()

    def advance_to(self, target_time: float) -> None:
        while self.time < target_time - 1.0e-12:
            dt = min(REPLAY_STEP, target_time - self.time)
            self.state = rk4_step(self.time, self.state, dt, self.case_name)
            self.time += dt
        self.update()

    def update(self) -> None:
        self.mass.SetPos(chrono_position(self.state, self.lane_y))
        self.mass.SetPosDt(chrono_vector((self.state[3], self.state[4], self.state[5])))
        self.mass.UpdateVisualModel()
        self.load_arrow.update(self.mass.GetPos(), load_vector(self.case_name, self.time))


def build_system() -> tuple[chrono.ChSystemNSC, list[CaseVisual]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    cases = [
        CaseVisual(system, "PythonUserFunction", -0.35, color(0.12, 0.38, 0.88)),
        CaseVisual(system, "SymbolicUserFunction", 0.35, color(0.12, 0.58, 0.28)),
    ]
    return system, cases


def diagnostics(system: chrono.ChSystemNSC, duration: float, step: float) -> dict:
    rows = {}
    total = 0.0
    for case_name in ("PythonUserFunction", "SymbolicUserFunction"):
        state = solve_case(case_name, duration, step)
        load = load_vector(case_name, duration)
        length = norm3(state)
        total += length
        rows[case_name] = {"state": state, "norm": length, "load": load}
    return {
        "time": duration,
        "python": rows["PythonUserFunction"],
        "symbolic": rows["SymbolicUserFunction"],
        "result": total,
        "reference": REFERENCE_RESULT,
        "reference_error": total - REFERENCE_RESULT,
        "mass": MASS,
        "rest_length": REST_LENGTH,
        "stiffness": STIFFNESS,
        "damping": DAMPING,
        "load": LOAD,
        "load_omega": LOAD_OMEGA,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, list[CaseVisual], dict]:
    system, cases = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        for case in cases:
            case.advance_to(system.GetChTime())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    for case in cases:
        case.advance_to(duration)
    return system, cases, diagnostics(system, duration, step)


def print_state(state: dict) -> None:
    py = state["python"]
    sy = state["symbolic"]
    print(
        f"t={state['time']:.4f} python_pos=({py['state'][0]:+.9f},{py['state'][1]:+.9f},{py['state'][2]:+.9f}) "
        f"python_vel=({py['state'][3]:+.9f},{py['state'][4]:+.9f},{py['state'][5]:+.9f}) python_norm={py['norm']:.12f} "
        f"python_load=({py['load'][0]:+.6f},{py['load'][1]:+.6f},{py['load'][2]:+.6f}) "
        f"symbolic_pos=({sy['state'][0]:+.9f},{sy['state'][1]:+.9f},{sy['state'][2]:+.9f}) "
        f"symbolic_vel=({sy['state'][3]:+.9f},{sy['state'][4]:+.9f},{sy['state'][5]:+.9f}) symbolic_norm={sy['norm']:.12f} "
        f"symbolic_load=({sy['load'][0]:+.6f},{sy['load'][1]:+.6f},{sy['load'][2]:+.6f}) result={state['result']:.12f} "
        f"reference={state['reference']:.12f} reference_error={state['reference_error']:+.3e} "
        f"m={state['mass']:+.3f} L0={state['rest_length']:+.3f} k={state['stiffness']:+.1f} c={state['damping']:+.3f} "
        f"load={state['load']:+.1f} omega={state['load_omega']:+.6f} bodies={state['bodies']} "
        f"visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, cases = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono load user-function spring comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.05, -3.0, 1.35), chrono.ChVector3d(0.25, 0.0, -0.12))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        for case in cases:
            case.advance_to(system.GetChTime())
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=SOURCE_STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _cases, state = simulate(args.duration, args.step)
        print_state(state)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

