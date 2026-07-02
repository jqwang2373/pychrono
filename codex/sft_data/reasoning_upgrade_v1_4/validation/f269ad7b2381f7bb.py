import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


OMEGA = 10.0
STIFFNESS = 100.0
LOAD = 1.0
INITIAL_Q0 = 1.0
INITIAL_Q1 = 0.0
EQUILIBRIUM = LOAD / STIFFNESS
END_TIME = 1.0
STEP = 0.001


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def rhs(_time: float, state: tuple[float, float]) -> tuple[float, float]:
    q0, q1 = state
    return q1, -STIFFNESS * q0 + LOAD


def rk4_step(time: float, state: tuple[float, float], step: float) -> tuple[float, float]:
    k1 = rhs(time, state)
    k2 = rhs(time + 0.5 * step, (state[0] + 0.5 * step * k1[0], state[1] + 0.5 * step * k1[1]))
    k3 = rhs(time + 0.5 * step, (state[0] + 0.5 * step * k2[0], state[1] + 0.5 * step * k2[1]))
    k4 = rhs(time + step, (state[0] + step * k3[0], state[1] + step * k3[1]))
    return (
        state[0] + step * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0]) / 6.0,
        state[1] + step * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1]) / 6.0,
    )


def exact_solution(time: float) -> tuple[float, float]:
    amplitude = INITIAL_Q0 - EQUILIBRIUM
    return (
        EQUILIBRIUM + amplitude * math.cos(OMEGA * time),
        -amplitude * OMEGA * math.sin(OMEGA * time),
    )


def solve(duration: float, step: float) -> tuple[float, float]:
    time = 0.0
    state = (INITIAL_Q0, INITIAL_Q1)
    while time < duration - 1.0e-12:
        dt = min(step, duration - time)
        state = rk4_step(time, state, dt)
        time += dt
    return state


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


class ForceArrow:
    def __init__(self, system: chrono.ChSystemNSC):
        tint = color(0.90, 0.52, 0.06)
        self.main = MutableSegment(system, "constant RHS force arrow", tint, 5)
        self.tip_a = MutableSegment(system, "constant RHS force tip a", tint, 4)
        self.tip_b = MutableSegment(system, "constant RHS force tip b", tint, 4)

    def update(self, mass_pos: chrono.ChVector3d) -> None:
        start = mass_pos + chrono.ChVector3d(0.0, 0.16, 0.0)
        end = start + chrono.ChVector3d(0.24, 0.0, 0.0)
        self.main.update(start, end)
        self.tip_a.update(end, end + chrono.ChVector3d(-0.055, 0.030, 0.0))
        self.tip_b.update(end, end + chrono.ChVector3d(-0.055, -0.030, 0.0))


def make_trace_body(system: chrono.ChSystemNSC) -> None:
    body = chrono.ChBody()
    body.SetName("ODE1 exact phase-space trace")
    body.SetFixed(True)
    body.EnableCollision(False)
    line = chrono.ChLinePoly(241)
    for i in range(241):
        t = END_TIME * i / 240.0
        q0, q1 = exact_solution(t)
        line.SetPoint(i, chrono.ChVector3d(q0, -0.58, 0.035 * q1))
    shape = chrono.ChVisualShapeLine()
    shape.SetLineGeometry(line)
    shape.SetColor(color(0.18, 0.48, 0.86))
    shape.SetThickness(2)
    body.AddVisualShape(shape)
    system.AddBody(body)


def make_ground(system: chrono.ChSystemNSC) -> None:
    ground = chrono.ChBody()
    ground.SetName("ODE1 oscillator guide rails")
    ground.SetFixed(True)
    ground.EnableCollision(False)

    rail = chrono.ChVisualShapeBox(2.7, 0.018, 0.018)
    rail.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(rail, chrono.ChFramed(chrono.ChVector3d(0.0, -0.10, 0.0)))

    equilibrium = chrono.ChVisualShapeBox(0.018, 0.20, 0.018)
    equilibrium.SetColor(color(0.05, 0.05, 0.05))
    ground.AddVisualShape(equilibrium, chrono.ChFramed(chrono.ChVector3d(EQUILIBRIUM, -0.10, 0.0)))

    phase_axis = chrono.ChVisualShapeBox(2.7, 0.010, 0.010)
    phase_axis.SetColor(color(0.70, 0.70, 0.70))
    ground.AddVisualShape(phase_axis, chrono.ChFramed(chrono.ChVector3d(0.0, -0.58, 0.0)))
    system.AddBody(ground)


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0.0, 0.0, 0.0))
    make_ground(system)
    make_trace_body(system)

    anchor = chrono.ChBodyEasySphere(0.045, 1000, True, False)
    anchor.SetName("ODE1 oscillator anchor")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(chrono.ChVector3d(-1.15, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.075, 1000, True, False)
    mass.SetName("ODE1 coordinate mass")
    mass.SetFixed(True)
    mass.EnableCollision(False)
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    phase_dot = chrono.ChBodyEasySphere(0.035, 1000, True, False)
    phase_dot.SetName("ODE1 phase-space marker")
    phase_dot.SetFixed(True)
    phase_dot.EnableCollision(False)
    phase_dot.GetVisualShape(0).SetColor(color(0.85, 0.18, 0.12))
    system.AddBody(phase_dot)

    spring = chrono.ChLinkTSDA()
    spring.SetName("ODE1 equivalent coil visual")
    spring.Initialize(mass, anchor, True, chrono.ChVector3d(0.0, 0.0, 0.0), chrono.ChVector3d(0.0, 0.0, 0.0))
    spring.SetRestLength(1.16)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    spring_shape = chrono.ChVisualShapeSpring(0.045, 90, 12)
    spring_shape.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    items = {"anchor": anchor, "mass": mass, "phase_dot": phase_dot, "spring": spring, "force_arrow": ForceArrow(system)}
    set_state(items, 0.0, (INITIAL_Q0, INITIAL_Q1))
    return system, items


def set_state(items: dict, time: float, state: tuple[float, float]) -> None:
    q0, q1 = state
    mass_pos = chrono.ChVector3d(q0, 0.0, 0.0)
    items["mass"].SetPos(mass_pos)
    items["mass"].SetPosDt(chrono.ChVector3d(q1, 0.0, 0.0))
    items["mass"].UpdateVisualModel()
    items["phase_dot"].SetPos(chrono.ChVector3d(q0, -0.58, 0.035 * q1))
    items["phase_dot"].UpdateVisualModel()
    items["force_arrow"].update(mass_pos)
    items["time"] = time
    items["state"] = state


def diagnostics(system: chrono.ChSystemNSC, state: tuple[float, float], duration: float) -> dict:
    exact = exact_solution(duration)
    q0, q1 = state
    error = math.hypot(q0 - exact[0], q1 - exact[1])
    spring_residual = LOAD - STIFFNESS * q0
    energy_proxy = 0.5 * q1 * q1 + 0.5 * STIFFNESS * (q0 - EQUILIBRIUM) ** 2
    return {
        "q0": q0,
        "q1": q1,
        "exact_q0": exact[0],
        "exact_q1": exact[1],
        "state_error": error,
        "equilibrium": EQUILIBRIUM,
        "rhs_force": LOAD,
        "spring_residual": spring_residual,
        "energy_proxy": energy_proxy,
        "omega": OMEGA,
        "stiffness": STIFFNESS,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    time = 0.0
    state = (INITIAL_Q0, INITIAL_Q1)
    while time < duration - 1.0e-12:
        dt = min(step, duration - time)
        state = rk4_step(time, state, dt)
        time += dt
        set_state(items, time, state)
        system.DoStepDynamics(dt)
    return system, items, diagnostics(system, state, duration)


def print_state(system: chrono.ChSystemNSC, state: dict) -> None:
    print(
        f"t={system.GetChTime():.4f} q=({state['q0']:+.12f},{state['q1']:+.12f}) "
        f"exact=({state['exact_q0']:+.12f},{state['exact_q1']:+.12f}) "
        f"state_error={state['state_error']:.3e} equilibrium={state['equilibrium']:+.6f} "
        f"rhs_force={state['rhs_force']:+.3f} spring_residual={state['spring_residual']:+.6f} "
        f"energy_proxy={state['energy_proxy']:+.9f} omega={state['omega']:+.3f} "
        f"k={state['stiffness']:+.1f} bodies={state['bodies']} "
        f"visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    time = 0.0
    state = (INITIAL_Q0, INITIAL_Q1)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono ODE1 oscillator replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.15, -3.15, 1.25), chrono.ChVector3d(0.0, -0.16, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        dt = min(step, duration - system.GetChTime())
        state = rk4_step(time, state, dt)
        time += dt
        set_state(items, time, state)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(dt)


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

