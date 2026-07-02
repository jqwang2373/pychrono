import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3
GRAVITY = -9.81
MASS = 1.0
ROD_LENGTH = 2.0
GROUND_PIVOT = chrono.ChVector3d(0.0, 0.0, 1.0)
SECOND_JOINT_START = chrono.ChVector3d(2.0, 0.0, 1.0)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_rod(system, name, position, tint):
    body = chrono.ChBody()
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.2, 1.0, 1.0))
    body.SetPos(position)
    body.SetFixed(False)
    body.EnableCollision(False)
    rod = chrono.ChVisualShapeCylinder(0.20, ROD_LENGTH)
    rod.SetColor(tint)
    body.AddVisualShape(rod, chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed double pendulum support")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    bearing = chrono.ChVisualShapeCylinder(0.20, 0.40)
    bearing.SetColor(color(0.25, 0.25, 0.25))
    ground.AddVisualShape(bearing, chrono.ChFramed(GROUND_PIVOT))
    system.AddBody(ground)

    upper = make_rod(system, "red upper pendulum rod", vec(1, 0, 1), color(0.65, 0.04, 0.04))
    lower = make_rod(system, "blue lower pendulum rod", vec(3, 0, 1), color(0.04, 0.16, 0.70))

    ground_revolute = chrono.ChLinkLockRevolute()
    ground_revolute.SetName("ground-to-upper revolute")
    ground_revolute.Initialize(ground, upper, chrono.ChFramed(GROUND_PIVOT, chrono.QUNIT))
    system.AddLink(ground_revolute)

    inter_revolute = chrono.ChLinkLockRevolute()
    inter_revolute.SetName("upper-to-lower revolute")
    inter_revolute.Initialize(upper, lower, chrono.ChFramed(SECOND_JOINT_START, chrono.QUNIT))
    system.AddLink(inter_revolute)

    return system, {
        "ground": ground,
        "upper": upper,
        "lower": lower,
        "ground_revolute": ground_revolute,
        "inter_revolute": inter_revolute,
    }


def upper_root(upper):
    return upper.TransformPointLocalToParent(vec(-ROD_LENGTH / 2.0, 0, 0))


def upper_tip(upper):
    return upper.TransformPointLocalToParent(vec(ROD_LENGTH / 2.0, 0, 0))


def lower_root(lower):
    return lower.TransformPointLocalToParent(vec(-ROD_LENGTH / 2.0, 0, 0))


def angle_from(anchor, point):
    r = point - anchor
    return math.atan2(-r.y, r.x)


def energy_proxy(upper, lower):
    total = 0.0
    for body in (upper, lower):
        v = body.GetPosDt()
        speed2 = v.x * v.x + v.y * v.y + v.z * v.z
        total += 0.5 * MASS * speed2 + MASS * 9.81 * body.GetPos().y
    return total


def run_no_vis(duration, step):
    system, items = build_system()
    max_ground_error = 0.0
    max_inter_error = 0.0
    min_lower_y = items["lower"].GetPos().y
    initial_energy = energy_proxy(items["upper"], items["lower"])
    while system.GetChTime() < duration - 1e-14:
        max_ground_error = max(max_ground_error, norm(upper_root(items["upper"]) - GROUND_PIVOT))
        max_inter_error = max(max_inter_error, norm(upper_tip(items["upper"]) - lower_root(items["lower"])))
        min_lower_y = min(min_lower_y, items["lower"].GetPos().y)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    upper = items["upper"]
    lower = items["lower"]
    ground_error = norm(upper_root(upper) - GROUND_PIVOT)
    inter_error = norm(upper_tip(upper) - lower_root(lower))
    max_ground_error = max(max_ground_error, ground_error)
    max_inter_error = max(max_inter_error, inter_error)
    joint = upper_tip(upper)
    angle1 = angle_from(GROUND_PIVOT, upper.GetPos())
    angle2 = angle_from(joint, lower.GetPos())
    energy = energy_proxy(upper, lower)
    print(
        f"t={system.GetChTime():.4f} angle1={angle1:+.6f} angle2={angle2:+.6f} "
        f"upper_pos=({upper.GetPos().x:+.6f},{upper.GetPos().y:+.6f}) "
        f"lower_pos=({lower.GetPos().x:+.6f},{lower.GetPos().y:+.6f}) "
        f"omega=({upper.GetAngVelParent().z:+.6f},{lower.GetAngVelParent().z:+.6f}) "
        f"joint_errors=({ground_error:+.3e},{inter_error:+.3e}) "
        f"max_joint_errors=({max_ground_error:+.3e},{max_inter_error:+.3e}) "
        f"min_lower_y={min_lower_y:+.6f} energy_proxy={energy:+.6f} energy_drift={energy - initial_energy:+.3e}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono double revolute pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 3.2, 7.0), vec(1.5, -0.2, 1.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawAllLinkframes(vis, 0.8)
        chronoirr.drawLabel3D(vis, "ground joint", GROUND_PIVOT + vec(0.08, 0.25, 0), color(0.05, 0.05, 0.05))
        chronoirr.drawLabel3D(vis, "inter-rod joint", upper_tip(items["upper"]) + vec(0.08, 0.25, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

