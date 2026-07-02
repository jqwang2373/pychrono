import argparse

import pychrono.core as chrono

RECORD_VARIANT = "precise"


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
    body.SetName("tiny-force mass point")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetPos(vec(X0, 0.0, 0.0))
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(0.1, 0.35, 0.9))
    system.AddBody(body)

    load = chrono.ChForce()
    load.SetF_x(chrono.ChFunctionConst(FORCE_X))
    body.AddForce(load)

    axis = chrono.ChBodyEasyBox(2.0, 0.02, 0.02, 1000.0, True, False)
    axis.SetName("x-axis visual rail")
    axis.SetFixed(True)
    axis.EnableCollision(False)
    axis.SetPos(vec(0.0, -0.12, 0.0))
    axis.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(axis)

    return system, {"body": body, "load": load}


def exact_state(time):
    acceleration = FORCE_X / MASS
    return X0 + 0.5 * acceleration * time * time, acceleration * time, acceleration


def run_no_vis(duration, step):
    system, items = build_system()
    max_x_error = 0.0
    max_vx_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        x_exact, vx_exact, _acceleration = exact_state(system.GetChTime())
        max_x_error = max(max_x_error, abs(items["body"].GetPos().x - x_exact))
        max_vx_error = max(max_vx_error, abs(items["body"].GetPosDt().x - vx_exact))

    body = items["body"]
    x_exact, vx_exact, acceleration = exact_state(system.GetChTime())
    print(
        f"t={system.GetChTime():.4f} x={body.GetPos().x:+.10f} vx={body.GetPosDt().x:+.10f} "
        f"exact_x={x_exact:+.10f} exact_vx={vx_exact:+.10f} "
        f"x_error={body.GetPos().x-x_exact:+.3e} vx_error={body.GetPosDt().x-vx_exact:+.3e} "
        f"max_x_error={max_x_error:+.3e} max_vx_error={max_vx_error:+.3e} "
        f"force_x={FORCE_X:+.8f} mass={MASS:+.6f} acceleration={acceleration:+.10f} "
        f"bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono tiny force mass point")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, 1.2, 2.4), vec(0.0, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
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
