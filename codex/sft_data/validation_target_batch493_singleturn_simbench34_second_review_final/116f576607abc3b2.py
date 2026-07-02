import argparse
import pychrono.core as chrono

FORCE_X = 0.001
MASS = 10.0
X0 = -0.8
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    objects = {"system": system}

    body = chrono.ChBodyEasySphere(0.08, 1000.0, True, False)
    body.SetName("mass_point")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetPos(vec(X0, 0.0, 0.0))
    system.AddBody(body)

    rail = chrono.ChBodyEasyBox(2.0, 0.02, 0.02, 1000.0, True, False)
    rail.SetName("axis_marker")
    rail.SetFixed(True)
    rail.SetPos(vec(0.0, -0.12, 0.0))
    system.AddBody(rail)

    loads = chrono.ChLoadContainer()
    force = chrono.ChLoadBodyForce(body, vec(FORCE_X, 0.0, 0.0), False, vec(0.0, 0.0, 0.0), True)
    loads.Add(force)
    system.Add(loads)

    objects.update({"body": body, "rail": rail, "loads": loads, "force": force})
    return system, objects


def analytic_state(t):
    accel = FORCE_X / MASS
    return X0 + 0.5 * accel * t * t, accel * t, accel


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-12:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    expected_x, expected_vx, accel = analytic_state(system.GetChTime())
    pos = objects["body"].GetPos()
    vel = objects["body"].GetPosDt()
    print(
        f"api_sketch_only=True no_vis={args.no_vis} accel={accel:.6e} "
        f"x={pos.x:+.9f} vx={vel.x:+.9f} expected_x={expected_x:+.9f} "
        f"expected_vx={expected_vx:+.9f} x_error={pos.x - expected_x:+.3e} "
        f"vx_error={vel.x - expected_vx:+.3e}"
    )


if __name__ == "__main__":
    main()
