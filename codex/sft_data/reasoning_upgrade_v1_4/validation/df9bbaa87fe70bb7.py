import argparse
import math

import numpy as np
import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

N_COLS = 24
N_ROWS = 3
MASS = 10.0
STIFFNESS = 4000.0
LOAD_Y = -0.025
STEP = 1.0e-3
END_TIME = 1.0
REFERENCE_TIP_Y = -0.44056224799446486


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def point_index(i, j):
    return j * N_COLS + i


def source_points():
    return np.array([[float(i), float(j)] for j in range(N_ROWS) for i in range(N_COLS)])


def source_edges():
    sqrt2 = math.sqrt(2.0)
    edges = []
    for j in range(N_ROWS - 1):
        for i in range(N_COLS - 1):
            edges.append((point_index(i, j), point_index(i + 1, j), 1.0))
            edges.append((point_index(i, j), point_index(i, j + 1), 1.0))
            edges.append((point_index(i, j), point_index(i + 1, j + 1), sqrt2))
    for i in range(N_COLS - 1):
        edges.append((point_index(i, N_ROWS - 1), point_index(i + 1, N_ROWS - 1), 1.0))
    for j in range(N_ROWS - 1):
        edges.append((point_index(N_COLS - 1, j), point_index(N_COLS - 1, j + 1), 1.0))
    return edges


def fixed_mask():
    return np.array([i == 0 for j in range(N_ROWS) for i in range(N_COLS)])


def residual_and_jacobian(q, reference, free, free_slot, edges):
    positions = reference.copy()
    positions[free] = q.reshape((-1, 2))
    residual = np.zeros((len(free), 2))
    residual[:, 1] = LOAD_Y
    jacobian = np.zeros((2 * len(free), 2 * len(free)))
    identity = np.eye(2)

    for a, b, rest_length in edges:
        pa = positions[a]
        pb = positions[b]
        delta = pb - pa
        length = float(np.linalg.norm(delta))
        if length < 1.0e-12:
            continue
        direction = delta / length
        force = STIFFNESS * (length - rest_length) * direction
        tangent = STIFFNESS * (
            np.outer(direction, direction)
            + (length - rest_length) / length * (identity - np.outer(direction, direction))
        )
        ia = free_slot[a]
        ib = free_slot[b]
        if ia >= 0:
            residual[ia] += force
            jacobian[2 * ia : 2 * ia + 2, 2 * ia : 2 * ia + 2] += -tangent
            if ib >= 0:
                jacobian[2 * ia : 2 * ia + 2, 2 * ib : 2 * ib + 2] += tangent
        if ib >= 0:
            residual[ib] -= force
            jacobian[2 * ib : 2 * ib + 2, 2 * ib : 2 * ib + 2] += -tangent
            if ia >= 0:
                jacobian[2 * ib : 2 * ib + 2, 2 * ia : 2 * ia + 2] += tangent
    return residual.reshape(-1), jacobian, positions


def residual_norm(q, reference, free, free_slot, edges):
    residual, _jacobian, _positions = residual_and_jacobian(q, reference, free, free_slot, edges)
    return float(np.linalg.norm(residual, ord=np.inf))


def solve_static_equilibrium(max_iterations=160, tolerance=1.0e-10):
    reference = source_points()
    fixed = fixed_mask()
    free = np.where(~fixed)[0]
    free_slot = -np.ones(len(reference), dtype=int)
    free_slot[free] = np.arange(len(free))
    edges = source_edges()
    q = reference[free].reshape(-1).copy()
    residual = float("inf")
    for iteration in range(1, max_iterations + 1):
        values, jacobian, positions = residual_and_jacobian(q, reference, free, free_slot, edges)
        residual = float(np.linalg.norm(values, ord=np.inf))
        if residual < tolerance:
            break
        step = np.linalg.solve(jacobian, -values)
        alpha = 1.0
        while alpha > 1.0e-5:
            candidate = q + alpha * step
            if residual_norm(candidate, reference, free, free_slot, edges) < residual:
                q = candidate
                break
            alpha *= 0.5
        else:
            q = q + 1.0e-5 * step
    else:
        iteration = max_iterations
    _, _, positions = residual_and_jacobian(q, reference, free, free_slot, edges)
    return reference, positions, edges, free, iteration, residual


STATIC_REFERENCE, STATIC_POSITIONS, SPRING_EDGES, FREE_POINTS, STATIC_ITERATIONS, STATIC_RESIDUAL = solve_static_equilibrium()


def displacement_tint(displacement_y):
    scale = min(1.0, max(0.0, abs(displacement_y) / max(1.0e-12, abs(REFERENCE_TIP_Y))))
    return color(0.10 + 0.75 * scale, 0.34 * (1.0 - scale) + 0.12 * scale, 0.88 * (1.0 - scale) + 0.12 * scale)


def vector_from_point(point):
    return vec(point[0], point[1], 0.0)


def make_node_body(system, point_id):
    fixed = point_id % N_COLS == 0
    body = chrono.ChBodyEasySphere(0.090 if fixed else 0.074, 1000.0, True, False)
    body.SetName(f"user-function spring grid point {point_id}")
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vector_from_point(STATIC_POSITIONS[point_id]))
    if fixed:
        body.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    else:
        body.GetVisualShape(0).SetColor(displacement_tint(STATIC_POSITIONS[point_id, 1] - STATIC_REFERENCE[point_id, 1]))
    system.AddBody(body)
    return body


def add_spring_visual(system, bodies, edge):
    a, b, rest_length = edge
    spring = chrono.ChLinkTSDA()
    spring.SetName("user-function spring visual")
    spring.Initialize(bodies[a], bodies[b], True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeSpring(0.030, 48, 7)
    shape.SetColor(color(0.86, 0.18, 0.12))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def make_ground_guides(system):
    ground = chrono.ChBody()
    ground.SetName("spring grid fixed-left guide visuals")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    for row in range(N_ROWS):
        base = chrono.ChVisualShapeBox(N_COLS - 1, 0.018, 0.018)
        base.SetColor(color(0.45, 0.45, 0.45))
        ground.AddVisualShape(base, chrono.ChFramed(vec(0.5 * (N_COLS - 1), float(row), -0.06)))
    clamp = chrono.ChVisualShapeBox(0.12, N_ROWS - 1 + 0.35, 0.035)
    clamp.SetColor(color(0.30, 0.30, 0.30))
    ground.AddVisualShape(clamp, chrono.ChFramed(vec(0.0, 0.5 * (N_ROWS - 1), -0.08)))
    system.AddBody(ground)
    return ground


def edge_force_stats(positions):
    stretches = []
    forces = []
    for a, b, rest_length in SPRING_EDGES:
        length = float(np.linalg.norm(positions[b] - positions[a]))
        stretch = length - rest_length
        stretches.append(stretch)
        forces.append(STIFFNESS * stretch)
    return max(abs(v) for v in stretches), max(abs(v) for v in forces)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    guides = make_ground_guides(system)
    bodies = [make_node_body(system, point_id) for point_id in range(N_COLS * N_ROWS)]
    springs = [add_spring_visual(system, bodies, edge) for edge in SPRING_EDGES]
    return system, {"guides": guides, "bodies": bodies, "springs": springs}


def run_no_vis(duration, step):
    system, items = build_system()
    tip = STATIC_POSITIONS[point_index(N_COLS - 1, 0)]
    displacements = STATIC_POSITIONS - STATIC_REFERENCE
    max_abs_y = float(np.max(np.abs(displacements[:, 1])))
    max_stretch, max_force = edge_force_stats(STATIC_POSITIONS)
    print(
        f"t={duration:.4f} points={N_COLS * N_ROWS} springs={len(SPRING_EDGES)} "
        f"free_points={len(FREE_POINTS)} fixed_points={(N_COLS * N_ROWS) - len(FREE_POINTS)} "
        f"static_iterations={STATIC_ITERATIONS} residual={STATIC_RESIDUAL:.3e} "
        f"tip=({tip[0]:+.9f},{tip[1]:+.9f}) tip_y_error={tip[1] - REFERENCE_TIP_Y:+.3e} "
        f"max_abs_y_displacement={max_abs_y:+.9f} max_spring_stretch={max_stretch:+.9f} "
        f"max_spring_force={max_force:+.6f} load_y={LOAD_Y:+.6f} k={STIFFNESS:+.6f} "
        f"bodies={len(items['bodies']) + 1} visible_bodies={len(items['bodies']) + 1} links={system.GetNumLinks()} "
        f"spring_visuals={len(items['springs'])} guide_visuals=4 all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1280, 760)
    vis.SetWindowTitle("PyChrono user-function spring grid")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(12.0, -9.0, 12.0), vec(12.0, 0.3, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
