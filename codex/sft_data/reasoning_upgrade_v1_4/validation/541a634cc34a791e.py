#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


RADIUS = 0.25
WIDTH = 0.10
OMEGA_Y = 12.0
FRICTION = 0.2
KN = 1.0e4
GN = 5.0
STEP = 0.001
END_TIME = 2.0


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def make_material(friction: float) -> chrono.ChContactMaterialSMC:
    material = chrono.ChContactMaterialSMC()
    material.SetFriction(friction)
    material.SetKn(KN)
    material.SetGn(GN)
    material.SetKt(KN)
    material.SetGt(GN)
    material.SetRestitution(0.02)
    return material


def add_spokes(cylinder: chrono.ChBody) -> None:
    spoke_x = chrono.ChVisualShapeBox(1.85 * RADIUS, 0.012, 0.012)
    spoke_x.SetColor(color(0.95, 0.95, 0.95))
    cylinder.AddVisualShape(spoke_x, chrono.ChFramed(vec(0, -0.56 * WIDTH, 0)))
    spoke_z = chrono.ChVisualShapeBox(0.012, 0.012, 1.85 * RADIUS)
    spoke_z.SetColor(color(0.95, 0.95, 0.95))
    cylinder.AddVisualShape(spoke_z, chrono.ChFramed(vec(0, -0.56 * WIDTH, 0)))


def build_system() -> tuple[chrono.ChSystemSMC, chrono.ChBody]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    material = make_material(FRICTION)

    ground = chrono.ChBodyEasyBox(4.0, 4.0, 0.06, 1000.0, True, True, material)
    ground.SetName("SMC rolling-cylinder ground patch")
    ground.SetFixed(True)
    ground.SetPos(vec(2.0, 0.0, -0.03))
    ground.GetVisualShape(0).SetColor(color(0.48, 0.50, 0.52))
    ground.GetVisualShape(0).SetOpacity(0.45)
    system.AddBody(ground)

    cylinder = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, RADIUS, WIDTH, 1000.0, True, True, material)
    cylinder.SetName("SMC rolling contact cylinder")
    cylinder.SetPos(vec(0.0, 0.0, RADIUS))
    cylinder.SetRot(chrono.QuatFromAngleX(0.1))
    cylinder.SetPosDt(vec(OMEGA_Y * RADIUS, 0.0, 0.0))
    cylinder.SetAngVelParent(vec(0.0, 0.5 * OMEGA_Y, 0.0))
    cylinder.GetVisualShape(0).SetColor(color(0.18, 0.38, 0.82))
    add_spokes(cylinder)
    system.AddBody(cylinder)
    return system, cylinder


def diagnostics(system: chrono.ChSystemSMC, cylinder: chrono.ChBody, max_contacts: int, max_slip: float) -> dict:
    pos = cylinder.GetPos()
    vel = cylinder.GetPosDt()
    omega = cylinder.GetAngVelParent()
    rot = cylinder.GetRot().GetCardanAnglesXYZ()
    speed = vel.Length()
    roll_speed = abs(omega.y) * RADIUS
    slip = speed - roll_speed
    qnorm = math.sqrt(
        pos.x * pos.x + pos.y * pos.y + pos.z * pos.z
        + vel.x * vel.x + vel.y * vel.y + vel.z * vel.z
        + omega.x * omega.x + omega.y * omega.y + omega.z * omega.z
        + rot.x * rot.x + rot.y * rot.y + rot.z * rot.z
    )
    contacts = system.GetNumContacts()
    return {
        "time": system.GetChTime(),
        "pos": pos,
        "vel": vel,
        "omega": omega,
        "speed": speed,
        "roll_speed": roll_speed,
        "slip": slip,
        "max_abs_slip": max(max_slip, abs(slip)),
        "qnorm": qnorm,
        "contacts": contacts,
        "max_contacts": max(max_contacts, contacts),
        "radius": RADIUS,
        "width": WIDTH,
        "friction": FRICTION,
        "kn": KN,
        "gn": GN,
        "bodies": system.GetNumBodies(),
        "visible_bodies": system.GetNumBodies(),
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, chrono.ChBody, dict]:
    system, cylinder = build_system()
    max_contacts = 0
    max_slip = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        state = diagnostics(system, cylinder, max_contacts, max_slip)
        max_contacts = state["max_contacts"]
        max_slip = state["max_abs_slip"]
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, cylinder, diagnostics(system, cylinder, max_contacts, max_slip)


def point_text(point: chrono.ChVector3d) -> str:
    return f"({point.x:+.6f},{point.y:+.6f},{point.z:+.6f})"


def print_state(state: dict) -> None:
    print(
        f"t={state['time']:.4f} pos={point_text(state['pos'])} vel={point_text(state['vel'])} "
        f"omega={point_text(state['omega'])} speed={state['speed']:+.8f} roll_speed={state['roll_speed']:+.8f} "
        f"slip={state['slip']:+.8f} max_abs_slip={state['max_abs_slip']:+.8f} qnorm={state['qnorm']:+.8f} "
        f"contacts={state['contacts']} max_contacts={state['max_contacts']} radius={state['radius']:+.3f} "
        f"width={state['width']:+.3f} friction={state['friction']:+.3f} kn={state['kn']:+.1f} gn={state['gn']:+.1f} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, cylinder = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SMC rolling cylinder contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.2, -1.2, 0.9), vec(1.0, 0.0, 0.20))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _cylinder, state = simulate(args.duration, args.step)
        print_state(state)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

