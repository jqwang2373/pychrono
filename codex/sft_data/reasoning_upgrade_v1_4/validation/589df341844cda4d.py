import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 5.0e-3
HINGE = chrono.ChVector3d(0.1, 0.5, 0.0)
GROUND_POS = chrono.ChVector3d(0.0, 0.0, -0.2)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def vector_norm(values):
    return math.sqrt(sum(float(values[i]) * float(values[i]) for i in range(values.Size())))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed revolute support body")
    ground.SetFixed(True)
    ground.SetPos(GROUND_POS)
    ground.EnableCollision(False)
    ground_shape = chrono.ChVisualShapeBox(0.4, 1.0, 0.2)
    ground_shape.SetColor(color(0.35, 0.35, 0.38))
    ground.AddVisualShape(ground_shape)
    hinge_marker = chrono.ChVisualShapeSphere(0.045)
    hinge_marker.SetColor(color(0.05, 0.05, 0.05))
    ground.AddVisualShape(hinge_marker, chrono.ChFramed(HINGE - GROUND_POS))
    system.AddBody(ground)

    swing = chrono.ChBody()
    swing.SetName("swinging body on simple revolute")
    swing.SetMass(1.0)
    swing.SetInertiaXX(vec(0.08, 0.08, 0.02))
    swing.SetFixed(False)
    swing.EnableCollision(False)
    swing_shape = chrono.ChVisualShapeBox(0.4, 1.0, 0.2)
    swing_shape.SetColor(color(0.82, 0.34, 0.12))
    swing.AddVisualShape(swing_shape)
    tip_marker = chrono.ChVisualShapeSphere(0.04)
    tip_marker.SetColor(color(0.08, 0.28, 0.85))
    swing.AddVisualShape(tip_marker, chrono.ChFramed(vec(0, -0.5, 0)))
    system.AddBody(swing)

    link = chrono.ChLinkRevolute()
    link.SetName("simple revolute hinge")
    link.Initialize(ground, swing, chrono.ChFramed(HINGE))
    system.AddLink(link)

    ground_hinge_local = HINGE - GROUND_POS
    swing_hinge_local = HINGE
    return system, {"ground": ground, "swing": swing, "link": link, "ground_hinge_local": ground_hinge_local, "swing_hinge_local": swing_hinge_local}


def hinge_error(items):
    p1 = items["ground"].TransformPointLocalToParent(items["ground_hinge_local"])
    p2 = items["swing"].TransformPointLocalToParent(items["swing_hinge_local"])
    return norm(p1 - p2)


def run_no_vis(duration, step):
    system, items = build_system()
    max_hinge_error = 0.0
    max_constraint_norm = 0.0
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_hinge_error = max(max_hinge_error, hinge_error(items))
        max_constraint_norm = max(max_constraint_norm, vector_norm(items["link"].GetConstraintViolation()))

    swing = items["swing"]
    print(
        f"t={system.GetChTime():.4f} hinge=({HINGE.x:+.6f},{HINGE.y:+.6f},{HINGE.z:+.6f}) "
        f"swing_pos=({swing.GetPos().x:+.6f},{swing.GetPos().y:+.6f},{swing.GetPos().z:+.6f}) "
        f"swing_speed={norm(swing.GetPosDt()):+.6f} hinge_error={hinge_error(items):+.3e} max_hinge_error={max_hinge_error:+.3e} "
        f"constraint_norm={vector_norm(items['link'].GetConstraintViolation()):+.3e} max_constraint_norm={max_constraint_norm:+.3e} "
        f"constraints={items['link'].GetNumConstraintsBilateral()} gravity_y=-9.81"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono simple revolute joint")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.8, 0.8, 1.4), vec(0.1, 0.2, -0.05))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "ChLinkRevolute keeps the hinge points coincident", HINGE + vec(0.08, 0.05, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
