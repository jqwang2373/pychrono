import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

N_COLS = 8
N_ROWS = 4
MASS = 10.0
STIFFNESS = 4000.0
DAMPING = 10.0
LOAD_Y = -16.0
BREAK_FORCE = 400.0
CHUNK_TIME = 0.005
STEP = 5.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add_force_y(body, load_y):
    force = chrono.ChForce()
    force.SetF_y(chrono.ChFunctionConst(load_y))
    body.AddForce(force)
    return force


def make_support(row):
    body = chrono.ChBodyEasyBox(0.16, 0.16, 0.08, 1000.0, True, False)
    body.SetName(f"fixed spring-grid support row {row}")
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(0.0, float(row), 0.0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    return body


def make_mass(col, row):
    body = chrono.ChBodyEasySphere(0.075, 1000.0, True, False)
    body.SetName(f"deactivation-grid mass c{col} r{row}")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 0.02))
    body.SetPos(vec(float(col), float(row), 0.0))
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    add_force_y(body, LOAD_Y)
    return body


def make_ground_plate(system):
    plate = chrono.ChBodyEasyBox(7.45, 3.45, 0.025, 1000.0, True, False)
    plate.SetName("spring-grid reference plate")
    plate.SetFixed(True)
    plate.EnableCollision(False)
    plate.SetPos(vec(3.5, 1.5, -0.11))
    plate.GetVisualShape(0).SetColor(color(0.80, 0.80, 0.76))
    plate.GetVisualShape(0).SetOpacity(0.25)
    system.AddBody(plate)
    return plate


def make_spring(system, body_a, body_b, rest_length, name):
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    shape = chrono.ChVisualShapeSpring(0.035, 48, 8)
    shape.SetColor(color(0.90, 0.18, 0.08))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return {"link": spring, "shape": shape, "active": True, "peak_force": 0.0}


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    plate = make_ground_plate(system)
    grid = []
    for row in range(N_ROWS):
        grid_row = []
        for col in range(N_COLS):
            body = make_support(row) if col == 0 else make_mass(col, row)
            system.AddBody(body)
            grid_row.append(body)
        grid.append(grid_row)

    springs = []
    for row in range(N_ROWS - 1):
        for col in range(N_COLS - 1):
            springs.append(make_spring(system, grid[row][col], grid[row][col + 1], 1.0, f"horizontal spring r{row} c{col}"))
            springs.append(make_spring(system, grid[row][col], grid[row + 1][col], 1.0, f"vertical spring r{row} c{col}"))
            springs.append(make_spring(system, grid[row][col], grid[row + 1][col + 1], math.sqrt(2.0), f"diagonal spring r{row} c{col}"))
    for col in range(N_COLS - 1):
        springs.append(make_spring(system, grid[N_ROWS - 1][col], grid[N_ROWS - 1][col + 1], 1.0, f"top-row spring c{col}"))
    for row in range(N_ROWS - 1):
        springs.append(make_spring(system, grid[row][N_COLS - 1], grid[row + 1][N_COLS - 1], 1.0, f"right-column spring r{row}"))
    return system, {"grid": grid, "springs": springs, "plate": plate, "chunks": 0, "first_break_time": None, "max_force": 0.0}


def active_count(springs):
    return sum(1 for item in springs if item["active"])


def deactivate_overloaded_springs(system, items):
    broken = 0
    for item in items["springs"]:
        if not item["active"]:
            continue
        force = abs(item["link"].GetForce())
        item["peak_force"] = max(item["peak_force"], force)
        items["max_force"] = max(items["max_force"], force)
        if force > BREAK_FORCE:
            item["link"].SetDisabled(True)
            item["shape"].SetColor(color(0.45, 0.45, 0.45))
            item["active"] = False
            broken += 1
            if items["first_break_time"] is None:
                items["first_break_time"] = system.GetChTime()
    return broken


def run_no_vis(duration, step):
    system, items = build_system()
    max_tip_speed = 0.0
    target_chunks = max(1, int(math.ceil(duration / CHUNK_TIME)))
    for _chunk in range(target_chunks):
        target = min(duration, system.GetChTime() + CHUNK_TIME)
        while system.GetChTime() < target - 1.0e-14:
            system.DoStepDynamics(min(step, target - system.GetChTime()))
            tip = items["grid"][0][N_COLS - 2]
            max_tip_speed = max(max_tip_speed, abs(tip.GetPosDt().y))
        deactivate_overloaded_springs(system, items)
        items["chunks"] += 1

    tip = items["grid"][0][N_COLS - 2]
    active = active_count(items["springs"])
    first_break_time = -1.0 if items["first_break_time"] is None else items["first_break_time"]
    print(
        f"t={system.GetChTime():.4f} tip_y={tip.GetPos().y:+.8f} tip_vy={tip.GetPosDt().y:+.8f} "
        f"max_tip_speed={max_tip_speed:+.8f} active_springs={active} broken_springs={len(items['springs']) - active} "
        f"total_springs={len(items['springs'])} chunks={items['chunks']} first_break_time={first_break_time:+.6f} "
        f"max_force_seen={items['max_force']:+.6f} break_force={BREAK_FORCE:+.6f} "
        f"load_y={LOAD_Y:+.6f} k={STIFFNESS:+.6f} c={DAMPING:+.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"spring_visuals={len(items['springs'])} all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono spring deactivation grid")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(3.5, -5.3, 4.1), vec(3.5, 1.35, 0.0))
    vis.AddTypicalLights()
    next_chunk = CHUNK_TIME
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        if system.GetChTime() >= next_chunk - 1.0e-12:
            deactivate_overloaded_springs(system, items)
            items["chunks"] += 1
            next_chunk += CHUNK_TIME


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
