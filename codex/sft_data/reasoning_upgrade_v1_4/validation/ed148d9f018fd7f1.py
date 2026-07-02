import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

NODE_COUNT = 34
ROPE_LENGTH = 44.0
JUMPER_HEIGHT = 1.8
JUMPER_MASS = 90.0
ROPE_MASS = 18.0
SPRING_K = 1800.0
SPRING_D = 85.0
STEP = 2.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add_bridge(system):
    bridge = chrono.ChBodyEasyBox(28.0, 3.0, 16.0, 1000.0, True, False)
    bridge.SetName("bridge deck")
    bridge.SetFixed(True)
    bridge.EnableCollision(False)
    bridge.SetPos(vec(-2.0, 1.4, 0.0))
    bridge.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    bridge.GetVisualShape(0).SetOpacity(0.65)
    system.AddBody(bridge)

    tower = chrono.ChBodyEasyBox(3.0, 80.0, 3.0, 1000.0, True, False)
    tower.SetName("bridge tower")
    tower.SetFixed(True)
    tower.EnableCollision(False)
    tower.SetPos(vec(-14.0, -42.0, 0.0))
    tower.GetVisualShape(0).SetColor(color(0.58, 0.58, 0.58))
    tower.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(tower)

    anchor = chrono.ChBodyEasySphere(0.35, 1000.0, True, False)
    anchor.SetName("bungee fixed anchor")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(vec(-2.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)
    return anchor


def add_jumper_visuals(jumper):
    torso = chrono.ChVisualShapeBox(0.45, 0.95, 0.35)
    torso.SetColor(color(0.10, 0.28, 0.85))
    jumper.AddVisualShape(torso, chrono.ChFramed(vec(0.0, 0.15, 0.0)))
    legs = chrono.ChVisualShapeBox(0.30, 0.78, 0.28)
    legs.SetColor(color(0.14, 0.14, 0.14))
    jumper.AddVisualShape(legs, chrono.ChFramed(vec(0.0, -0.62, 0.0)))
    head = chrono.ChVisualShapeSphere(0.16)
    head.SetColor(color(0.95, 0.58, 0.20))
    jumper.AddVisualShape(head, chrono.ChFramed(vec(0.0, 0.82, 0.0)))


def make_jumper():
    jumper = chrono.ChBody()
    jumper.SetName("bungee jumper rigid body")
    jumper.SetMass(JUMPER_MASS)
    jumper.SetInertiaXX(vec(18.0, 4.0, 18.0))
    jumper.SetPos(vec(0.0, 0.5 * JUMPER_HEIGHT, 0.0))
    jumper.SetPosDt(vec(0.25, 0.0, 0.0))
    jumper.SetAngVelParent(vec(0.0, 0.0, -0.2 * math.pi))
    jumper.EnableCollision(False)
    add_jumper_visuals(jumper)
    return jumper


def make_node(index, position, fixed=False):
    node = chrono.ChBodyEasySphere(0.07 if fixed else 0.055, 1000.0, True, False)
    node.SetName(f"bungee rope node {index:02d}")
    node.SetMass(max(ROPE_MASS / NODE_COUNT, 0.1))
    node.SetInertiaXX(vec(0.01, 0.01, 0.01))
    node.SetPos(position)
    node.SetFixed(fixed)
    node.EnableCollision(False)
    node.GetVisualShape(0).SetColor(color(0.85, 0.18, 0.12) if not fixed else color(0.08, 0.08, 0.08))
    return node


def distance(body_a, body_b):
    return (body_a.GetPos() - body_b.GetPos()).Length()


def add_rope_spring(system, body_a, body_b, rest_length):
    spring = chrono.ChLinkTSDA()
    spring.SetName("bungee rope coil segment")
    spring.Initialize(body_a, body_b, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(SPRING_K)
    spring.SetDampingCoefficient(SPRING_D)
    spring_shape = chrono.ChVisualShapeSpring(0.14, 70, 8)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)
    return spring


def build_system(node_count=NODE_COUNT):
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    anchor = add_bridge(system)
    jumper = make_jumper()
    system.AddBody(jumper)

    nodes = [anchor]
    start = vec(-2.0, 0.0, 0.0)
    end = vec(0.0, -0.5 * JUMPER_HEIGHT, 0.0)
    for i in range(1, node_count):
        s = i / node_count
        x = (1.0 - s) * start.x + s * end.x + 0.7 * math.sin(math.pi * s)
        y = (1.0 - s) * start.y + s * end.y - ROPE_LENGTH * 0.10 * math.sin(math.pi * s)
        node = make_node(i, vec(x, y, 0.0))
        system.AddBody(node)
        nodes.append(node)

    springs = []
    for body_a, body_b in zip(nodes[:-1], nodes[1:]):
        springs.append(add_rope_spring(system, body_a, body_b, 0.92 * distance(body_a, body_b)))
    springs.append(add_rope_spring(system, nodes[-1], jumper, 0.92 * distance(nodes[-1], jumper)))
    return system, {"anchor": anchor, "jumper": jumper, "nodes": nodes, "springs": springs, "node_count": node_count}


def run_no_vis(duration, step, node_count):
    system, items = build_system(node_count)
    max_stretch = -1.0e20
    max_force = 0.0
    min_jumper_y = items["jumper"].GetPos().y
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        min_jumper_y = min(min_jumper_y, items["jumper"].GetPos().y)
        for spring in items["springs"]:
            stretch = spring.GetLength() - spring.GetRestLength()
            max_stretch = max(max_stretch, stretch)
            max_force = max(max_force, abs(spring.GetForce()))

    jumper = items["jumper"]
    pos = jumper.GetPos()
    vel = jumper.GetPosDt()
    first = items["springs"][0]
    last = items["springs"][-1]
    print(
        f"t={system.GetChTime():.4f} jumper=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"jumper_vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) min_jumper_y={min_jumper_y:+.8f} "
        f"first_length={first.GetLength():+.8f} last_length={last.GetLength():+.8f} "
        f"max_rope_stretch={max_stretch:+.8f} max_rope_force={max_force:+.6f} "
        f"rope_nodes={len(items['nodes'])} springs={len(items['springs'])} jumper_mass={JUMPER_MASS:+.6f} "
        f"k={SPRING_K:+.6f} c={SPRING_D:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} spring_visuals={len(items['springs'])} jumper_visuals=3 "
        f"all_created_bodies_visible=True"
    )


def run_visual(duration, step, node_count):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system(node_count)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono mass-spring bungee jumper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(9.0, 4.0, 28.0), vec(-1.0, -8.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=5.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--nodes", type=int, default=NODE_COUNT)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.nodes)
    else:
        run_visual(args.duration, args.step, args.nodes)


if __name__ == "__main__":
    main()
