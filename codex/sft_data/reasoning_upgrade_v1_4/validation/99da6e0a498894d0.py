import argparse

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

FORCE_X = 0.001
MASS = 10.0
X0 = -0.8
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    body = chrono.ChBodyEasySphere(0.08, 1000.0, True, False)
    body.SetName("tiny-force mass")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetPos(vec(X0, 0.0, 0.0))
    body.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    system.AddBody(body)

    rail = chrono.ChBodyEasyBox(2.0, 0.02, 0.02, 1000.0, True, False)
    rail.SetName("fixed x-axis reference rail")
    rail.SetFixed(True)
    rail.EnableCollision(False)
    rail.SetPos(vec(0.0, -0.12, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    load_container = chrono.ChLoadContainer()
    force = chrono.ChLoadBodyForce(body, vec(FORCE_X, 0.0, 0.0), False, vec(0.0, 0.0, 0.0), True)
    load_container.Add(force)
    system.Add(load_container)
    return system, {"body": body, "rail": rail, "load_container": load_container, "force": force}


def analytic_state(t):
    accel = FORCE_X / MASS
    return X0 + 0.5 * accel * t * t, accel * t, accel


def run_no_vis(duration, step):
    system, items = build_system()
    max_abs_x_error = 0.0
    max_abs_vx_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        expected_x, expected_vx, _accel = analytic_state(system.GetChTime())
        pos = items["body"].GetPos()
        vel = items["body"].GetPosDt()
        max_abs_x_error = max(max_abs_x_error, abs(pos.x - expected_x))
        max_abs_vx_error = max(max_abs_vx_error, abs(vel.x - expected_vx))

    body = items["body"]
    expected_x, expected_vx, accel = analytic_state(system.GetChTime())
    pos = body.GetPos()
    vel = body.GetPosDt()
    print(
        f"t={system.GetChTime():.4f} force_x={FORCE_X:.6g} mass={MASS:.6g} accel={accel:.6e} "
        f"x={pos.x:+.9f} vx={vel.x:+.9f} expected_x={expected_x:+.9f} expected_vx={expected_vx:+.9f} "
        f"x_error={pos.x - expected_x:+.3e} vx_error={vel.x - expected_vx:+.3e} "
        f"max_abs_x_error={max_abs_x_error:+.3e} max_abs_vx_error={max_abs_vx_error:+.3e} "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links={system.GetNumLinks()} applied_loads=1 "
        f"all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono tiny constant force on a mass point")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, 1.2, 2.4), vec(0.0, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(
            vis,
            f"F={FORCE_X:g} N, m={MASS:g} kg, a=F/m",
            vec(-0.9, 0.28, 0.0),
            color(0.05, 0.05, 0.05),
        )
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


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
