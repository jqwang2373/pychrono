import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"


STEP = 0.005
REST_LENGTH = 1.9
SPRING_K = 100.0
DAMPING_C = 5.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def dyn_norm(v):
    if hasattr(v, "Size"):
        return math.sqrt(sum(v.GetItem(i) * v.GetItem(i) for i in range(v.Size())))
    return norm(v)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBodyEasyBox(3.0, 2.0, 0.1, 10.0, True, False)
    ground.SetName("fixed plane reference")
    ground.SetFixed(True)
    system.Add(ground)

    body = chrono.ChBodyEasyBox(0.5, 0.5, 0.5, 10.0, True, False)
    body.SetName("planar sliding body")
    body.SetPos(vec(-1.25, -0.75, 0.1))
    body.SetAngVelLocal(vec(0.1, 0.1, 0.1))
    body.GetVisualShape(0).SetColor(chrono.ChColor(0.9, 0.4, 0.1))
    system.Add(body)

    plane_plane = chrono.ChLinkLockPlanar()
    plane_plane.Initialize(ground, body, chrono.ChFramed(vec(-1.25, -0.75, 0), chrono.QUNIT))
    system.AddLink(plane_plane)

    spring = chrono.ChLinkTSDA()
    spring.Initialize(ground, body, True, vec(0, 0, 2), vec(0, 0, 0))
    spring.SetRestLength(REST_LENGTH)
    spring.SetSpringCoefficient(SPRING_K)
    spring.SetDampingCoefficient(DAMPING_C)
    spring.AddVisualShape(chrono.ChVisualShapeSpring(0.05, 80, 15))
    system.AddLink(spring)
    return system, {"ground": ground, "body": body, "planar": plane_plane, "spring": spring}


def run_no_vis(duration, step):
    system, items = build_system()
    max_abs_z = abs(items["body"].GetPos().z)
    max_plane_violation = 0.0
    max_spring_force = 0.0
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        body = items["body"]
        max_abs_z = max(max_abs_z, abs(body.GetPos().z))
        max_plane_violation = max(max_plane_violation, dyn_norm(items["planar"].GetConstraintViolation()))
        max_spring_force = max(max_spring_force, abs(items["spring"].GetForce()))

    body = items["body"]
    spring = items["spring"]
    planar_norm = dyn_norm(items["planar"].GetConstraintViolation())
    print(
        f"t={system.GetChTime():.4f} body_pos=({body.GetPos().x:+.6f},{body.GetPos().y:+.6f},{body.GetPos().z:+.6f}) "
        f"body_speed={norm(body.GetPosDt()):+.6f} planar_constraints={items['planar'].GetNumConstraintsBilateral()} "
        f"planar_violation={planar_norm:+.3e} max_planar_violation={max_plane_violation:+.3e} max_abs_z={max_abs_z:+.6f} "
        f"spring_length={spring.GetLength():+.6f} spring_velocity={spring.GetVelocity():+.6f} spring_force={spring.GetForce():+.6f} "
        f"max_spring_force={max_spring_force:+.6f} rest_length={REST_LENGTH:+.6f} k={SPRING_K:+.6f} c={DAMPING_C:+.6f} spring_visual=ChVisualShapeSpring"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 768)
    vis.SetWindowTitle("PyChrono planar joint with coil spring")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(3, 0, 3))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawAllCOGs(vis, 2)
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
