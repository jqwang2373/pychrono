import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 5.0e-3
SPRING_K = 100.0
SPRING_C = 5.0
REST_LENGTH = 1.9
GROUND_ANCHOR = chrono.ChVector3d(0.0, 0.0, 2.0)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBodyEasyBox(3.0, 2.0, 0.10, 10.0, True, False)
    ground.SetName("fixed planar guide plate")
    ground.SetFixed(True)
    ground.SetPos(vec(0, 0, 0))
    ground.GetVisualShape(0).SetColor(color(0.42, 0.42, 0.42))
    system.Add(ground)

    body = chrono.ChBodyEasyBox(0.5, 0.5, 0.5, 10.0, True, False)
    body.SetName("orange body constrained to the xy plane")
    body.SetPos(vec(-1.25, -0.75, 0.10))
    body.SetAngVelLocal(vec(0.1, 0.1, 0.1))
    body.GetVisualShape(0).SetColor(color(0.90, 0.40, 0.10))
    system.Add(body)

    plane_plane = chrono.ChLinkLockPlanar()
    plane_plane.SetName("xy planar constraint")
    plane_plane.Initialize(ground, body, chrono.ChFramed(vec(-1.25, -0.75, 0), chrono.QUNIT))
    system.AddLink(plane_plane)

    spring = chrono.ChLinkTSDA()
    spring.SetName("out-of-plane reference spring")
    spring.SetSpringCoefficient(SPRING_K)
    spring.SetDampingCoefficient(SPRING_C)
    spring.Initialize(ground, body, True, GROUND_ANCHOR, vec(0, 0, 0))
    spring.SetRestLength(REST_LENGTH)
    spring_visual = chrono.ChVisualShapeSpring(0.05, 80, 15)
    spring_visual.SetColor(color(0.12, 0.30, 0.82))
    spring.AddVisualShape(spring_visual)
    system.AddLink(spring)

    anchor_marker = chrono.ChVisualShapeSphere(0.08)
    anchor_marker.SetColor(color(0.08, 0.08, 0.08))
    ground.AddVisualShape(anchor_marker, chrono.ChFramed(GROUND_ANCHOR))

    return system, {
        "ground": ground,
        "body": body,
        "plane_plane": plane_plane,
        "spring": spring,
    }


def xy_speed(body):
    v = body.GetPosDt()
    return math.sqrt(v.x * v.x + v.y * v.y)


def run_no_vis(duration, step):
    system, items = build_system()
    max_plane_error = 0.0
    max_spring_force = 0.0
    while system.GetChTime() < duration - 1e-14:
        body = items["body"]
        max_plane_error = max(max_plane_error, abs(body.GetPos().z - 0.10))
        max_spring_force = max(max_spring_force, abs(items["spring"].GetForce()))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    body = items["body"]
    spring = items["spring"]
    max_plane_error = max(max_plane_error, abs(body.GetPos().z - 0.10))
    max_spring_force = max(max_spring_force, abs(spring.GetForce()))
    print(
        f"t={system.GetChTime():.4f} pos=({body.GetPos().x:+.6f},{body.GetPos().y:+.6f},{body.GetPos().z:+.6f}) "
        f"xy_speed={xy_speed(body):+.6f} omega=({body.GetAngVelLocal().x:+.6f},{body.GetAngVelLocal().y:+.6f},{body.GetAngVelLocal().z:+.6f}) "
        f"spring_length={spring.GetLength():+.6f} spring_force={spring.GetForce():+.6f} "
        f"max_plane_error={max_plane_error:+.3e} max_spring_force={max_spring_force:+.6f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono planar constraint with TSDA spring")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(3.0, 0.0, 3.0), vec(0, 0, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawAllCOGs(vis, 1.5)
        chronoirr.drawLabel3D(vis, "planar body", items["body"].GetPos() + vec(0.15, 0.15, 0.35), color(0.08, 0.08, 0.08))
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

