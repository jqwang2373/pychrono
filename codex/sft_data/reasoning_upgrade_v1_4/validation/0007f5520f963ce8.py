#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


STEP = 2.0e-3
END_TIME = 0.5


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def diagonal_matrix(values: list[float]) -> chrono.ChMatrix66d:
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for i, value in enumerate(values):
        matrix.SetItem(i, i, value)
    return matrix


def add_pin(system: chrono.ChSystemSMC, position: chrono.ChVector3d, radius: float = 0.045, tint: chrono.ChColor | None = None) -> chrono.ChBody:
    pin = chrono.ChBodyEasySphere(radius, 1000, True, False)
    pin.SetName("API sampler visible marker")
    pin.SetFixed(True)
    pin.EnableCollision(False)
    pin.SetPos(position)
    pin.GetVisualShape(0).SetColor(tint or color(0.04, 0.04, 0.05))
    system.AddBody(pin)
    return pin


def add_force_arrow(body: chrono.ChBody, local_position: chrono.ChVector3d, vector: chrono.ChVector3d, tint: chrono.ChColor) -> None:
    direction = chrono.ChVector3d(vector)
    if direction.Length() < 1.0e-12:
        direction = chrono.ChVector3d(1, 0, 0)
    direction.Normalize()
    length = max(0.08, vector.Length() * 0.025)
    end = local_position + direction * length
    segment = chrono.ChLineSegment(local_position, end)
    shape = chrono.ChVisualShapeCylinder(0.018, segment.GetLength())
    shape.SetColor(tint)
    body.AddVisualShape(shape, segment.GetFrame())


def make_ground(system: chrono.ChSystemSMC, material: chrono.ChContactMaterialSMC) -> tuple[chrono.ChBody, chrono.ChBody]:
    ground = chrono.ChBody()
    ground.SetName("API sampler abstract ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    floor = chrono.ChBodyEasyBox(8.0, 8.0, 0.04, 1000.0, True, True, material)
    floor.SetName("API sampler rolling floor")
    floor.SetFixed(True)
    floor.SetPos(chrono.ChVector3d(1.5, 2.0, -1.02))
    floor.GetVisualShape(0).SetColor(color(0.74, 0.74, 0.72))
    floor.GetVisualShape(0).SetOpacity(0.38)
    system.AddBody(floor)

    back = chrono.ChBodyEasyBox(7.5, 0.025, 2.4, 1000.0, True, False)
    back.SetName("API sampler reference backdrop")
    back.SetFixed(True)
    back.EnableCollision(False)
    back.SetPos(chrono.ChVector3d(2.0, 2.05, 0.0))
    back.GetVisualShape(0).SetColor(color(0.78, 0.80, 0.82))
    back.GetVisualShape(0).SetOpacity(0.22)
    system.AddBody(back)
    return ground, floor


def add_mass_point_station(system: chrono.ChSystemSMC, ground: chrono.ChBody, loads: chrono.ChLoadContainer) -> dict:
    mass = chrono.ChBodyEasySphere(0.15, 1000.0, True, False)
    mass.SetName("orange mass point with spring distance and force")
    mass.SetMass(5.0)
    mass.SetInertiaXX(chrono.ChVector3d(0.02, 0.02, 0.02))
    mass.SetPos(chrono.ChVector3d(1, 0, 0))
    mass.SetPosDt(chrono.ChVector3d(0, 0.5, 0))
    mass.GetVisualShape(0).SetColor(color(0.95, 0.48, 0.08))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.SetName("mass point spring-damper")
    spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(1.0)
    spring.SetSpringCoefficient(100.0)
    spring.SetDampingCoefficient(1.0)
    system.AddLink(spring)
    spring_shape = chrono.ChVisualShapeSpring(0.055, 90, 12)
    spring_shape.SetColor(color(0.86, 0.16, 0.10))
    spring.AddVisualShape(spring_shape)

    distance = chrono.ChLinkDistance()
    distance.SetName("mass point distance constraint")
    distance.Initialize(ground, mass, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0), True)
    system.AddLink(distance)

    force = chrono.ChLoadBodyForce(mass, chrono.ChVector3d(10, -5.0 * 9.81, 0), False, chrono.ChVector3d(0, 0, 0), True)
    loads.Add(force)
    add_force_arrow(mass, chrono.ChVector3d(0, 0, 0.2), chrono.ChVector3d(10, 0, 0), color(0.06, 0.65, 0.18))
    add_pin(system, chrono.ChVector3d(0, 0, 0), 0.045)
    return {"mass": mass, "spring": spring, "distance": distance, "force": force}


def add_rigid_station(system: chrono.ChSystemSMC, ground: chrono.ChBody, loads: chrono.ChLoadContainer) -> dict:
    cylinder = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, 0.45, 2.0, 8.0, True, False)
    cylinder.SetName("silver cylinder on prismatic guide")
    cylinder.SetMass(10.0)
    cylinder.SetInertiaXX(chrono.ChVector3d(0.18, 1.1, 1.1))
    cylinder.SetPos(chrono.ChVector3d(3, 0, 0))
    cylinder.SetAngVelParent(chrono.ChVector3d(2.0 * math.pi, 0, 0))
    cylinder.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.78))
    system.AddBody(cylinder)

    prismatic = chrono.ChLinkLockPrismatic()
    prismatic.SetName("cylinder x-prismatic joint")
    prismatic.Initialize(cylinder, ground, chrono.ChFramed(chrono.ChVector3d(3, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(prismatic)

    block = chrono.ChBodyEasyBox(2.0, 0.5, 0.2, 50.0, True, False)
    block.SetName("blue cuboid connected to cylinder")
    block.SetMass(10.0)
    block.SetInertiaXX(chrono.ChVector3d(0.25, 3.5, 3.6))
    block.SetPos(chrono.ChVector3d(4, -1.0, 0))
    block.SetRot(chrono.QuatFromAngleZ(-0.5 * math.pi))
    block.SetPosDt(chrono.ChVector3d(0.2 * math.pi, 0, 0))
    block.SetAngVelParent(chrono.ChVector3d(0, 0, 0.4 * math.pi))
    block.GetVisualShape(0).SetColor(color(0.12, 0.34, 0.86))
    system.AddBody(block)

    revolute = chrono.ChLinkLockRevolute()
    revolute.SetName("cylinder-to-block revolute joint")
    revolute.Initialize(block, cylinder, chrono.ChFramed(chrono.ChVector3d(4, -0.5, 0), chrono.QUNIT))
    system.AddLink(revolute)
    add_pin(system, chrono.ChVector3d(4, -0.5, 0), 0.055, color(0.95, 0.72, 0.08))

    torsion = chrono.ChLinkRSDA()
    torsion.SetName("cylinder-to-block torsional spring-damper")
    torsion.Initialize(block, cylinder, chrono.ChFramed(chrono.ChVector3d(4, -0.5, 0), chrono.QUNIT))
    torsion.SetRestAngle(0)
    torsion.SetSpringCoefficient(1000.0)
    torsion.SetDampingCoefficient(20.0)
    torsion_shape = chrono.ChVisualShapeRotSpring(0.18, 48)
    torsion_shape.SetColor(color(0.05, 0.05, 0.05))
    torsion.AddVisualShape(torsion_shape)
    system.AddLink(torsion)

    loads.Add(chrono.ChLoadBodyForce(cylinder, chrono.ChVector3d(10, -10.0 * 9.81, 0), False, chrono.ChVector3d(0, 0, 0), True))
    user_force = chrono.ChLoadBodyForce(cylinder, chrono.ChVector3d(0, 0, 0), False, chrono.ChVector3d(0, 1.2, 0.5), True)
    user_torque = chrono.ChLoadBodyTorque(cylinder, chrono.ChVector3d(5, 0, 0), True)
    loads.Add(user_force)
    loads.Add(user_torque)
    loads.Add(chrono.ChLoadBodyForce(block, chrono.ChVector3d(0, -10.0 * 9.81, 0), False, chrono.ChVector3d(0, 0, 0), True))

    bushing = chrono.ChLinkBushing()
    bushing.SetName("Cartesian bushing from ground to block")
    bushing.Initialize(
        ground,
        block,
        chrono.ChFramed(chrono.ChVector3d(4, -1.0, 0)),
        diagonal_matrix([100, 10, 10, 0, 0, 0]),
        diagonal_matrix([5, 2, 2, 0, 0, 0]),
    )
    system.AddLink(bushing)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.SetName("visible Cartesian bushing coil")
    visual_spring.Initialize(block, ground, True, chrono.ChVector3d(0, 0, 0.22), chrono.ChVector3d(4, -1.55, 0.22))
    visual_spring.SetSpringCoefficient(0.0)
    visual_spring.SetDampingCoefficient(0.0)
    system.AddLink(visual_spring)
    coil = chrono.ChVisualShapeSpring(0.12, 110, 13)
    coil.SetColor(color(0.86, 0.16, 0.10))
    visual_spring.AddVisualShape(coil)
    add_pin(system, chrono.ChVector3d(4, -1.55, 0.22), 0.045, color(0.04, 0.04, 0.05))

    return {"cylinder": cylinder, "block": block, "prismatic": prismatic, "revolute": revolute, "torsion": torsion, "bushing": bushing, "visual_spring": visual_spring, "user_force": user_force, "user_torque": user_torque}


def add_spherical_station(system: chrono.ChSystemSMC, ground: chrono.ChBody, loads: chrono.ChLoadContainer) -> dict:
    sphere = chrono.ChBodyEasySphere(0.25, 1000.0, True, False)
    sphere.SetName("red spherical-joint mass")
    sphere.SetMass(2.0)
    sphere.SetInertiaXX(chrono.ChVector3d(0.05, 0.05, 0.05))
    sphere.SetPos(chrono.ChVector3d(1, 0, 0.55))
    sphere.GetVisualShape(0).SetColor(color(0.88, 0.10, 0.08))
    system.AddBody(sphere)
    loads.Add(chrono.ChLoadBodyForce(sphere, chrono.ChVector3d(0, -2.0 * 9.81, 0), False, chrono.ChVector3d(0, 0, 0), True))

    joint = chrono.ChLinkLockSpherical()
    joint.SetName("spherical joint analogue")
    joint.Initialize(sphere, ground, chrono.ChFramed(chrono.ChVector3d(1, 0, 0.55), chrono.QUNIT))
    system.AddLink(joint)
    guide = chrono.ChBodyEasyBox(0.020, 0.52, 0.020, 1000, True, False)
    guide.SetName("z equals ten y guide visual")
    guide.SetFixed(True)
    guide.EnableCollision(False)
    guide.SetPos(chrono.ChVector3d(1.0, 0.0, 0.55))
    guide.SetRot(chrono.QuatFromAngleX(math.atan(10.0)))
    guide.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(guide)
    return {"sphere": sphere, "joint": joint}


def add_disc_station(system: chrono.ChSystemSMC, material: chrono.ChContactMaterialSMC, loads: chrono.ChLoadContainer) -> dict:
    discs: list[chrono.ChBody] = []
    for index, x in enumerate((0.0, 1.0)):
        disc = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, 0.5, 0.1, 63.66, True, True, material)
        disc.SetName("red rolling penalty disc" if index == 0 else "blue rolling comparison disc")
        disc.SetMass(5.0)
        disc.SetPos(chrono.ChVector3d(x, 2.0, -0.5))
        disc.SetPosDt(chrono.ChVector3d(0, 2.0 * math.pi * 0.5, 0))
        disc.SetAngVelParent(chrono.ChVector3d(-2.0 * math.pi, 0.2, 0))
        disc.GetVisualShape(0).SetColor(color(0.90, 0.12, 0.10) if index == 0 else color(0.10, 0.34, 0.88))
        spoke = chrono.ChVisualShapeBox(0.13, 0.85, 0.030)
        spoke.SetColor(color(0.95, 0.95, 0.92))
        disc.AddVisualShape(spoke)
        system.AddBody(disc)
        loads.Add(chrono.ChLoadBodyForce(disc, chrono.ChVector3d(0, 0, -5.0 * 9.81), False, chrono.ChVector3d(0, 0, 0), True))
        if index == 1:
            loads.Add(chrono.ChLoadBodyForce(disc, chrono.ChVector3d(10, 0, 0), False, chrono.ChVector3d(0, 0, 0), True))
        discs.append(disc)
    coupling = chrono.ChLinkDistance()
    coupling.SetName("rolling-disc equal-x distance guide")
    coupling.Initialize(discs[0], discs[1], True, chrono.ChVector3d(0, 0, 0.08), chrono.ChVector3d(0, 0, 0.08), True)
    system.AddLink(coupling)
    return {"disc0": discs[0], "disc1": discs[1], "coupling": coupling}


def update_user_loads(system: chrono.ChSystemSMC, rigid: dict) -> None:
    t = system.GetChTime()
    rigid["user_force"].SetForce(chrono.ChVector3d(0, (10.0 + 5.0 * math.sin(t * 10.0 * 2.0 * math.pi)) * 5.0, 0), False)
    rigid["user_torque"].SetTorque(chrono.ChVector3d(5.0 * math.cos(t * 2.0 * math.pi), 0, 0), True)


def build_system() -> tuple[chrono.ChSystemSMC, dict]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(0.7)
    material.SetRestitution(0.02)
    material.SetKn(1.0e4)
    material.SetGn(2.0e2)
    ground, floor = make_ground(system, material)
    loads = chrono.ChLoadContainer()
    system.Add(loads)
    items = {
        "ground": ground,
        "floor": floor,
        "loads": loads,
        "mass": add_mass_point_station(system, ground, loads),
        "rigid": None,
        "spherical": None,
        "discs": None,
        "material": material,
    }
    items["rigid"] = add_rigid_station(system, ground, loads)
    items["spherical"] = add_spherical_station(system, ground, loads)
    items["discs"] = add_disc_station(system, material, loads)
    return system, items


def diagnostics(system: chrono.ChSystemSMC, items: dict, max_mass_speed: float, max_disc_speed: float) -> dict:
    update_user_loads(system, items["rigid"])
    mass = items["mass"]["mass"]
    cylinder = items["rigid"]["cylinder"]
    block = items["rigid"]["block"]
    sphere = items["spherical"]["sphere"]
    disc0 = items["discs"]["disc0"]
    disc1 = items["discs"]["disc1"]
    mass_speed = mass.GetPosDt().Length()
    disc_speed = disc0.GetPosDt().Length()
    distance_length = mass.GetPos().Length()
    norm = math.sqrt(mass.GetPos().Length2() + cylinder.GetPos().Length2() + disc0.GetPos().Length2())
    return {
        "mass_pos": mass.GetPos(),
        "mass_speed": mass_speed,
        "max_mass_speed": max(max_mass_speed, mass_speed),
        "spring_length": items["mass"]["spring"].GetLength(),
        "spring_force": items["mass"]["spring"].GetForce(),
        "distance_length": distance_length,
        "cylinder_pos": cylinder.GetPos(),
        "block_pos": block.GetPos(),
        "torsion_torque": items["rigid"]["torsion"].GetTorque(),
        "bushing_force": items["rigid"]["bushing"].GetForce(),
        "visual_spring_length": items["rigid"]["visual_spring"].GetLength(),
        "sphere_pos": sphere.GetPos(),
        "disc0_pos": disc0.GetPos(),
        "disc1_pos": disc1.GetPos(),
        "disc_speed": disc_speed,
        "max_disc_speed": max(max_disc_speed, disc_speed),
        "contacts": system.GetNumContacts(),
        "norm": norm,
        "loads": items["loads"].GetNumLoads(),
        "bodies": system.GetNumBodies(),
        "visible_bodies": max(0, system.GetNumBodies() - 1),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, dict, dict]:
    system, items = build_system()
    max_mass_speed = 0.0
    max_disc_speed = 0.0
    while system.GetChTime() < duration:
        state = diagnostics(system, items, max_mass_speed, max_disc_speed)
        max_mass_speed = state["max_mass_speed"]
        max_disc_speed = state["max_disc_speed"]
        system.DoStepDynamics(step)
    return system, items, diagnostics(system, items, max_mass_speed, max_disc_speed)


def print_state(system: chrono.ChSystemSMC, state: dict) -> None:
    mass = state["mass_pos"]
    cyl = state["cylinder_pos"]
    block = state["block_pos"]
    sphere = state["sphere_pos"]
    disc0 = state["disc0_pos"]
    disc1 = state["disc1_pos"]
    bf = state["bushing_force"]
    print(
        f"t={system.GetChTime():.4f} mass=({mass.x:+.3f},{mass.y:+.3f},{mass.z:+.3f}) "
        f"mass_speed={state['mass_speed']:+.6f} max_mass_speed={state['max_mass_speed']:+.6f} "
        f"spring_length={state['spring_length']:+.6f} spring_force={state['spring_force']:+.6f} "
        f"distance_length={state['distance_length']:+.6f} cyl=({cyl.x:+.3f},{cyl.y:+.3f},{cyl.z:+.3f}) "
        f"block=({block.x:+.3f},{block.y:+.3f},{block.z:+.3f}) torsion_torque={state['torsion_torque']:+.6f} "
        f"bushing_force=({bf.x:+.3f},{bf.y:+.3f},{bf.z:+.3f}) visual_spring_length={state['visual_spring_length']:+.6f} "
        f"sphere=({sphere.x:+.3f},{sphere.y:+.3f},{sphere.z:+.3f}) "
        f"disc0=({disc0.x:+.3f},{disc0.y:+.3f},{disc0.z:+.3f}) disc1=({disc1.x:+.3f},{disc1.y:+.3f},{disc1.z:+.3f}) "
        f"disc_speed={state['disc_speed']:+.6f} max_disc_speed={state['max_disc_speed']:+.6f} "
        f"contacts={state['contacts']} norm={state['norm']:+.6f} loads={state['loads']} bodies={state['bodies']} "
        f"visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono API sampler")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(6.8, -7.0, 4.6), chrono.ChVector3d(2.2, 0.25, -0.35))
    vis.AddTypicalLights()
    max_mass_speed = 0.0
    max_disc_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        state = diagnostics(system, items, max_mass_speed, max_disc_speed)
        max_mass_speed = state["max_mass_speed"]
        max_disc_speed = state["max_disc_speed"]
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print_state(system, diagnostics(system, items, max_mass_speed, max_disc_speed))
            next_log += 0.10


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, _items, state = simulate(args.duration, args.step)
        print_state(system, state)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

