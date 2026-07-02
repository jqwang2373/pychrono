import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


BRICKS_Y = 6
SIZE_X = 0.25
SIZE_Y = 0.12
SIZE_Z = 0.12
DENSITY = 1000.0
TABLE_SIZE = (1.0, 0.2, 1.0)
MOTION_Y_AMPLITUDE = 0.001
MOTION_Z_AMPLITUDE = 0.12
MOTION_FREQUENCY = 1.5
STEP = 5.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_material():
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(0.5)
    mat.SetDampingF(0.2)
    mat.SetCompliance(1.0e-7)
    mat.SetComplianceT(1.0e-7)
    return mat


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.GetSolver().AsIterative().SetMaxIterations(70)
    mat = make_material()
    mass = DENSITY * SIZE_X * SIZE_Y * SIZE_Z
    inertia = 0.4 * SIZE_X * SIZE_X * mass

    bricks = []
    for iy in range(BRICKS_Y):
        brick = chrono.ChBody()
        brick.SetName(f"earthquake stack brick {iy + 1}")
        brick.SetPos(vec(0, (iy + 0.5) * SIZE_Y, 0))
        brick.SetMass(mass)
        brick.SetInertiaXX(vec(inertia, inertia, inertia))
        brick.AddCollisionShape(chrono.ChCollisionShapeBox(mat, SIZE_X, SIZE_Y, SIZE_Z))
        brick.EnableCollision(True)
        visual = chrono.ChVisualShapeBox(SIZE_X, SIZE_Y, SIZE_Z)
        visual.SetColor(color(0.65, 0.65, 0.60) if iy % 2 == 0 else color(0.82, 0.78, 0.68))
        brick.AddVisualShape(visual)
        system.Add(brick)
        bricks.append(brick)

    floor = chrono.ChBody()
    floor.SetName("earthquake room floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0, -2, 0))
    floor.AddCollisionShape(chrono.ChCollisionShapeBox(mat, 6, 2, 6))
    floor.EnableCollision(True)
    floor_visual = chrono.ChVisualShapeBox(6, 2, 6)
    floor_visual.SetColor(color(0.42, 0.42, 0.44))
    floor_visual.SetOpacity(0.35)
    floor.AddVisualShape(floor_visual)
    system.Add(floor)

    table = chrono.ChBody()
    table.SetName("imposed earthquake shaking table")
    table.SetPos(vec(0, -0.5 * TABLE_SIZE[1], 0))
    table.AddCollisionShape(chrono.ChCollisionShapeBox(mat, *TABLE_SIZE))
    table.EnableCollision(True)
    table_visual = chrono.ChVisualShapeBox(*TABLE_SIZE)
    table_visual.SetColor(color(0.38, 0.38, 0.48))
    table.AddVisualShape(table_visual)
    system.Add(table)

    shaker = chrono.ChLinkLockLock()
    shaker.SetName("two-axis imposed shaker motion")
    shaker.Initialize(table, floor, chrono.ChFramed())
    shaker.SetMotionY(chrono.ChFunctionSine(MOTION_Y_AMPLITUDE, MOTION_FREQUENCY))
    shaker.SetMotionZ(chrono.ChFunctionSine(MOTION_Z_AMPLITUDE, MOTION_FREQUENCY))
    system.Add(shaker)
    return system, bricks, floor, table, shaker


def simulate(duration, step):
    system, bricks, floor, table, shaker = build_system()
    min_stack_y = min(brick.GetPos().y for brick in bricks)
    max_top_z = max(abs(brick.GetPos().z) for brick in bricks)
    max_contacts = 0
    while system.GetChTime() < duration - 1.0e-12:
        min_stack_y = min(min_stack_y, *(brick.GetPos().y for brick in bricks))
        max_top_z = max(max_top_z, *(abs(brick.GetPos().z) for brick in bricks))
        max_contacts = max(max_contacts, system.GetNumContacts())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    min_stack_y = min(min_stack_y, *(brick.GetPos().y for brick in bricks))
    max_top_z = max(max_top_z, *(abs(brick.GetPos().z) for brick in bricks))
    max_contacts = max(max_contacts, system.GetNumContacts())
    return system, bricks, floor, table, shaker, min_stack_y, max_top_z, max_contacts


def print_state(system, bricks, floor, table, shaker, min_stack_y, max_top_z, max_contacts):
    time = system.GetChTime()
    table_pos = table.GetPos()
    top = bricks[-1].GetPos()
    avg_y = sum(brick.GetPos().y for brick in bricks) / len(bricks)
    avg_speed = sum(brick.GetPosDt().Length() for brick in bricks) / len(bricks)
    target_y = MOTION_Y_AMPLITUDE * math.sin(2.0 * math.pi * MOTION_FREQUENCY * time)
    target_z = MOTION_Z_AMPLITUDE * math.sin(2.0 * math.pi * MOTION_FREQUENCY * time)
    print(
        f"t={time:.4f} table=({table_pos.x:+.8f},{table_pos.y:+.8f},{table_pos.z:+.8f}) "
        f"target_yz=({target_y:+.8f},{target_z:+.8f}) top_brick=({top.x:+.8f},{top.y:+.8f},{top.z:+.8f}) "
        f"avg_y={avg_y:+.8f} avg_speed={avg_speed:+.8f} min_stack_y={min_stack_y:+.8f} max_abs_z={max_top_z:+.8f} "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} bricks={len(bricks)} "
        f"amp_y={MOTION_Y_AMPLITUDE:.4f} amp_z={MOTION_Z_AMPLITUDE:.3f} freq={MOTION_FREQUENCY:.3f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, bricks, floor, table, shaker = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono earthquake shaker stack")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.5, 0.5, 1.0), vec(0, 0.15, 0))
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

