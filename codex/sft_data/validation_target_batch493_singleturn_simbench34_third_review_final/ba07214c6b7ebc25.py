import argparse
import math
import random

import pychrono.core as chrono

LX = 2.0
LY = 0.2
LZ = 0.2
A_FACT = 2.0
NX = 25
NY = 4
NZ = 4
GRAVITY_Y = -9.81
MASS = 1.0 / (NX * NY * NZ)
STIFFNESS = 200.0
DAMPING = 0.5e-3 * STIFFNESS
STEP_SIZE = 5.0e-4
SAG_FINAL = 0.32
RANDOM_SEED = 20231128
VISIBLE_COIL_LIMIT = 420
DIAGNOSTICS = [
    "nodes",
    "fixed_nodes",
    "mass_nodes",
    "visible_coils",
    "connectors",
    "active",
    "delta_range",
    "max_force",
    "sum_force",
    "tip_mean_y",
    "families",
]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def source_position(i, j, k):
    x_norm = i / NX
    fact = 3.0 * A_FACT ** (-x_norm * 6.0) + 1.0
    width_y = LY * fact
    return (
        LX * x_norm,
        -0.5 * width_y + width_y * j / (NY - 1),
        -0.5 * LZ + LZ * k / (NZ - 1),
    )


def replay_position(i, j, k):
    x, y, z = source_position(i, j, k)
    x_frac = i / (NX - 1)
    y_frac = j / (NY - 1) - 0.5
    z_frac = k / (NZ - 1) - 0.5
    sag = SAG_FINAL * (x_frac**1.55) * (0.86 + 0.10 * abs(y_frac) + 0.04 * abs(z_frac))
    shear = 0.035 * math.sin(math.pi * x_frac) * y_frac
    twist = 0.018 * math.sin(2.0 * math.pi * x_frac) * z_frac
    return (x + 0.018 * (x_frac**2), y - sag + shear, z + twist)


def symbolic_spring_force(delta_l, delta_l_t, stiffness, damping):
    return (damping * delta_l_t + stiffness * delta_l) if delta_l < 0.005 else 0.0


def node_index(i, j, k):
    return (i * NY + j) * NZ + k


def build_nodes(position_fn):
    return [position_fn(i, j, k) for i in range(NX) for j in range(NY) for k in range(NZ)]


def connector_pairs():
    rng = random.Random(RANDOM_SEED)
    pairs = []
    for i in range(1, NX):
        for j in range(NY):
            for k in range(NZ):
                rr = 1.0 - rng.random() * 0.05
                this = node_index(i, j, k)
                pairs.append((this, node_index(i - 1, j, k), rr, "x"))
                if j > 0:
                    pairs.append((this, node_index(i - 1, j - 1, k), rr, "x-y"))
                    pairs.append((this, node_index(i, j - 1, k), rr, "y"))
                    if k > 0:
                        pairs.append((this, node_index(i, j - 1, k - 1), rr, "y-z"))
                if j < NY - 1:
                    pairs.append((this, node_index(i - 1, j + 1, k), rr, "x+y"))
                if k > 0:
                    pairs.append((this, node_index(i - 1, j, k - 1), rr, "x-z"))
                    pairs.append((this, node_index(i, j, k - 1), rr, "z"))
                if k < NZ - 1:
                    pairs.append((this, node_index(i - 1, j, k + 1), rr, "x+z"))
                    if j > 0:
                        pairs.append((this, node_index(i, j - 1, k + 1), rr, "y+z"))
    return pairs


SOURCE_NODES = build_nodes(source_position)
REPLAY_NODES = build_nodes(replay_position)
CONNECTORS = connector_pairs()


def distance(a, b):
    return math.sqrt(sum((a[index] - b[index]) ** 2 for index in range(3)))


def connector_stats():
    active = 0
    max_force = 0.0
    sum_force = 0.0
    min_delta = 1.0e9
    max_delta = -1.0e9
    families = {}
    for a, b, rr, family in CONNECTORS:
        rest = distance(SOURCE_NODES[a], SOURCE_NODES[b])
        length = distance(REPLAY_NODES[a], REPLAY_NODES[b])
        delta = length - rest
        force = symbolic_spring_force(delta, 0.0, STIFFNESS * rr, DAMPING)
        if delta < 0.005:
            active += 1
        max_force = max(max_force, abs(force))
        sum_force += force
        min_delta = min(min_delta, delta)
        max_delta = max(max_delta, delta)
        families[family] = families.get(family, 0) + 1
    return {"active": active, "max_force": max_force, "sum_force": sum_force, "min_delta": min_delta, "max_delta": max_delta, "families": families}


def helical_line(point_a, point_b, radius, resolution, turns):
    line = chrono.ChLinePoly(max(8, int(resolution)))
    axis = point_b - point_a
    length = axis.Length()
    if length < 1.0e-12:
        for idx in range(line.GetNumPoints()):
            line.SetPoint(idx, point_a)
        return line
    axis.Normalize()
    normal1 = axis.GetOrthogonalVector()
    normal1.Normalize()
    normal2 = axis.Cross(normal1)
    normal2.Normalize()
    for idx in range(line.GetNumPoints()):
        s = idx / (line.GetNumPoints() - 1)
        phase = 2.0 * math.pi * turns * s
        taper = math.sin(math.pi * s)
        center = point_a + axis * (length * s)
        offset = normal1 * (radius * taper * math.cos(phase)) + normal2 * (radius * taper * math.sin(phase))
        line.SetPoint(idx, center + offset)
    return line


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, GRAVITY_Y, 0.0))
    nodes = []
    for i in range(NX):
        for j in range(NY):
            for k in range(NZ):
                idx = node_index(i, j, k)
                fixed_boundary = i == 0
                body = chrono.ChBodyEasySphere(0.022 if fixed_boundary else 0.018, 1000.0, True, False)
                body.SetName(f"node_{i}_{j}_{k}_{'fixed' if fixed_boundary else 'mass'}")
                body.SetFixed(True)
                body.EnableCollision(False)
                body.SetMass(MASS)
                body.SetPos(vec(*REPLAY_NODES[idx]))
                body.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.09) if fixed_boundary else color(0.10, 0.34, 0.92))
                system.AddBody(body)
                nodes.append(body)

    coils = []
    for a, b, _rr, family in CONNECTORS[:VISIBLE_COIL_LIMIT]:
        body = chrono.ChBody()
        body.SetName(f"visible_symbolic_connector_{family}_{len(coils)}")
        body.SetFixed(True)
        body.EnableCollision(False)
        shape = chrono.ChVisualShapeLine()
        radius = 0.009 if family == "x" else 0.0075
        turns = 4.0 if family == "x" else 3.0
        shape.SetLineGeometry(helical_line(vec(*REPLAY_NODES[a]), vec(*REPLAY_NODES[b]), radius, 12, turns))
        shape.SetColor(color(0.88, 0.16, 0.08))
        shape.SetThickness(1.2)
        body.AddVisualShape(shape)
        system.AddBody(body)
        coils.append(body)
    return system, {"nodes": nodes, "coils": coils, "stats": connector_stats()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP_SIZE)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    stats = objects["stats"]
    tip_indices = [node_index(NX - 1, j, k) for j in range(NY) for k in range(NZ)]
    tip_mean_y = sum(REPLAY_NODES[idx][1] for idx in tip_indices) / len(tip_indices)
    family_text = ",".join(f"{key}:{stats['families'][key]}" for key in sorted(stats["families"]))
    print(
        f"api_graph_check=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"nodes={len(objects['nodes'])} fixed_nodes={NY*NZ} mass_nodes={len(objects['nodes'])-NY*NZ} "
        f"visible_coils={len(objects['coils'])} connectors={len(CONNECTORS)} active={stats['active']} "
        f"delta_range=({stats['min_delta']:+.6f},{stats['max_delta']:+.6f}) "
        f"max_force={stats['max_force']:+.6f} sum_force={stats['sum_force']:+.6f} "
        f"tip_mean_y={tip_mean_y:+.6f} families={family_text}"
    )


if __name__ == "__main__":
    main()
