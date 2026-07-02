import argparse
import math

import numpy as np
import pychrono.core as chrono

RECORD_VARIANT = "precise"


N_COLS = 24
N_ROWS = 3
MASS = 10.0
STIFFNESS = 4000.0
LOAD_Y = -0.025
END_TIME = 1.0
REFERENCE_TIP_Y = -0.44056224799446486
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def point_index(col, row):
    return row * N_COLS + col


def reference_points():
    return np.array([[float(col), float(row)] for row in range(N_ROWS) for col in range(N_COLS)])


def spring_edges():
    edges = []
    root2 = math.sqrt(2.0)
    for row in range(N_ROWS - 1):
        for col in range(N_COLS - 1):
            edges.append((point_index(col, row), point_index(col + 1, row), 1.0))
            edges.append((point_index(col, row), point_index(col, row + 1), 1.0))
            edges.append((point_index(col, row), point_index(col + 1, row + 1), root2))
    for col in range(N_COLS - 1):
        edges.append((point_index(col, N_ROWS - 1), point_index(col + 1, N_ROWS - 1), 1.0))
    for row in range(N_ROWS - 1):
        edges.append((point_index(N_COLS - 1, row), point_index(N_COLS - 1, row + 1), 1.0))
    return edges


def fixed_mask():
    return np.array([col == 0 for row in range(N_ROWS) for col in range(N_COLS)])


def residual_and_jacobian(q, reference, free, free_slot, edges):
    positions = reference.copy()
    positions[free] = q.reshape((-1, 2))
    residual = np.zeros((len(free), 2))
    residual[:, 1] = LOAD_Y
    jacobian = np.zeros((2 * len(free), 2 * len(free)))
    identity = np.eye(2)
    for a, b, rest in edges:
        pa = positions[a]
        pb = positions[b]
        delta = pb - pa
        length = float(np.linalg.norm(delta))
        if length < 1.0e-12:
            continue
        direction = delta / length
        force = STIFFNESS * (length - rest) * direction
        tangent = STIFFNESS * (
            np.outer(direction, direction)
            + (length - rest) / length * (identity - np.outer(direction, direction))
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
    values, _jacobian, _positions = residual_and_jacobian(q, reference, free, free_slot, edges)
    return float(np.linalg.norm(values, ord=np.inf))


def solve_static_equilibrium(max_iterations=160, tolerance=1.0e-10):
    reference = reference_points()
    fixed = fixed_mask()
    free = np.where(~fixed)[0]
    free_slot = -np.ones(len(reference), dtype=int)
    free_slot[free] = np.arange(len(free))
    edges = spring_edges()
    q = reference[free].reshape(-1).copy()
    residual = float("inf")
    iterations = 0
    for iterations in range(1, max_iterations + 1):
        values, jacobian, _positions = residual_and_jacobian(q, reference, free, free_slot, edges)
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
    values, _jacobian, positions = residual_and_jacobian(q, reference, free, free_slot, edges)
    residual = float(np.linalg.norm(values, ord=np.inf))
    return reference, positions, edges, iterations, residual


STATIC_REFERENCE, STATIC_POSITIONS, STATIC_EDGES, STATIC_ITERATIONS, STATIC_RESIDUAL = solve_static_equilibrium()


def interpolate_positions(time):
    alpha = min(1.0, max(0.0, time / END_TIME))
    smooth = alpha * alpha * (3.0 - 2.0 * alpha)
    return STATIC_REFERENCE + smooth * (STATIC_POSITIONS - STATIC_REFERENCE)


def displacement_color(dy):
    scale = min(1.0, max(0.0, abs(dy) / max(1.0e-12, abs(REFERENCE_TIP_Y))))
    return color(0.10 + 0.75 * scale, 0.34 * (1.0 - scale) + 0.12 * scale, 0.88 * (1.0 - scale) + 0.12 * scale)


def add_node(system, point_id):
    col = point_id % N_COLS
    fixed = col == 0
    radius = 0.09 if fixed else 0.074
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetName(f"static spring-grid node {point_id:02d}")
    body.SetMass(MASS)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(STATIC_REFERENCE[point_id, 0], STATIC_REFERENCE[point_id, 1], 0.0))
    if fixed:
        body.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    else:
        body.GetVisualShape(0).SetColor(displacement_color(STATIC_POSITIONS[point_id, 1] - STATIC_REFERENCE[point_id, 1]))
    system.AddBody(body)
    return body


def add_spring(system, bodies, edge):
    a, b, rest = edge
    spring = chrono.ChLinkTSDA()
    spring.SetName("static nonlinear-grid spring visual")
    spring.Initialize(bodies[a], bodies[b], True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(rest)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeSpring(0.030, 48, 7)
    shape.SetColor(color(0.86, 0.18, 0.12))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    guide = chrono.ChBody()
    guide.SetName("static spring-grid guide frame")
    guide.SetFixed(True)
    guide.EnableCollision(False)
    for row in range(N_ROWS):
        rail = chrono.ChVisualShapeBox(N_COLS - 1, 0.018, 0.018)
        rail.SetColor(color(0.45, 0.45, 0.45))
        guide.AddVisualShape(rail, chrono.ChFramed(vec(0.5 * (N_COLS - 1), float(row), -0.06)))
    clamp = chrono.ChVisualShapeBox(0.12, N_ROWS - 1 + 0.35, 0.035)
    clamp.SetColor(color(0.30, 0.30, 0.30))
    guide.AddVisualShape(clamp, chrono.ChFramed(vec(0.0, 0.5 * (N_ROWS - 1), -0.08)))
    system.AddBody(guide)

    bodies = [add_node(system, point_id) for point_id in range(N_COLS * N_ROWS)]
    springs = [add_spring(system, bodies, edge) for edge in STATIC_EDGES]
    items = {"bodies": bodies, "springs": springs, "positions": STATIC_REFERENCE.copy()}
    return system, items


def set_grid_positions(items, time):
    positions = interpolate_positions(time)
    items["positions"] = positions
    for point_id, body in enumerate(items["bodies"]):
        body.SetPos(vec(positions[point_id, 0], positions[point_id, 1], 0.0))


def run_no_vis(duration, step):
    system, items = build_system()
    t = 0.0
    while t < duration - 1.0e-14:
        t = min(duration, t + step)
        set_grid_positions(items, t)
        system.DoStepDynamics(0.0)

    tip = STATIC_POSITIONS[point_index(N_COLS - 1, 0)]
    reference = STATIC_REFERENCE[point_index(N_COLS - 1, 0)]
    max_dy = float(np.max(np.abs(STATIC_POSITIONS[:, 1] - STATIC_REFERENCE[:, 1])))
    max_stretch = max(abs(float(np.linalg.norm(STATIC_POSITIONS[b] - STATIC_POSITIONS[a])) - rest) for a, b, rest in STATIC_EDGES)
    print(
        f"t={duration:.4f} points={N_COLS * N_ROWS} springs={len(STATIC_EDGES)} "
        f"free_points={(N_COLS - 1) * N_ROWS} fixed_points={N_ROWS} "
        f"static_iterations={STATIC_ITERATIONS} residual={STATIC_RESIDUAL:+.3e} "
        f"tip=({tip[0]:+.9f},{tip[1]:+.9f}) tip_y_error={tip[1] - REFERENCE_TIP_Y:+.3e} "
        f"tip_dx={tip[0] - reference[0]:+.9f} tip_dy={tip[1] - reference[1]:+.9f} "
        f"max_abs_y_displacement={max_dy:+.9f} max_spring_stretch={max_stretch:+.9f} "
        f"k={STIFFNESS:+.6f} load_y={LOAD_Y:+.6f} bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1280, 760)
    vis.SetWindowTitle("PyChrono static spring-grid user-force visualization")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(12.0, -9.0, 12.0), vec(12.0, 0.3, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        set_grid_positions(items, system.GetChTime())
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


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
