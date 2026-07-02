import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3
MIXER_SPEED = chrono.CH_PI / 2.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def add_wall(body, mat, size, pos, tint, visible=True):
    body.AddCollisionShape(chrono.ChCollisionShapeBox(mat, size.x, size.y, size.z), chrono.ChFramed(pos, chrono.QUNIT))
    if visible:
        shape = chrono.ChVisualShapeBox(size)
        shape.SetColor(tint)
        body.AddVisualShape(shape, chrono.ChFramed(pos))


def add_container(system):
    wall_mat = chrono.ChContactMaterialSMC()
    wall_mat.SetFriction(0.45)
    wall_mat.SetRestitution(0.05)

    container = chrono.ChBody()
    container.SetName("SMC fixed five-wall container")
    container.SetFixed(True)
    container.EnableCollision(True)
    system.AddBody(container)
    add_wall(container, wall_mat, vec(12, 1, 12), vec(0, -5, 0), color(0.38, 0.38, 0.38))
    add_wall(container, wall_mat, vec(1, 8, 12.5), vec(-6, -1, 0), color(0.32, 0.32, 0.34))
    add_wall(container, wall_mat, vec(1, 8, 12.5), vec(6, -1, 0), color(0.32, 0.32, 0.34))
    add_wall(container, wall_mat, vec(12.5, 8, 1), vec(0, -1, -6), color(0.32, 0.32, 0.34), False)
    add_wall(container, wall_mat, vec(12.5, 8, 1), vec(0, -1, 6), color(0.32, 0.32, 0.34))

    mixer_mat = chrono.ChContactMaterialSMC()
    mixer_mat.SetFriction(0.35)
    mixer_mat.SetRestitution(0.05)
    mixer = chrono.ChBodyEasyBox(5.5, 1.0, 0.55, 4000.0, True, True, mixer_mat)
    mixer.SetName("SMC rotating mixer paddle")
    mixer.SetPos(vec(0, -1.6, 0))
    mixer.GetVisualShape(0).SetColor(color(0.85, 0.25, 0.08))
    system.Add(mixer)

    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("constant-speed SMC mixer motor")
    motor.Initialize(mixer, container, chrono.ChFramed(vec(0, 0, 0), chrono.QuatFromAngleAxis(chrono.CH_PI_2, chrono.VECT_X)))
    motor.SetSpeedFunction(chrono.ChFunctionConst(MIXER_SPEED))
    system.AddLink(motor)
    return container, mixer, motor


def add_falling_items(system):
    sphere_mat = chrono.ChContactMaterialSMC()
    sphere_mat.SetFriction(0.25)
    sphere_mat.SetRestitution(0.1)
    box_mat = chrono.ChContactMaterialSMC()
    box_mat.SetFriction(0.45)
    box_mat.SetRestitution(0.05)

    items = []
    starts = [(-2.0, -0.85, -1.4), (-0.2, -0.78, 1.1), (1.6, -0.70, -0.4)]
    for i, pos in enumerate(starts):
        sphere = chrono.ChBodyEasySphere(0.45, 950.0, True, True, sphere_mat)
        sphere.SetName(f"SMC falling sphere {i}")
        sphere.SetPos(vec(*pos))
        sphere.GetVisualShape(0).SetColor(color(0.15, 0.35, 0.90))
        system.Add(sphere)
        items.append(sphere)

        box = chrono.ChBodyEasyBox(0.65, 0.65, 0.65, 600.0, True, True, box_mat)
        box.SetName(f"SMC falling box {i}")
        box.SetPos(vec(pos[0] + 0.75, pos[1] + 0.10, pos[2] + 0.55))
        box.GetVisualShape(0).SetColor(color(0.75, 0.20, 0.72))
        system.Add(box)
        items.append(box)
    return items


def build_system():
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    system.GetSolver().AsIterative().SetMaxIterations(80)
    container, mixer, motor = add_container(system)
    items = add_falling_items(system)
    return system, {"container": container, "mixer": mixer, "motor": motor, "items": items}


def run_no_vis(duration, step):
    system, items = build_system()
    max_contacts = 0
    max_mixer_force = 0.0
    min_item_y = min(body.GetPos().y for body in items["items"])
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        max_mixer_force = max(max_mixer_force, norm(items["mixer"].GetContactForce()))
        min_item_y = min(min_item_y, min(body.GetPos().y for body in items["items"]))

    avg_speed = sum(norm(body.GetPosDt()) for body in items["items"]) / len(items["items"])
    print(
        f"t={system.GetChTime():.4f} item_count={len(items['items'])} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"mixer_angle={items['motor'].GetMotorAngle():+.6f} mixer_speed={items['motor'].GetMotorAngleDt():+.6f} "
        f"mixer_force_norm={norm(items['mixer'].GetContactForce()):+.6f} max_mixer_force={max_mixer_force:+.6f} "
        f"min_item_y={min_item_y:+.6f} avg_item_speed={avg_speed:+.6f} solver_iterations=80 contact_model=SMC"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono SMC collision mixer")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 8, -11), vec(0, -1.6, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "SMC contact bodies driven by a speed motor", vec(-4.0, 2.3, -4.8), color(0.05, 0.05, 0.05))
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
