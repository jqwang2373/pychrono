import argparse

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


SPRING_K = 100.0
SPRING_C = 5.0
REST_LENGTH = 1.9
STEP = 5.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBodyEasyBox(3, 2, 0.1, 10, True, False)
    ground.SetName("planar constraint ground")
    ground.SetFixed(True)
    ground.GetVisualShape(0).SetColor(color(0.48, 0.48, 0.50))
    system.Add(ground)

    body = chrono.ChBodyEasyBox(0.5, 0.5, 0.5, 10, True, False)
    body.SetName("planar sliding body")
    body.SetFixed(False)
    body.SetPos(vec(-1.25, -0.75, 0.1))
    body.SetAngVelLocal(vec(0.1, 0.1, 0.1))
    body.GetVisualShape(0).SetColor(color(0.90, 0.40, 0.10))
    system.Add(body)

    plane_plane = chrono.ChLinkLockPlanar()
    plane_plane.SetName("xy plane-plane constraint")
    plane_plane.Initialize(ground, body, chrono.ChFramed(vec(-1.25, -0.75, 0), chrono.QUNIT))
    system.AddLink(plane_plane)

    spring = chrono.ChLinkTSDA()
    spring.SetName("out-of-plane visual TSDA")
    spring.SetSpringCoefficient(SPRING_K)
    spring.SetDampingCoefficient(SPRING_C)
    spring.SetRestLength(REST_LENGTH)
    spring.Initialize(ground, body, True, vec(0, 0, 2), vec(0, 0, 0))
    spring.AddVisualShape(chrono.ChVisualShapeSpring(0.05, 80, 15))
    system.AddLink(spring)
    return system, ground, body, plane_plane, spring


def simulate(duration, step):
    system, ground, body, plane_plane, spring = build_system()
    max_abs_z = abs(body.GetPos().z - 0.1)
    max_speed = body.GetPosDt().Length()
    max_spring_force = abs(spring.GetForce())
    while system.GetChTime() < duration - 1.0e-12:
        max_abs_z = max(max_abs_z, abs(body.GetPos().z - 0.1))
        max_speed = max(max_speed, body.GetPosDt().Length())
        max_spring_force = max(max_spring_force, abs(spring.GetForce()))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    max_abs_z = max(max_abs_z, abs(body.GetPos().z - 0.1))
    max_speed = max(max_speed, body.GetPosDt().Length())
    max_spring_force = max(max_spring_force, abs(spring.GetForce()))
    return system, ground, body, plane_plane, spring, max_abs_z, max_speed, max_spring_force


def print_state(system, ground, body, plane_plane, spring, max_abs_z, max_speed, max_spring_force):
    pos = body.GetPos()
    vel = body.GetPosDt()
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) planar_z_error={pos.z - 0.1:+.3e} "
        f"max_abs_z_error={max_abs_z:.3e} spring_length={spring.GetLength():.8f} "
        f"spring_rate={spring.GetVelocity():+.8f} spring_force={spring.GetForce():+.8f} "
        f"max_spring_force={max_spring_force:+.8f} max_speed={max_speed:+.8f} "
        f"k={SPRING_K:.1f} c={SPRING_C:.1f} rest={REST_LENGTH:.3f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, ground, body, plane_plane, spring = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono planar constraint with TSDA")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(3, 0, 3), vec(0, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

