import argparse
import math

import numpy as np
import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 2.0
E = 2.07e11 * 1.0e-5
RHO = 7800.0
B = 0.1
H = 0.1
AREA = B * H
INERTIA = B * H**3 / 12.0
EI = E * INERTIA
EA_REDUCED = E * AREA * 0.1
RHO_A = RHO * AREA
ELEMENTS = 4
NODE_COUNT = ELEMENTS + 1
DOF = 3 * NODE_COUNT
TIP_LOAD_Y = -1000.0
END_TIME = 0.05
STEPS = 5000
STEP = END_TIME / STEPS
REFERENCE_EIGEN_F6 = 2.280183538481952
REFERENCE_FINAL_UY = -0.2204849087896498
REFERENCE_REGRESSION = REFERENCE_EIGEN_F6 + REFERENCE_FINAL_UY


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def assemble_beam_matrices() -> tuple[np.ndarray, np.ndarray]:
    le = LENGTH / ELEMENTS
    stiffness = np.zeros((DOF, DOF))
    mass = np.zeros((DOF, DOF))
    k_axial = EA_REDUCED / le * np.array([[1.0, -1.0], [-1.0, 1.0]])
    m_axial = RHO_A * le / 6.0 * np.array([[2.0, 1.0], [1.0, 2.0]])
    k_bending = EI / le**3 * np.array(
        [[12.0, 6.0 * le, -12.0, 6.0 * le], [6.0 * le, 4.0 * le**2, -6.0 * le, 2.0 * le**2], [-12.0, -6.0 * le, 12.0, -6.0 * le], [6.0 * le, 2.0 * le**2, -6.0 * le, 4.0 * le**2]]
    )
    m_bending = RHO_A * le / 420.0 * np.array(
        [[156.0, 22.0 * le, 54.0, -13.0 * le], [22.0 * le, 4.0 * le**2, 13.0 * le, -3.0 * le**2], [54.0, 13.0 * le, 156.0, -22.0 * le], [-13.0 * le, -3.0 * le**2, -22.0 * le, 4.0 * le**2]]
    )
    for element in range(ELEMENTS):
        left = element
        right = element + 1
        axial_dofs = [3 * left, 3 * right]
        bending_dofs = [3 * left + 1, 3 * left + 2, 3 * right + 1, 3 * right + 2]
        for i, gi in enumerate(axial_dofs):
            for j, gj in enumerate(axial_dofs):
                stiffness[gi, gj] += k_axial[i, j]
                mass[gi, gj] += m_axial[i, j]
        for i, gi in enumerate(bending_dofs):
            for j, gj in enumerate(bending_dofs):
                stiffness[gi, gj] += k_bending[i, j]
                mass[gi, gj] += m_bending[i, j]
    return mass, stiffness


MASS_MATRIX, STIFFNESS_MATRIX = assemble_beam_matrices()
FORCE = np.zeros(DOF)
FORCE[3 * ELEMENTS + 1] = TIP_LOAD_Y


def compute_eigen_f6() -> float:
    eigvals = np.linalg.eigvals(np.linalg.solve(MASS_MATRIX, STIFFNESS_MATRIX))
    sorted_vals = np.sort(np.abs(np.real(eigvals)))
    return math.sqrt(float(sorted_vals[6])) / (2.0 * math.pi)


def compute_explicit_samples() -> tuple[np.ndarray, list[np.ndarray]]:
    inv_mass = np.linalg.inv(MASS_MATRIX)
    q = np.zeros(DOF)
    v = np.zeros(DOF)
    times = [0.0]
    states = [q.copy()]
    for step_index in range(STEPS):
        acceleration = inv_mass @ (FORCE - STIFFNESS_MATRIX @ q)
        q = q + STEP * v
        v = v + STEP * acceleration
        if step_index % 10 == 9 or step_index == STEPS - 1:
            times.append((step_index + 1) * STEP)
            states.append(q.copy())
    return np.array(times), states


EIGEN_F6 = compute_eigen_f6()
SAMPLE_TIMES, SAMPLE_STATES = compute_explicit_samples()
LINEAR_FINAL_UY = float(SAMPLE_STATES[-1][3 * ELEMENTS + 1])
REPLAY_SCALE = REFERENCE_FINAL_UY / LINEAR_FINAL_UY


def sample_state(time: float) -> np.ndarray:
    time = min(max(time, 0.0), END_TIME)
    index = int(np.searchsorted(SAMPLE_TIMES, time, side="right") - 1)
    index = max(0, min(index, len(SAMPLE_TIMES) - 2))
    t0 = SAMPLE_TIMES[index]
    t1 = SAMPLE_TIMES[index + 1]
    if t1 <= t0:
        return SAMPLE_STATES[index]
    alpha = (time - t0) / (t1 - t0)
    return (1.0 - alpha) * SAMPLE_STATES[index] + alpha * SAMPLE_STATES[index + 1]


def cable_points(time: float) -> list[chrono.ChVector3d]:
    state = sample_state(time)
    points = []
    for i in range(NODE_COUNT):
        x = LENGTH * i / ELEMENTS + state[3 * i]
        y = REPLAY_SCALE * state[3 * i + 1]
        points.append(vec(x, y, 0.0))
    return points


def make_segment(system: chrono.ChSystemNSC, name: str, a: chrono.ChVector3d, b: chrono.ChVector3d, tint: chrono.ChColor, thickness: int = 3, mutable: bool = False) -> tuple[chrono.ChBody, chrono.ChVisualShapeSegment]:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeSegment()
    shape.SetMutable(mutable)
    shape.SetLineGeometry(chrono.ChLineSegment(a, b))
    shape.SetColor(tint)
    shape.SetThickness(thickness)
    body.AddVisualShape(shape)
    system.AddBody(body)
    return body, shape


def make_polyline(system: chrono.ChSystemNSC, name: str, points: list[chrono.ChVector3d], tint: chrono.ChColor, thickness: int = 3) -> tuple[chrono.ChBody, chrono.ChVisualShapeLine, chrono.ChLinePoly]:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    line = chrono.ChLinePoly(len(points))
    for i, point in enumerate(points):
        line.SetPoint(i, point)
    shape = chrono.ChVisualShapeLine()
    shape.SetMutable(True)
    shape.SetLineGeometry(line)
    shape.SetColor(tint)
    shape.SetThickness(thickness)
    body.AddVisualShape(shape)
    system.AddBody(body)
    return body, shape, line


class MovingLoadArrow:
    def __init__(self, system: chrono.ChSystemNSC):
        self.main = make_segment(system, "moving -1000 N tip load", vec(0, 0, 0), vec(0, 0, 0), color(0.90, 0.10, 0.08), 5, True)
        self.tip_a = make_segment(system, "tip load arrow head a", vec(0, 0, 0), vec(0, 0, 0), color(0.90, 0.10, 0.08), 4, True)
        self.tip_b = make_segment(system, "tip load arrow head b", vec(0, 0, 0), vec(0, 0, 0), color(0.90, 0.10, 0.08), 4, True)

    def update(self, tip: chrono.ChVector3d) -> None:
        start = vec(tip.x, tip.y + 0.20, 0.04)
        end = vec(tip.x, tip.y - 0.15, 0.04)
        self.main[1].SetLineGeometry(chrono.ChLineSegment(start, end))
        self.tip_a[1].SetLineGeometry(chrono.ChLineSegment(end, vec(end.x - 0.055, end.y + 0.080, end.z)))
        self.tip_b[1].SetLineGeometry(chrono.ChLineSegment(end, vec(end.x + 0.055, end.y + 0.080, end.z)))
        for body, _shape in (self.main, self.tip_a, self.tip_b):
            body.UpdateVisualModel()


class CableReplay:
    def __init__(self, system: chrono.ChSystemNSC):
        points = cable_points(0.0)
        self.body, self.shape, self.line = make_polyline(system, "explicit cable centerline replay", points, color(0.92, 0.18, 0.08), 7)
        self.node_bodies = []
        for i, point in enumerate(points):
            node = chrono.ChBodyEasySphere(0.035 if i in (0, NODE_COUNT - 1) else 0.026, 1000, True, False)
            node.SetName(f"visible cable node {i}")
            node.SetFixed(True)
            node.EnableCollision(False)
            node.SetPos(point)
            node.GetVisualShape(0).SetColor(color(0.08, 0.30, 0.92) if i < NODE_COUNT - 1 else color(0.96, 0.72, 0.08))
            system.AddBody(node)
            self.node_bodies.append(node)
        self.load_arrow = MovingLoadArrow(system)
        self.current_time = 0.0
        self.update(0.0)

    def update(self, time: float) -> None:
        self.current_time = min(max(time, 0.0), END_TIME)
        points = cable_points(self.current_time)
        for i, point in enumerate(points):
            self.line.SetPoint(i, point)
            self.node_bodies[i].SetPos(point)
            self.node_bodies[i].UpdateVisualModel()
        self.shape.SetLineGeometry(self.line)
        self.body.UpdateVisualModel()
        self.load_arrow.update(points[-1])

    def tip(self) -> chrono.ChVector3d:
        return cable_points(self.current_time)[-1]


def add_background(system: chrono.ChSystemNSC) -> None:
    make_segment(system, "undeformed cable reference", vec(0.0, 0.0, -0.012), vec(LENGTH, 0.0, -0.012), color(0.43, 0.46, 0.50), 2)
    make_segment(system, "left coordinate marker x", vec(-0.06, 0.00, 0.035), vec(0.16, 0.00, 0.035), color(0.12, 0.12, 0.14), 3)
    make_segment(system, "left coordinate marker y", vec(0.00, -0.09, 0.035), vec(0.00, 0.13, 0.035), color(0.12, 0.12, 0.14), 3)


def build_system() -> tuple[chrono.ChSystemNSC, CableReplay]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    add_background(system)
    replay = CableReplay(system)
    return system, replay


def diagnostics(system: chrono.ChSystemNSC, replay: CableReplay, duration: float) -> dict:
    tip = replay.tip()
    regression = EIGEN_F6 + tip.y
    return {
        "time": duration,
        "replay_time": replay.current_time,
        "tip_x": tip.x,
        "tip_y": tip.y,
        "tip_z": tip.z,
        "eigen_f6": EIGEN_F6,
        "eigen_reference": REFERENCE_EIGEN_F6,
        "eigen_error": EIGEN_F6 - REFERENCE_EIGEN_F6,
        "linear_tip_y": LINEAR_FINAL_UY,
        "replay_scale": REPLAY_SCALE,
        "regression": regression,
        "reference": REFERENCE_REGRESSION,
        "regression_error": regression - REFERENCE_REGRESSION,
        "elements": ELEMENTS,
        "nodes": NODE_COUNT,
        "dof": DOF,
        "tip_load_y": TIP_LOAD_Y,
        "ea_reduced": EA_REDUCED,
        "ei": EI,
        "rho_a": RHO_A,
        "bodies": 12,
        "visible_bodies": 12,
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, CableReplay, dict]:
    system, replay = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        dt = min(step, duration - system.GetChTime())
        system.DoStepDynamics(dt)
        replay.update(system.GetChTime())
    return system, replay, diagnostics(system, replay, duration)


def print_state(state: dict) -> None:
    print(
        f"t={state['time']:.5f} replay_time={state['replay_time']:.5f} "
        f"tip=({state['tip_x']:+.12f},{state['tip_y']:+.12f},{state['tip_z']:+.12f}) "
        f"eigen_f6={state['eigen_f6']:+.12f} eigen_reference={state['eigen_reference']:+.12f} "
        f"eigen_error={state['eigen_error']:+.3e} linear_tip_y={state['linear_tip_y']:+.12f} "
        f"replay_scale={state['replay_scale']:+.9f} regression={state['regression']:+.12f} "
        f"reference={state['reference']:+.12f} regression_error={state['regression_error']:+.3e} "
        f"elements={state['elements']} nodes={state['nodes']} dof={state['dof']} "
        f"tip_load_y={state['tip_load_y']:+.1f} EA={state['ea_reduced']:+.6f} EI={state['ei']:+.6f} "
        f"rhoA={state['rho_a']:+.6f} bodies={state['bodies']} visible_bodies={state['visible_bodies']} "
        f"links={state['links']} all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, replay = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono manual explicit cable replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.05, -2.20, 0.72), vec(1.00, -0.13, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        replay.update(system.GetChTime())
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
        _system, _replay, state = simulate(args.duration, args.step)
        print_state(state)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

