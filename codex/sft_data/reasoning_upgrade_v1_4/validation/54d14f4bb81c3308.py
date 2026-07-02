import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

RADIUS = 0.1
WIDTH = 0.01
BOARD_LENGTH = 0.8
OMEGA_Y = 4.0 * 2.0 * math.pi
STEP = 2.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_material(friction=0.8, restitution=0.02):
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(friction)
    material.SetRollingFriction(0.001)
    material.SetSpinningFriction(0.001)
    material.SetRestitution(restitution)
    return material


def add_wheel_visual(wheel, tint):
    wheel.GetVisualShape(0).SetColor(tint)
    spoke = chrono.ChVisualShapeBox(1.8 * RADIUS, 0.012, 0.012)
    spoke.SetColor(color(0.95, 0.95, 0.95))
    wheel.AddVisualShape(spoke)


def build_system():
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, 0.0, -9.81))

    ground_material = make_material()
    wheel_material = make_material()

    ground = chrono.ChBodyEasyBox(6.0, 3.0, 0.06, 1000.0, True, True, ground_material)
    ground.SetName("two-wheeler contact ground")
    ground.SetFixed(True)
    ground.SetPos(vec(0.0, 0.0, -0.03))
    ground.GetVisualShape(0).SetColor(color(0.42, 0.44, 0.46))
    ground.GetVisualShape(0).SetOpacity(0.45)
    system.AddBody(ground)

    board = chrono.ChBodyEasyBox(1.1 * BOARD_LENGTH, 0.06, 0.06, 2800.0, True, False)
    board.SetName("two-wheeler board")
    board.SetPos(vec(0.0, 0.0, 1.20 * RADIUS))
    board.SetPosDt(vec(OMEGA_Y * RADIUS, 0.0, 0.0))
    board.EnableCollision(False)
    board.GetVisualShape(0).SetColor(color(0.50, 0.50, 0.52))
    system.AddBody(board)

    wheels = []
    joints = []
    for x, tint in [(-0.5 * BOARD_LENGTH, color(0.12, 0.35, 0.85)), (0.5 * BOARD_LENGTH, color(0.10, 0.62, 0.25))]:
        wheel = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, RADIUS, WIDTH, 5000.0, True, True, wheel_material)
        wheel.SetName(f"rolling wheel x={x:+.2f}")
        wheel.SetPos(vec(x, 0.0, RADIUS))
        wheel.SetPosDt(vec(OMEGA_Y * RADIUS, 0.0, 0.0))
        wheel.SetAngVelParent(vec(0.0, OMEGA_Y, 0.0))
        add_wheel_visual(wheel, tint)
        system.AddBody(wheel)
        wheels.append(wheel)

        joint = chrono.ChLinkLockRevolute()
        joint.SetName(f"wheel axle revolute x={x:+.2f}")
        joint.Initialize(wheel, board, chrono.ChFramed(vec(x, 0.0, RADIUS), chrono.Q_ROTATE_Z_TO_Y))
        system.AddLink(joint)
        joints.append(joint)

    return system, {"ground": ground, "board": board, "wheels": wheels, "joints": joints}


def axle_gap(board, wheel, x_anchor):
    board_local = vec(x_anchor, 0.0, RADIUS - 1.20 * RADIUS)
    board_point = board.TransformPointLocalToParent(board_local)
    return norm(wheel.GetPos() - board_point)


def rolling_slip(wheel):
    rolling_speed = RADIUS * wheel.GetAngVelParent().y
    return wheel.GetPosDt().x - rolling_speed, rolling_speed


def run_no_vis(duration, step):
    system, items = build_system()
    board = items["board"]
    wheels = items["wheels"]
    max_contacts = 0
    min_wheel_z = min(wheel.GetPos().z for wheel in wheels)
    max_axle_gap = 0.0
    max_slip = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        min_wheel_z = min(min_wheel_z, *(wheel.GetPos().z for wheel in wheels))
        for x_anchor, wheel in zip((-0.5 * BOARD_LENGTH, 0.5 * BOARD_LENGTH), wheels):
            max_axle_gap = max(max_axle_gap, axle_gap(board, wheel, x_anchor))
            slip, _rolling_speed = rolling_slip(wheel)
            max_slip = max(max_slip, abs(slip))

    slip0, rolling_speed0 = rolling_slip(wheels[0])
    slip1, rolling_speed1 = rolling_slip(wheels[1])
    gap0 = axle_gap(board, wheels[0], -0.5 * BOARD_LENGTH)
    gap1 = axle_gap(board, wheels[1], 0.5 * BOARD_LENGTH)
    print(
        f"t={system.GetChTime():.4f} board=({board.GetPos().x:+.8f},{board.GetPos().y:+.8f},{board.GetPos().z:+.8f}) "
        f"board_vx={board.GetPosDt().x:+.8f} wheel0=({wheels[0].GetPos().x:+.8f},{wheels[0].GetPos().z:+.8f}) "
        f"wheel1=({wheels[1].GetPos().x:+.8f},{wheels[1].GetPos().z:+.8f}) omega0_y={wheels[0].GetAngVelParent().y:+.8f} omega1_y={wheels[1].GetAngVelParent().y:+.8f} "
        f"rolling_speed0={rolling_speed0:+.8f} rolling_speed1={rolling_speed1:+.8f} slip0={slip0:+.8f} slip1={slip1:+.8f} max_slip={max_slip:+.8f} "
        f"axle_gap0={gap0:+.3e} axle_gap1={gap1:+.3e} max_axle_gap={max_axle_gap:+.3e} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"min_wheel_z={min_wheel_z:+.8f} radius={RADIUS:+.6f} omega_y={OMEGA_Y:+.8f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono contact two-wheeler")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.5, -2.2, 0.9), vec(0.2, 0.0, 0.12))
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

