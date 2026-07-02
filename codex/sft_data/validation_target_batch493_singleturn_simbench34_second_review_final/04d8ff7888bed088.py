import argparse
import math

import pychrono.core as chrono

NODES_X = 6
NODES_Y = 4
REST = 1.0
MASS = 0.5
STIFFNESS = 1000.0
DAMPING = 5.0
DEFAULT_STEP = 1.0e-3
DIAGNOSTICS = [
    "nodes",
    "fixed_nodes",
    "free_nodes",
    "springs",
    "center",
    "free_z_range",
    "spring_length_range",
    "spring_force_range",
]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def node_index(i, j):
    return i * NODES_X + j


def make_node(i, j):
    fixed = j == 0 or j == NODES_X - 1
    body = chrono.ChBodyEasySphere(0.045 if fixed else 0.055, 1000.0, True, False)
    body.SetName(f"node_{i}_{j}_{'fixed' if fixed else 'free'}")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetFixed(fixed)
    body.SetPos(vec(j * REST, i * REST, 0.0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12) if fixed else color(0.10, 0.35, 0.90))
    return body


def add_spring(system, bodies, a, b, rest_length, family):
    spring = chrono.ChLinkTSDA()
    spring.SetName(f"{family}_{a}_{b}")
    spring.Initialize(bodies[a], bodies[b], True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 70, 10)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)
    return spring


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, -9.81))
    bodies = []
    for i in range(NODES_Y):
        for j in range(NODES_X):
            body = make_node(i, j)
            system.AddBody(body)
            bodies.append(body)

    springs = []
    for i in range(NODES_Y):
        for j in range(NODES_X - 1):
            springs.append(add_spring(system, bodies, node_index(i, j), node_index(i, j + 1), REST, "horizontal"))
    for i in range(NODES_Y - 1):
        for j in range(NODES_X):
            springs.append(add_spring(system, bodies, node_index(i, j), node_index(i + 1, j), REST, "vertical"))
    diagonal_rest = math.sqrt(2.0) * REST
    for i in range(NODES_Y - 1):
        for j in range(NODES_X - 1):
            springs.append(add_spring(system, bodies, node_index(i, j), node_index(i + 1, j + 1), diagonal_rest, "diagonal_down_right"))
            springs.append(add_spring(system, bodies, node_index(i, j + 1), node_index(i + 1, j), diagonal_rest, "diagonal_down_left"))
    return system, {"bodies": bodies, "springs": springs}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    bodies = objects["bodies"]
    springs = objects["springs"]
    center = bodies[node_index(NODES_Y // 2, NODES_X // 2)]
    free_z = [body.GetPos().z for body in bodies if not body.IsFixed()]
    lengths = [spring.GetLength() for spring in springs]
    forces = [spring.GetForce() for spring in springs]
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"nodes={len(bodies)} fixed_nodes={sum(1 for b in bodies if b.IsFixed())} "
        f"free_nodes={sum(1 for b in bodies if not b.IsFixed())} springs={len(springs)} "
        f"center=({center.GetPos().x:+.5f},{center.GetPos().y:+.5f},{center.GetPos().z:+.5f}) "
        f"free_z_range=({min(free_z):+.5f},{max(free_z):+.5f}) "
        f"spring_length_range=({min(lengths):.6f},{max(lengths):.6f}) "
        f"spring_force_range=({min(forces):+.6f},{max(forces):+.6f})"
    )


if __name__ == "__main__":
    main()
