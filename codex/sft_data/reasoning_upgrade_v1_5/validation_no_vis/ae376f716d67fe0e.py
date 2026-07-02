import argparse

import pychrono.core as chrono

RECORD_VARIANT = "precise"


RADIUS = 0.5
DENSITY = 1000.0
ROW_COUNT = 10
INITIAL_ANGSPEED = 10.0
STEP = 5.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material(rolling=0.0, spinning=0.0):
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(0.4)
    mat.SetRollingFriction(float(rolling))
    mat.SetSpinningFriction(float(spinning))
    return mat


def add_container(system):
    body = chrono.ChBody()
    body.SetName("rolling and spinning friction bin")
    body.SetPos(vec(0, -1, 0))
    body.SetFixed(True)
    body.EnableCollision(True)
    mat = make_material(1.0, 1.0)
    shapes = (
        (chrono.ChCollisionShapeBox(mat, 20, 1, 20), vec(0, 0, 0), chrono.ChVisualShapeBox(20, 1, 20)),
        (chrono.ChCollisionShapeBox(mat, 1, 2, 20.99), vec(-10, 1, 0), chrono.ChVisualShapeBox(1, 2, 20.99)),
        (chrono.ChCollisionShapeBox(mat, 1, 2, 20.99), vec(10, 1, 0), chrono.ChVisualShapeBox(1, 2, 20.99)),
        (chrono.ChCollisionShapeBox(mat, 20.99, 2, 1), vec(0, 1, -10), chrono.ChVisualShapeBox(20.99, 2, 1)),
        (chrono.ChCollisionShapeBox(mat, 20.99, 2, 1), vec(0, 1, 10), chrono.ChVisualShapeBox(20.99, 2, 1)),
    )
    for collision, pos, visual in shapes:
        body.AddCollisionShape(collision, chrono.ChFramed(pos, chrono.QUNIT))
        visual.SetColor(color(0.18, 0.34, 0.72))
        visual.SetOpacity(0.35)
        body.AddVisualShape(visual, chrono.ChFramed(pos, chrono.QUNIT))
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    container = add_container(system)
    rolling = []
    spinning = []
    for index in range(ROW_COUNT):
        rolling_value = (index / 10.0) * 0.05
        body = chrono.ChBodyEasySphere(RADIUS, DENSITY, True, True, make_material(rolling=rolling_value))
        body.SetName(f"rolling friction sphere {index}")
        body.SetPos(vec(-7, RADIUS - 0.5, -5 + index * RADIUS * 2.5))
        body.SetAngVelParent(vec(0, 0, -INITIAL_ANGSPEED))
        body.SetPosDt(vec(INITIAL_ANGSPEED * RADIUS, 0, 0))
        body.GetVisualShape(0).SetColor(color(0.10, 0.40 + 0.04 * index, 0.90))
        system.AddBody(body)
        rolling.append((body, rolling_value))

    for index in range(ROW_COUNT):
        spinning_value = (index / 10.0) * 0.02
        body = chrono.ChBodyEasySphere(RADIUS, DENSITY, True, True, make_material(spinning=spinning_value))
        body.SetName(f"spinning friction sphere {index}")
        body.SetPos(vec(-8, 1 + RADIUS - 0.5, -5 + index * RADIUS * 2.5))
        body.SetAngVelParent(vec(0, 20, 0))
        body.GetVisualShape(0).SetColor(color(0.90, 0.22 + 0.04 * index, 0.10))
        system.AddBody(body)
        spinning.append((body, spinning_value))
    system.SetSolverType(chrono.ChSolver.Type_APGD)
    return system, container, rolling, spinning


def simulate(duration, step):
    system, container, rolling, spinning = build_system()
    max_contacts = 0
    max_rolling_speed = 0.0
    max_spin_rate = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        max_contacts = max(max_contacts, system.GetNumContacts())
        max_rolling_speed = max(max_rolling_speed, *(body.GetPosDt().Length() for body, _coef in rolling))
        max_spin_rate = max(max_spin_rate, *(body.GetAngVelParent().Length() for body, _coef in spinning))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    max_contacts = max(max_contacts, system.GetNumContacts())
    max_rolling_speed = max(max_rolling_speed, *(body.GetPosDt().Length() for body, _coef in rolling))
    max_spin_rate = max(max_spin_rate, *(body.GetAngVelParent().Length() for body, _coef in spinning))
    return system, container, rolling, spinning, max_contacts, max_rolling_speed, max_spin_rate


def print_state(system, container, rolling, spinning, max_contacts, max_rolling_speed, max_spin_rate):
    rolling0, roll0 = rolling[0]
    rolling9, roll9 = rolling[-1]
    spinning0, spin0 = spinning[0]
    spinning9, spin9 = spinning[-1]
    print(
        f"t={system.GetChTime():.4f} rolling0_x={rolling0.GetPos().x:+.8f} rolling9_x={rolling9.GetPos().x:+.8f} "
        f"rolling_speeds=({rolling0.GetPosDt().Length():+.8f},{rolling9.GetPosDt().Length():+.8f}) "
        f"rolling_friction=({roll0:.5f},{roll9:.5f}) spin_rates=({spinning0.GetAngVelParent().Length():+.8f},{spinning9.GetAngVelParent().Length():+.8f}) "
        f"spinning_friction=({spin0:.5f},{spin9:.5f}) contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"max_rolling_speed={max_rolling_speed:+.8f} max_spin_rate={max_spin_rate:+.8f} spheres={len(rolling) + len(spinning)} "
        f"radius={RADIUS:.3f} bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, container, rolling, spinning = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono rolling and spinning friction rows")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 14, -20), vec(0, 0, 0))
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
