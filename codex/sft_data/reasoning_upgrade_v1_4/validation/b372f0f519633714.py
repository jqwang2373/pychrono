#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

L = 1.0
A = 0.1
R = 0.5 * A
T = 0.25 * A
MASS = 0.025
K_CONTACT = 1.0e3
D_CONTACT = 0.2
FRICTION = 0.8
GRAVITY = 10.0
STEP = 2.0e-4
END_TIME = 0.8


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def material(friction: float = FRICTION) -> chrono.ChContactMaterialSMC:
    mat = chrono.ChContactMaterialSMC()
    mat.SetFriction(friction)
    mat.SetRestitution(0.02)
    mat.SetKn(K_CONTACT)
    mat.SetGn(D_CONTACT)
    mat.SetKt(K_CONTACT)
    mat.SetGt(D_CONTACT)
    return mat


def sphere_density(radius: float) -> float:
    return MASS / ((4.0 / 3.0) * math.pi * radius**3)


def set_visual(body: chrono.ChBody, tint: chrono.ChColor, opacity: float | None = None) -> None:
    try:
        shape = body.GetVisualShape(0)
    except Exception:
        return
    shape.SetColor(tint)
    if opacity is not None:
        shape.SetOpacity(opacity)


def add_axis_marker(body: chrono.ChBody, radius: float) -> None:
    marker = chrono.ChVisualShapeBox(1.7 * radius, 0.010, 0.010)
    marker.SetColor(color(0.05, 0.05, 0.055))
    body.AddVisualShape(marker, chrono.ChFramed(vec(0, 0, 0)))


def make_sphere(
    system: chrono.ChSystemSMC,
    name: str,
    pos: tuple[float, float, float],
    radius: float,
    tint: chrono.ChColor,
    mat: chrono.ChContactMaterialSMC,
    velocity: tuple[float, float, float] | None = None,
    omega: tuple[float, float, float] | None = None,
    fixed: bool = False,
) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(radius, sphere_density(radius), True, not fixed, mat)
    body.SetName(name)
    body.SetFixed(fixed)
    body.SetMass(MASS)
    body.SetPos(vec(*pos))
    if velocity is not None:
        body.SetPosDt(vec(*velocity))
    if omega is not None:
        body.SetAngVelLocal(vec(*omega))
    set_visual(body, tint)
    add_axis_marker(body, radius)
    system.AddBody(body)
    return body


def make_box(
    system: chrono.ChSystemSMC,
    name: str,
    size: tuple[float, float, float],
    pos: tuple[float, float, float],
    tint: chrono.ChColor,
    mat: chrono.ChContactMaterialSMC | None = None,
    velocity: tuple[float, float, float] | None = None,
    fixed: bool = True,
    density: float = 1000.0,
    opacity: float | None = None,
) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], density, True, mat is not None, mat)
    body.SetName(name)
    body.SetFixed(fixed)
    body.SetPos(vec(*pos))
    if velocity is not None:
        body.SetPosDt(vec(*velocity))
    set_visual(body, tint, opacity)
    system.AddBody(body)
    return body


def add_floor_and_walls(system: chrono.ChSystemSMC, mat: chrono.ChContactMaterialSMC) -> None:
    make_box(system, "SMC friction floor", (1.35, 1.35, T), (0, 0, -0.5 * T), color(0.33, 0.52, 0.72), mat)
    wall_color = color(0.90, 0.90, 0.70)
    make_box(system, "left SMC friction wall", (T, L, 2 * A), (-0.5 * L, 0, A), wall_color, mat)
    make_box(system, "right SMC friction wall", (T, L, 2 * A), (0.5 * L, 0, A), wall_color, mat)
    make_box(system, "front SMC friction wall", (L, T, 2 * A), (0, -0.5 * L, A), wall_color, mat)
    make_box(system, "back SMC friction wall", (L, T, 2 * A), (0, 0.5 * L, A), wall_color, mat)


def add_stairs(system: chrono.ChSystemSMC, mat: chrono.ChContactMaterialSMC) -> None:
    bb = 0.75 * A
    bh = 0.25 * A
    base_x = 0.5 * L
    base_y = 0.5 * L
    for index, height in enumerate((0.5, 1.5, 2.5), start=1):
        make_box(
            system,
            f"SMC stair block {index}",
            (bb, bb, bh),
            (base_x - bb * (4 - index), base_y - bb, height * bh),
            color(0.90, 0.90, 0.70),
            mat,
        )


def add_contact_spheres(system: chrono.ChSystemSMC, mat: chrono.ChContactMaterialSMC) -> dict[str, chrono.ChBody]:
    bodies: dict[str, chrono.ChBody] = {}

    omega0 = (-20.0, -4.0, 0.0)
    bodies["free"] = make_sphere(
        system,
        "free rolling SMC sphere",
        (-0.4 * L, -0.4 * L, R),
        R,
        color(0.90, 0.10, 0.08),
        mat,
        velocity=(R * omega0[1], -R * omega0[0], 0.0),
        omega=omega0,
    )

    bodies["critical"] = make_sphere(
        system,
        "slow critical midpoint SMC sphere",
        (0.0, 0.0, R - 2.0 * MASS * GRAVITY / K_CONTACT),
        R,
        color(0.95, 0.86, 0.10),
        mat,
        omega=(-1.0e-12, -1.0e-13, 0.0),
    )

    bodies["pressure_fixed"] = make_sphere(system, "fixed pressure contact sphere", (-1.2 * L, 0.0, R), R, color(0.50, 0.50, 0.50), mat, fixed=True)
    loaded_pressure = make_sphere(system, "loaded pressure contact sphere", (-1.2 * L, 2.0 * R, R), R, color(0.55, 0.88, 0.45), mat)
    force = chrono.ChForce()
    force.SetF_y(chrono.ChFunctionConst(-K_CONTACT * R * 0.10))
    loaded_pressure.AddForce(force)
    bodies["pressure_loaded"] = loaded_pressure

    bodies["rolling_fixed"] = make_sphere(system, "fixed rolling-friction sphere", (-1.2 * L, 0.5 * L, R), R, color(0.72, 0.72, 0.72), mat, fixed=True)
    bodies["rolling"] = make_sphere(
        system,
        "torque-free rolling-friction sphere",
        (-1.2 * L, 0.5 * L + 2.0 * R - 2.0 * R * 0.01, R),
        R,
        color(0.92, 0.32, 0.28),
        mat,
        omega=(0.35, 0.0, 0.0),
    )

    stair_radius = 0.5 * R
    omega_stair = (-0.05, -5.0, 0.0)
    bodies["stair"] = make_sphere(
        system,
        "small sphere rolling over stair blocks",
        (0.5 * L - 1.45 * 0.75 * A, 0.5 * L - 1.20 * 0.75 * A, 3.0 * 0.25 * A + stair_radius),
        stair_radius,
        color(0.95, 0.90, 0.12),
        mat,
        velocity=(stair_radius * omega_stair[1], -stair_radius * omega_stair[0], 0.0),
        omega=omega_stair,
    )
    return bodies


def add_sliding_cube(system: chrono.ChSystemSMC, mat: chrono.ChContactMaterialSMC) -> chrono.ChBody:
    cube = make_box(
        system,
        "sliding refined contact cube analogue",
        (3.0 * R, 2.0 * R, R),
        (0.5 * L - 2.0 * R, 0.25 * L, 0.5 * R + 1.5 * 0.25 * R),
        color(0.26, 0.50, 0.72),
        mat,
        velocity=(-2.0, 0.0, 0.0),
        fixed=False,
        density=MASS / ((3.0 * R) * (2.0 * R) * R),
    )
    cube.SetMass(MASS)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                point = chrono.ChVisualShapeSphere(0.25 * R)
                point.SetColor(color(0.95, 0.08, 0.06))
                cube.AddVisualShape(point, chrono.ChFramed(vec(sx * 1.5 * R, sy * R, sz * 0.5 * R)))
    return cube


def build_system() -> tuple[chrono.ChSystemSMC, dict[str, chrono.ChBody], chrono.ChBody]:
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -GRAVITY))
    mat_floor = material(FRICTION)
    mat_cube = material(0.9)
    add_floor_and_walls(system, mat_floor)
    add_stairs(system, mat_floor)
    spheres = add_contact_spheres(system, mat_floor)
    cube = add_sliding_cube(system, mat_cube)
    return system, spheres, cube


def compute_metrics(system: chrono.ChSystemSMC, spheres: dict[str, chrono.ChBody], cube: chrono.ChBody, max_contacts: int, min_stair_z: float, max_cube_speed: float) -> dict[str, float]:
    eval_bodies = [spheres["free"], spheres["pressure_loaded"], spheres["rolling"], spheres["stair"], cube]
    coord_sum = 0.0
    for body in eval_bodies:
        pos = body.GetPos()
        rot = body.GetRot()
        coord_sum += abs(pos.x) + abs(pos.y) + abs(pos.z) + abs(rot.e1) + abs(rot.e2) + abs(rot.e3)
    stair = spheres["stair"].GetPos()
    cube_pos = cube.GetPos()
    cube_speed = cube.GetPosDt().Length()
    contacts = system.GetNumContacts()
    return {
        "time": system.GetChTime(),
        "coordinate_sum": coord_sum,
        "free_x": spheres["free"].GetPos().x,
        "free_y": spheres["free"].GetPos().y,
        "stair_x": stair.x,
        "stair_y": stair.y,
        "stair_z": stair.z,
        "cube_x": cube_pos.x,
        "cube_y": cube_pos.y,
        "cube_z": cube_pos.z,
        "cube_speed": cube_speed,
        "max_cube_speed": max(max_cube_speed, cube_speed),
        "min_stair_z": min(min_stair_z, stair.z),
        "contacts": float(contacts),
        "max_contacts": float(max(max_contacts, contacts)),
        "friction": FRICTION,
        "kn": K_CONTACT,
        "gn": D_CONTACT,
        "tracked_bodies": float(len(eval_bodies)),
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemSMC, dict[str, chrono.ChBody], chrono.ChBody, dict[str, float]]:
    system, spheres, cube = build_system()
    min_stair_z = spheres["stair"].GetPos().z
    max_cube_speed = cube.GetPosDt().Length()
    metrics = compute_metrics(system, spheres, cube, 0, min_stair_z, max_cube_speed)
    while system.GetChTime() < duration - 1.0e-12:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        metrics = compute_metrics(system, spheres, cube, int(metrics["max_contacts"]), metrics["min_stair_z"], metrics["max_cube_speed"])
    return system, spheres, cube, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} coordinate_sum={metrics['coordinate_sum']:+.9f} "
        f"free=({metrics['free_x']:+.6f},{metrics['free_y']:+.6f}) "
        f"stair=({metrics['stair_x']:+.6f},{metrics['stair_y']:+.6f},{metrics['stair_z']:+.6f}) "
        f"cube=({metrics['cube_x']:+.6f},{metrics['cube_y']:+.6f},{metrics['cube_z']:+.6f}) "
        f"cube_speed={metrics['cube_speed']:+.8f} max_cube_speed={metrics['max_cube_speed']:+.8f} min_stair_z={metrics['min_stair_z']:+.8f} "
        f"contacts={int(metrics['contacts'])} max_contacts={int(metrics['max_contacts'])} friction={metrics['friction']:.3f} "
        f"kn={metrics['kn']:.1f} gn={metrics['gn']:.1f} tracked_bodies={int(metrics['tracked_bodies'])} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, spheres, cube = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SMC friction contact suite")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.25, -0.35, 3.00), vec(-0.20, 0.05, 0.0))
    vis.AddTypicalLights()

    min_stair_z = spheres["stair"].GetPos().z
    max_cube_speed = cube.GetPosDt().Length()
    metrics = compute_metrics(system, spheres, cube, 0, min_stair_z, max_cube_speed)
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics = compute_metrics(system, spheres, cube, int(metrics["max_contacts"]), metrics["min_stair_z"], metrics["max_cube_speed"])
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.2


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _spheres, _cube, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

