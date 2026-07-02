import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

STEP = 1.0e-3
CRANK_RADIUS = 0.4
ROD_LENGTH = 1.5
CRANK_SPEED = math.pi
CRANK_CENTER = chrono.ChVector3d(-1.0, 0.5, 0.0)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def expected_piston_x(theta):
    y = CRANK_RADIUS * math.sin(theta)
    return CRANK_CENTER.x + CRANK_RADIUS * math.cos(theta) + math.sqrt(max(0.0, ROD_LENGTH * ROD_LENGTH - y * y))


def make_rod_between(p0, p1):
    length = norm(p1 - p0)
    midpoint = (p0 + p1) * 0.5
    angle = math.atan2(p1.y - p0.y, p1.x - p0.x)
    rod = chrono.ChBodyEasyBox(length, 0.08, 0.08, 1000.0, True, False)
    rod.SetName("slider-crank connecting rod")
    rod.EnableCollision(False)
    rod.SetPos(midpoint)
    rod.SetRot(chrono.QuatFromAngleZ(angle))
    rod.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    return rod


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBodyEasyBox(3.2, 0.16, 0.9, 1000.0, True, False)
    ground.SetName("fixed slider-crank base and rail")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.SetPos(vec(0.0, 0.0, -0.08))
    ground.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(ground)

    crank = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, CRANK_RADIUS, 0.08, 1000.0, True, False)
    crank.SetName("motorized crank disc")
    crank.EnableCollision(False)
    crank.SetPos(CRANK_CENTER)
    crank.GetVisualShape(0).SetColor(color(0.85, 0.12, 0.08))
    crank_pin = chrono.ChVisualShapeSphere(0.045)
    crank_pin.SetColor(color(0.05, 0.05, 0.05))
    crank.AddVisualShape(crank_pin, chrono.ChFramed(vec(CRANK_RADIUS, 0.0, 0.08)))
    system.AddBody(crank)

    pin_a = CRANK_CENTER + vec(CRANK_RADIUS, 0.0, 0.0)
    pin_b = CRANK_CENTER + vec(CRANK_RADIUS + ROD_LENGTH, 0.0, 0.0)
    rod = make_rod_between(pin_a, pin_b)
    system.AddBody(rod)

    piston = chrono.ChBodyEasyBox(0.32, 0.22, 0.18, 1000.0, True, False)
    piston.SetName("prismatic piston slider")
    piston.EnableCollision(False)
    piston.SetPos(pin_b)
    piston.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.05))
    system.AddBody(piston)

    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("constant-speed crank motor")
    motor.Initialize(crank, ground, chrono.ChFramed(CRANK_CENTER))
    motor.SetMotorFunction(chrono.ChFunctionConst(CRANK_SPEED))
    system.AddLink(motor)

    crank_rod = chrono.ChLinkLockRevolute()
    crank_rod.SetName("crank pin revolute")
    crank_rod.Initialize(rod, crank, chrono.ChFramed(pin_a))
    system.AddLink(crank_rod)

    rod_piston = chrono.ChLinkLockRevolute()
    rod_piston.SetName("wrist pin revolute")
    rod_piston.Initialize(piston, rod, chrono.ChFramed(pin_b))
    system.AddLink(rod_piston)

    piston_guide = chrono.ChLinkLockPrismatic()
    piston_guide.SetName("piston x-axis prismatic guide")
    piston_guide.Initialize(piston, ground, chrono.ChFramed(pin_b, chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(piston_guide)

    return system, {"crank": crank, "rod": rod, "piston": piston, "motor": motor}


def current_pin_gap(items):
    crank_pin = items["crank"].TransformPointLocalToParent(vec(CRANK_RADIUS, 0.0, 0.0))
    rod_left = items["rod"].TransformPointLocalToParent(vec(-0.5 * ROD_LENGTH, 0.0, 0.0))
    rod_right = items["rod"].TransformPointLocalToParent(vec(0.5 * ROD_LENGTH, 0.0, 0.0))
    piston_pin = items["piston"].GetPos()
    return norm(crank_pin - rod_left), norm(rod_right - piston_pin), norm(piston_pin - crank_pin)


def run_no_vis(duration, step):
    system, items = build_system()
    max_crank_gap = 0.0
    max_wrist_gap = 0.0
    max_piston_yz = 0.0
    max_x_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        crank_gap, wrist_gap, _rod_distance = current_pin_gap(items)
        theta = items["motor"].GetMotorAngle()
        max_crank_gap = max(max_crank_gap, crank_gap)
        max_wrist_gap = max(max_wrist_gap, wrist_gap)
        piston = items["piston"]
        max_piston_yz = max(max_piston_yz, math.sqrt((piston.GetPos().y - CRANK_CENTER.y) ** 2 + piston.GetPos().z ** 2))
        max_x_error = max(max_x_error, abs(piston.GetPos().x - expected_piston_x(theta)))

    theta = items["motor"].GetMotorAngle()
    piston = items["piston"]
    crank_gap, wrist_gap, rod_distance = current_pin_gap(items)
    print(
        f"t={system.GetChTime():.4f} motor_angle={theta:+.8f} expected_angle={CRANK_SPEED * system.GetChTime():+.8f} "
        f"piston_x={piston.GetPos().x:+.8f} piston_vx={piston.GetPosDt().x:+.8f} expected_piston_x={expected_piston_x(theta):+.8f} "
        f"x_error={piston.GetPos().x - expected_piston_x(theta):+.3e} max_x_error={max_x_error:+.3e} "
        f"crank_pin_gap={crank_gap:+.3e} wrist_pin_gap={wrist_gap:+.3e} max_crank_gap={max_crank_gap:+.3e} max_wrist_gap={max_wrist_gap:+.3e} "
        f"rod_distance={rod_distance:+.8f} piston_yz_drift={max_piston_yz:+.3e} crank_radius={CRANK_RADIUS:+.6f} rod_length={ROD_LENGTH:+.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono motorized slider crank")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, 1.2, 3.0), vec(0.0, 0.5, 0.0))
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

