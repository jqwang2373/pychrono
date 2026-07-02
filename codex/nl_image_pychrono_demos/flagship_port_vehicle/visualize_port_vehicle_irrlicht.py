from __future__ import annotations

import argparse
import math
import time as walltime
from pathlib import Path

import pychrono as chrono
import pychrono.irrlicht as irr
import pychrono.vehicle as veh

from simulate_port_vehicle import build_system, driver_inputs, update_bumper_proxy


ROOT = Path(__file__).resolve().parent


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def add_static_box(system, name: str, pos, size, color, collide: bool = False):
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(0.75)
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], 1000.0, True, collide, mat)
    body.SetName(name)
    body.SetFixed(True)
    body.SetPos(vec(*pos))
    body.GetVisualShape(0).SetColor(chrono.ChColor(*color))
    system.AddBody(body)
    return body


def add_port_visuals(system) -> None:
    # Dock water strip and edge
    add_static_box(system, "harbor_water", (8.0, 9.2, -0.05), (54.0, 9.0, 0.03), (0.02, 0.17, 0.27))
    add_static_box(system, "dock_edge_yellow", (8.0, 4.55, 0.03), (52.0, 0.10, 0.035), (1.0, 0.82, 0.06))

    # Lane markings
    for y in [-2.55, -0.15, 2.15]:
        add_static_box(system, f"lane_line_{y}", (8.0, y, 0.025), (42.0, 0.05, 0.035), (1.0, 0.85, 0.05))

    # Container stacks on the far side of the lane.
    colors = [
        (0.78, 0.18, 0.10),
        (0.08, 0.32, 0.52),
        (0.92, 0.55, 0.08),
        (0.10, 0.48, 0.32),
        (0.64, 0.12, 0.16),
    ]
    idx = 0
    for layer, z in enumerate([0.65, 1.75]):
        for x in [-9, -4, 1, 6, 11, 16, 21]:
            c = colors[(idx + layer) % len(colors)]
            add_static_box(system, f"container_{layer}_{idx}", (x, -6.2, z), (4.5, 1.10, 1.05), c)
            idx += 1

    # Dock barriers, pallets, crane-like structures.
    for x in [-4.0, 4.0, 12.0, 20.0]:
        add_static_box(system, f"barrier_{x}", (x, 3.20, 0.42), (2.2, 0.32, 0.82), (0.60, 0.56, 0.48))
    for x in [-1.0, 1.0, 3.0]:
        add_static_box(system, f"stacked_pallet_{x}", (x, 1.78, 0.22), (1.30, 0.85, 0.38), (0.62, 0.42, 0.18))
    add_static_box(system, "gantry_post_left", (18.0, 3.8, 2.4), (0.22, 0.22, 4.8), (0.16, 0.18, 0.18))
    add_static_box(system, "gantry_post_right", (24.0, 3.8, 2.4), (0.22, 0.22, 4.8), (0.16, 0.18, 0.18))
    add_static_box(system, "gantry_beam", (21.0, 3.8, 4.7), (8.6, 0.28, 0.28), (0.95, 0.68, 0.10))
    add_static_box(system, "gantry_hook", (22.2, 3.8, 2.75), (0.18, 0.18, 1.5), (0.05, 0.05, 0.05))


def run(duration: float, step: float, render_fps: float, hold_start: float) -> int:
    vehicle, terrain, _cargo, bumper = build_system()
    system = vehicle.GetSystem()
    add_port_visuals(system)

    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetCameraVertical(chrono.CameraVerticalDir_Z)
    vis.SetWindowTitle("PyChrono Port Vehicle Full Simulation")
    vis.SetWindowSize(1280, 720)
    vis.Initialize()
    vis.AddLogo(chrono.GetChronoDataFile("logo_pychrono_alpha.png"))
    vis.AddTypicalLights()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(-4.2, -7.2, 3.1), chrono.ChVector3d(0.7, -0.75, 0.45))

    render_step = 1.0 / render_fps
    if hold_start > 0:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        walltime.sleep(hold_start)

    render_steps = max(1, math.ceil(render_step / step))
    step_number = 0
    timer = chrono.ChRealtimeStepTimer()

    while vis.Run():
        time = system.GetChTime()
        if time >= duration:
            break
        inputs = driver_inputs(time)
        chassis = vehicle.GetChassis().GetBody()
        update_bumper_proxy(bumper, chassis)

        if step_number % render_steps == 0:
            cpos = chassis.GetPos()
            if time < 6.0:
                cam_pos = cpos + chrono.ChVector3d(-5.2, -6.3, 3.6)
                cam_tgt = chrono.ChVector3d(0.85, -0.78, 0.48)
            else:
                cam_pos = cpos + chrono.ChVector3d(-7.0, -7.5, 4.2)
                cam_tgt = cpos + chrono.ChVector3d(2.2, -0.15, 0.55)
            vis.UpdateCamera(cam_pos, cam_tgt)
            vis.BeginScene()
            vis.Render()
            vis.EndScene()
            walltime.sleep(render_step)

        terrain.Synchronize(time)
        vehicle.Synchronize(time, inputs, terrain)
        terrain.Advance(step)
        vehicle.Advance(step)
        timer.Spin(step)
        step_number += 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=8.0)
    parser.add_argument("--step", type=float, default=0.003)
    parser.add_argument("--render-fps", type=float, default=24.0)
    parser.add_argument("--hold-start", type=float, default=0.0)
    args = parser.parse_args()
    return run(args.duration, args.step, args.render_fps, args.hold_start)


if __name__ == "__main__":
    raise SystemExit(main())
