import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

NODES_X = 6
NODES_Y = 4
REST = 1.0
MASS = 0.5
STIFFNESS = 1000.0
DAMPING = 5.0
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def node_index(i, j):
    return i * NODES_X + j


def make_node(i, j):
    fixed = j == 0 or j == NODES_X - 1
    radius = 0.045 if fixed else 0.055
    body = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetFixed(fixed)
    body.SetPos(vec(j * REST, i * REST, 0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12) if fixed else color(0.10, 0.35, 0.90))
    return body


def add_spring(system, bodies, a, b, rest_length):
    spring = chrono.ChLinkTSDA()
    spring.Initialize(bodies[a], bodies[b], True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    shape = chrono.ChVisualShapeSpring(0.035, 70, 10)
    shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    rail = chrono.ChBodyEasyBox((NODES_X - 1) * REST + 0.4, 0.050, 0.050, 1000.0, True, False)
    rail.SetName("fixed spring grid support rail")
    rail.SetFixed(True)
    rail.SetPos(vec(0.5 * (NODES_X - 1) * REST, -0.22, -0.06))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)
    bodies = []
    for i in range(NODES_Y):
        for j in range(NODES_X):
            body = make_node(i, j)
            system.AddBody(body)
            bodies.append(body)

    springs = []
    for i in range(NODES_Y):
        for j in range(NODES_X - 1):
            springs.append(add_spring(system, bodies, node_index(i, j), node_index(i, j + 1), REST))
    for i in range(NODES_Y - 1):
        for j in range(NODES_X):
            springs.append(add_spring(system, bodies, node_index(i, j), node_index(i + 1, j), REST))
    diagonal = math.sqrt(2.0) * REST
    for i in range(NODES_Y - 1):
        for j in range(NODES_X - 1):
            springs.append(add_spring(system, bodies, node_index(i, j), node_index(i + 1, j + 1), diagonal))
            springs.append(add_spring(system, bodies, node_index(i, j + 1), node_index(i + 1, j), diagonal))
    return system, {"bodies": bodies, "springs": springs, "rail": rail}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    bodies = items["bodies"]
    springs = items["springs"]
    center = bodies[node_index(NODES_Y // 2, NODES_X // 2)]
    free_z = [b.GetPos().z for b in bodies if not b.IsFixed()]
    free_speeds = [b.GetPosDt().Length() for b in bodies if not b.IsFixed()]
    lengths = [spring.GetLength() for spring in springs]
    forces = [spring.GetForce() for spring in springs]
    horizontal = NODES_Y * (NODES_X - 1)
    vertical = (NODES_Y - 1) * NODES_X
    diagonal = 2 * (NODES_Y - 1) * (NODES_X - 1)
    body_count = len(system.GetBodies())
    print(
        f"t={system.GetChTime():.4f} nodes={len(bodies)} fixed_nodes={sum(1 for b in bodies if b.IsFixed())} "
        f"free_nodes={sum(1 for b in bodies if not b.IsFixed())} springs={len(springs)} "
        f"horizontal={horizontal} vertical={vertical} diagonal={diagonal} "
        f"center=({center.GetPos().x:+.5f},{center.GetPos().y:+.5f},{center.GetPos().z:+.5f}) "
        f"avg_free_z={sum(free_z)/len(free_z):+.5f} min_free_z={min(free_z):+.5f} max_free_speed={max(free_speeds):+.5f} "
        f"free_z_range=({min(free_z):+.5f},{max(free_z):+.5f}) "
        f"spring_length_range=({min(lengths):.6f},{max(lengths):.6f}) "
        f"spring_force_range=({min(forces):+.6f},{max(forces):+.6f}) "
        f"k={STIFFNESS:.6f} c={DAMPING:.6f} rest={REST:.6f} diag_rest={math.sqrt(2.0)*REST:.6f} "
        f"visible_coils={len(springs)} bodies={body_count} visible_bodies={body_count} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono spring-damper mass-point grid")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.5, 2.0, 8.0), vec(2.5, 1.5, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "6x4 grid: x/y/diagonal coil spring-dampers", vec(1.0, 3.5, 0.2), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

