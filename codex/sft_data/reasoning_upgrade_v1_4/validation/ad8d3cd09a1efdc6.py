import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 0.01
MIXER_SPEED = chrono.CH_PI / 4.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add_box(system, name, size, pos, fixed, mat, tint, collision=True):
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, collision, mat)
    body.SetName(name)
    body.SetPos(pos)
    body.SetFixed(fixed)
    body.GetVisualShape(0).SetColor(tint)
    system.Add(body)
    return body


def add_container(system):
    ground_mat = chrono.ChContactMaterialNSC()
    ground_mat.SetFriction(0.5)

    floor = add_box(system, "fixed container floor", (12, 1, 12), vec(0, -5, 0), True, ground_mat, color(0.38, 0.38, 0.38))
    add_box(system, "left container wall", (1, 8, 12.4), vec(-6, -1, 0), True, ground_mat, color(0.35, 0.35, 0.35))
    add_box(system, "right container wall", (1, 8, 12.4), vec(6, -1, 0), True, ground_mat, color(0.35, 0.35, 0.35))
    add_box(system, "back container wall", (12.4, 8, 1), vec(0, -1, -6), True, ground_mat, color(0.35, 0.35, 0.35))
    add_box(system, "front container wall", (12.4, 8, 1), vec(0, -1, 6), True, ground_mat, color(0.35, 0.35, 0.35))

    mixer_mat = chrono.ChContactMaterialNSC()
    mixer_mat.SetFriction(0.4)
    mixer = chrono.ChBodyEasyBox(6, 1.2, 0.7, 4000.0, True, True, mixer_mat)
    mixer.SetName("rotating mixer paddle")
    mixer.SetPos(vec(0, -1.6, 0))
    mixer.GetVisualShape(0).SetColor(color(0.85, 0.25, 0.08))
    system.Add(mixer)

    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("mixer speed motor")
    motor.Initialize(mixer, floor, chrono.ChFramed(vec(0, 0, 0), chrono.QuatFromAngleAxis(chrono.CH_PI_2, chrono.VECT_X)))
    motor.SetSpeedFunction(chrono.ChFunctionConst(MIXER_SPEED))
    system.AddLink(motor)
    return mixer, motor


def add_falling_items(system):
    sphere_mat = chrono.ChContactMaterialNSC()
    sphere_mat.SetFriction(0.2)
    box_mat = chrono.ChContactMaterialNSC()
    box_mat.SetFriction(0.45)
    cyl_mat = chrono.ChContactMaterialNSC()
    cyl_mat.SetFriction(0.35)

    items = []
    positions = [(-2.5, 1.0, -2.0), (1.5, 1.8, 2.0), (0.0, 2.6, -0.5)]
    for i, pos in enumerate(positions):
        sphere = chrono.ChBodyEasySphere(0.65, 1000.0, True, True, sphere_mat)
        sphere.SetName(f"falling sphere {i}")
        sphere.SetPos(vec(*pos))
        sphere.GetVisualShape(0).SetColor(color(0.15, 0.35, 0.90))
        system.Add(sphere)
        items.append(sphere)

        box = chrono.ChBodyEasyBox(0.9, 0.9, 0.9, 400.0, True, True, box_mat)
        box.SetName(f"falling box {i}")
        box.SetPos(vec(pos[0] + 1.2, pos[1] + 0.35, pos[2] - 0.8))
        box.GetVisualShape(0).SetColor(color(0.75, 0.20, 0.75))
        system.Add(box)
        items.append(box)

        cyl = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.45, 0.55, 600.0, True, True, cyl_mat)
        cyl.SetName(f"falling cylinder {i}")
        cyl.SetPos(vec(pos[0] - 1.0, pos[1] + 0.7, pos[2] + 0.8))
        cyl.GetVisualShape(0).SetColor(color(0.95, 0.55, 0.15))
        system.Add(cyl)
        items.append(cyl)
    return items


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_PSOR)
    system.GetSolver().AsIterative().SetMaxIterations(20)
    mixer, motor = add_container(system)
    items = add_falling_items(system)
    return system, {"mixer": mixer, "motor": motor, "items": items}


def speed_norm(body):
    v = body.GetPosDt()
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def run_no_vis(duration, step):
    system, items = build_system()
    max_contacts = 0
    min_y = min(body.GetPos().y for body in items["items"])
    while system.GetChTime() < duration - 1e-14:
        max_contacts = max(max_contacts, system.GetNumContacts())
        min_y = min(min_y, min(body.GetPos().y for body in items["items"]))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    contact_count = system.GetNumContacts()
    max_contacts = max(max_contacts, contact_count)
    min_y = min(min_y, min(body.GetPos().y for body in items["items"]))
    avg_speed = sum(speed_norm(body) for body in items["items"]) / len(items["items"])
    print(
        f"t={system.GetChTime():.4f} item_count={len(items['items'])} contact_count={contact_count} max_contacts={max_contacts} "
        f"mixer_angle={items['motor'].GetMotorAngle():+.6f} mixer_speed={items['motor'].GetMotorAngleDt():+.6f} "
        f"mixer_contact_force=({items['mixer'].GetContactForce().x:+.6f},{items['mixer'].GetContactForce().y:+.6f},{items['mixer'].GetContactForce().z:+.6f}) "
        f"min_item_y={min_y:+.6f} avg_item_speed={avg_speed:+.6f} solver_iterations=20"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono NSC collision mixer")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 10, -14), vec(0, -2, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "Bullet NSC container with rotating mixer", vec(-4, 3, -5), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

