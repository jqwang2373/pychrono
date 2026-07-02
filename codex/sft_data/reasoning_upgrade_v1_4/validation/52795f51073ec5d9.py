import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

MASS = 30.0
RADIUS = 0.5
FRAME_LENGTH = 3.0
WIDTH = 0.10
TORQUE_Z = 20.0
STEP = 5.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_material(friction=0.9, restitution=0.02):
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(friction)
    material.SetRollingFriction(0.001)
    material.SetSpinningFriction(0.001)
    material.SetRestitution(restitution)
    return material


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))
    material = make_material()

    ground = chrono.ChBody()
    ground.SetName("fixed table bearing ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    table = chrono.ChBodyEasyBox(6.0, 0.08, 6.0, 800.0, True, True, material)
    table.SetName("rotating contact table")
    table.SetMass(100.0)
    table.SetInertiaXX(vec(1000.0, 1000.0, 1000.0))
    table.SetPos(vec(0.0, -RADIUS - 0.04, 0.0))
    table.GetVisualShape(0).SetColor(color(0.42, 0.44, 0.46))
    system.AddBody(table)

    table_joint = chrono.ChLinkLockRevolute()
    table_joint.SetName("vertical table revolute bearing")
    table_joint.Initialize(table, ground, chrono.ChFramed(vec(0.0, -RADIUS, 0.0), chrono.Q_ROTATE_Z_TO_Y))
    system.AddLink(table_joint)

    wheel = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, RADIUS, WIDTH, 1000.0, True, True, material)
    wheel.SetName("torque-driven rolling disc")
    wheel.SetMass(MASS)
    wheel.SetPos(vec(0.0, 0.0, FRAME_LENGTH))
    wheel.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    spoke = chrono.ChVisualShapeBox(1.15 * RADIUS, 1.15 * RADIUS, 0.03)
    spoke.SetColor(color(0.95, 0.38, 0.18))
    wheel.AddVisualShape(spoke)
    shaft = chrono.ChVisualShapeCylinder(0.5 * WIDTH, FRAME_LENGTH)
    shaft.SetColor(color(0.95, 0.55, 0.10))
    wheel.AddVisualShape(shaft, chrono.ChFramed(vec(0.0, 0.0, -0.5 * FRAME_LENGTH)))
    system.AddBody(wheel)

    support = chrono.ChBody()
    support.SetName("fixed wheel tether support")
    support.SetFixed(True)
    support.EnableCollision(False)
    pivot = chrono.ChVisualShapeSphere(0.08)
    pivot.SetColor(color(0.08, 0.08, 0.08))
    support.AddVisualShape(pivot, chrono.ChFramed(vec(0.0, 0.0, 0.0)))
    system.AddBody(support)

    tether = chrono.ChLinkDistance()
    tether.SetName("wheel-center distance tether")
    tether.Initialize(wheel, support, True, vec(0.0, 0.0, -FRAME_LENGTH), vec(0.0, RADIUS, 0.0), False, RADIUS)
    system.AddLink(tether)

    load_container = chrono.ChLoadContainer()
    system.Add(load_container)
    torque = chrono.ChLoadBodyTorque(wheel, vec(0.0, 0.0, TORQUE_Z), True)
    load_container.Add(torque)
    return system, {"table": table, "wheel": wheel, "support": support, "tether": tether, "load_container": load_container}


def tether_error(items):
    wheel_anchor = items["wheel"].TransformPointLocalToParent(vec(0.0, 0.0, -FRAME_LENGTH))
    support_anchor = items["support"].TransformPointLocalToParent(vec(0.0, RADIUS, 0.0))
    return norm(wheel_anchor - support_anchor) - RADIUS


def run_no_vis(duration, step):
    system, items = build_system()
    wheel = items["wheel"]
    table = items["table"]
    max_contacts = 0
    max_tether_error = abs(tether_error(items))
    min_wheel_y = wheel.GetPos().y
    max_wheel_speed = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        max_tether_error = max(max_tether_error, abs(tether_error(items)))
        min_wheel_y = min(min_wheel_y, wheel.GetPos().y)
        max_wheel_speed = max(max_wheel_speed, norm(wheel.GetPosDt()))

    pos = wheel.GetPos()
    omega = wheel.GetAngVelLocal()
    table_omega = table.GetAngVelParent()
    print(
        f"t={system.GetChTime():.4f} wheel=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"wheel_vel=({wheel.GetPosDt().x:+.8f},{wheel.GetPosDt().y:+.8f},{wheel.GetPosDt().z:+.8f}) "
        f"wheel_omega=({omega.x:+.8f},{omega.y:+.8f},{omega.z:+.8f}) table_omega=({table_omega.x:+.8f},{table_omega.y:+.8f},{table_omega.z:+.8f}) "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} min_wheel_y={min_wheel_y:+.8f} "
        f"tether_error={tether_error(items):+.3e} max_tether_error={max_tether_error:+.3e} max_wheel_speed={max_wheel_speed:+.8f} "
        f"torque_z={TORQUE_Z:+.6f} radius={RADIUS:+.6f} frame_length={FRAME_LENGTH:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} load_containers=1 all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle("PyChrono rolling disc on rotating table")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(3.5, 2.0, 5.8), vec(0.0, -0.25, 1.3))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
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

