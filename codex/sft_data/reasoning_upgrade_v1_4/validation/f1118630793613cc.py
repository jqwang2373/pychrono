import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"


STEP = 0.001
REST_LENGTH = 1.5
SPRING_K = 50.0
DAMPING_C = 1.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


class MySpringForce(chrono.ForceFunctor):
    def __init__(self):
        super().__init__()

    def evaluate(self, time, rest_length, length, vel, link):
        return -SPRING_K * (length - rest_length) - DAMPING_C * vel


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed anchor bar")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)
    ground.AddVisualShape(chrono.ChVisualShapeSphere(0.1), chrono.ChFramed(vec(-1, 0, 0)))
    ground.AddVisualShape(chrono.ChVisualShapeSphere(0.1), chrono.ChFramed(vec(1, 0, 0)))

    body_1 = chrono.ChBody()
    body_1.SetName("linear coefficient mass")
    body_1.SetPos(vec(-1, -3, 0))
    body_1.SetMass(1)
    body_1.SetInertiaXX(vec(1, 1, 1))
    body_1.EnableCollision(False)
    box_1 = chrono.ChVisualShapeBox(1, 1, 1)
    box_1.SetColor(chrono.ChColor(0.6, 0, 0))
    body_1.AddVisualShape(box_1)
    system.AddBody(body_1)

    spring_1 = chrono.ChLinkTSDA()
    spring_1.Initialize(body_1, ground, True, vec(0, 0, 0), vec(-1, 0, 0))
    spring_1.SetRestLength(REST_LENGTH)
    spring_1.SetSpringCoefficient(SPRING_K)
    spring_1.SetDampingCoefficient(DAMPING_C)
    spring_1.AddVisualShape(chrono.ChVisualShapeSpring(0.05, 80, 15))
    system.AddLink(spring_1)

    body_2 = chrono.ChBody()
    body_2.SetName("functor force mass")
    body_2.SetPos(vec(1, -3, 0))
    body_2.SetMass(1)
    body_2.SetInertiaXX(vec(1, 1, 1))
    body_2.EnableCollision(False)
    box_2 = chrono.ChVisualShapeBox(1, 1, 1)
    box_2.SetColor(chrono.ChColor(0, 0, 0.6))
    body_2.AddVisualShape(box_2)
    system.AddBody(body_2)

    spring_2 = chrono.ChLinkTSDA()
    spring_2.Initialize(body_2, ground, True, vec(0, 0, 0), vec(1, 0, 0))
    spring_2.SetRestLength(REST_LENGTH)
    force_functor = MySpringForce()
    spring_2.RegisterForceFunctor(force_functor)
    spring_2.AddVisualShape(chrono.ChVisualShapeSpring(0.05, 80, 15))
    system.AddLink(spring_2)
    return system, {"body_1": body_1, "body_2": body_2, "spring_1": spring_1, "spring_2": spring_2, "force_functor": force_functor}


def run_no_vis(duration, step):
    system, items = build_system()
    max_force_delta = 0.0
    max_length_delta = 0.0
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_force_delta = max(max_force_delta, abs(items["spring_1"].GetForce() - items["spring_2"].GetForce()))
        max_length_delta = max(max_length_delta, abs(items["spring_1"].GetLength() - items["spring_2"].GetLength()))

    s1 = items["spring_1"]
    s2 = items["spring_2"]
    b1 = items["body_1"]
    b2 = items["body_2"]
    print(
        f"t={system.GetChTime():.4f} body1=({b1.GetPos().x:+.6f},{b1.GetPos().y:+.6f},{b1.GetPos().z:+.6f}) "
        f"body2=({b2.GetPos().x:+.6f},{b2.GetPos().y:+.6f},{b2.GetPos().z:+.6f}) "
        f"lengths=({s1.GetLength():+.6f},{s2.GetLength():+.6f}) velocities=({s1.GetVelocity():+.6f},{s2.GetVelocity():+.6f}) "
        f"forces=({s1.GetForce():+.6f},{s2.GetForce():+.6f}) force_delta={abs(s1.GetForce()-s2.GetForce()):+.6e} max_force_delta={max_force_delta:+.6e} "
        f"length_delta={abs(s1.GetLength()-s2.GetLength()):+.6e} max_length_delta={max_length_delta:+.6e} "
        f"law=F=-k*(L-L0)-c*v rest_length={REST_LENGTH:+.6f} k={SPRING_K:+.6f} c={DAMPING_C:+.6f} spring_visuals=2xChVisualShapeSpring"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 768)
    vis.SetWindowTitle("PyChrono ChLinkTSDA default vs force functor")
    vis.Initialize()
    vis.AddLogo(chrono.GetChronoDataFile("logo_pychrono_alpha.png"))
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 0, 6))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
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
