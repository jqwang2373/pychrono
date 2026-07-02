import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 5.0e-4
BRICK_COUNT = 6
BRICK_SIZE = chrono.ChVector3d(0.25, 0.12, 0.12)
TABLE_SIZE = chrono.ChVector3d(1.0, 0.20, 1.0)
SHAKE_Y_AMPLITUDE = 0.001
SHAKE_Z_AMPLITUDE = 0.12
SHAKE_FREQUENCY = 1.5


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_brick(system, mat, index):
    brick = chrono.ChBody()
    brick.SetName(f"stack brick {index}")
    brick.SetMass(1000.0 * BRICK_SIZE.x * BRICK_SIZE.y * BRICK_SIZE.z)
    brick.SetInertiaXX(vec(0.002, 0.002, 0.002))
    brick.SetPos(vec(0, TABLE_SIZE.y / 2.0 + (index + 0.5) * BRICK_SIZE.y, 0))
    brick.EnableCollision(True)
    brick.AddCollisionShape(chrono.ChCollisionShapeBox(mat, BRICK_SIZE.x, BRICK_SIZE.y, BRICK_SIZE.z))
    shape = chrono.ChVisualShapeBox(BRICK_SIZE)
    if index % 2 == 0:
        shape.SetColor(color(0.72, 0.70, 0.62))
    else:
        shape.SetColor(color(0.55, 0.58, 0.62))
    brick.AddVisualShape(shape)
    system.Add(brick)
    return brick


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    system.GetSolver().AsIterative().SetMaxIterations(70)

    material = chrono.ChContactMaterialNSC()
    material.SetFriction(0.5)
    material.SetDampingF(0.2)
    material.SetCompliance(1.0e-7)
    material.SetComplianceT(1.0e-7)

    floor = chrono.ChBody()
    floor.SetName("fixed floor")
    floor.SetFixed(True)
    floor.EnableCollision(True)
    floor.AddCollisionShape(chrono.ChCollisionShapeBox(material, 6, 1, 6), chrono.ChFramed(vec(0, -1.0, 0)))
    floor_shape = chrono.ChVisualShapeBox(chrono.ChVector3d(6, 1, 6))
    floor_shape.SetColor(color(0.38, 0.38, 0.38))
    floor.AddVisualShape(floor_shape, chrono.ChFramed(vec(0, -1.0, 0)))
    system.Add(floor)

    table = chrono.ChBody()
    table.SetName("imposed-motion shaking table")
    table.SetMass(20.0)
    table.SetPos(vec(0, -TABLE_SIZE.y / 2.0, 0))
    table.EnableCollision(True)
    table.AddCollisionShape(chrono.ChCollisionShapeBox(material, TABLE_SIZE.x, TABLE_SIZE.y, TABLE_SIZE.z))
    table_shape = chrono.ChVisualShapeBox(TABLE_SIZE)
    table_shape.SetColor(color(0.35, 0.40, 0.58))
    table.AddVisualShape(table_shape)
    system.Add(table)

    shaker = chrono.ChLinkLockLock()
    shaker.SetName("table imposed y-z motion")
    shaker.Initialize(table, floor, chrono.ChFramed())
    motion_y = chrono.ChFunctionSine(SHAKE_Y_AMPLITUDE, SHAKE_FREQUENCY)
    motion_z = chrono.ChFunctionSine(SHAKE_Z_AMPLITUDE, SHAKE_FREQUENCY)
    shaker.SetMotionY(motion_y)
    shaker.SetMotionZ(motion_z)
    system.AddLink(shaker)

    bricks = [make_brick(system, material, i) for i in range(BRICK_COUNT)]
    return system, {"floor": floor, "table": table, "shaker": shaker, "motion_y": motion_y, "motion_z": motion_z, "bricks": bricks}


def run_no_vis(duration, step):
    system, items = build_system()
    max_contacts = 0
    min_top_y = items["bricks"][-1].GetPos().y
    max_table_z = 0.0
    while system.GetChTime() < duration - 1e-14:
        max_contacts = max(max_contacts, system.GetNumContacts())
        min_top_y = min(min_top_y, items["bricks"][-1].GetPos().y)
        max_table_z = max(max_table_z, abs(items["table"].GetPos().z))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    t = system.GetChTime()
    max_contacts = max(max_contacts, system.GetNumContacts())
    min_top_y = min(min_top_y, items["bricks"][-1].GetPos().y)
    max_table_z = max(max_table_z, abs(items["table"].GetPos().z))
    top = items["bricks"][-1]
    table = items["table"]
    print(
        f"t={t:.4f} table_pos=({table.GetPos().x:+.6f},{table.GetPos().y:+.6f},{table.GetPos().z:+.6f}) "
        f"commanded_motion=(y {items['motion_y'].GetVal(t):+.6f}, z {items['motion_z'].GetVal(t):+.6f}) "
        f"brick_count={len(items['bricks'])} contact_count={system.GetNumContacts()} max_contacts={max_contacts} "
        f"top_brick_pos=({top.GetPos().x:+.6f},{top.GetPos().y:+.6f},{top.GetPos().z:+.6f}) min_top_y={min_top_y:+.6f} "
        f"max_table_abs_z={max_table_z:+.6f} solver_iterations=70"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono shaking table brick stack")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.8, 0.9, 2.0), vec(0, 0.25, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "lock link imposes table Y/Z motion under a brick stack", vec(-0.7, 0.9, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.8)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
