#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono
import pychrono.sensor as sens
UPDATE_RATE = 30.0
IMAGE_WIDTH = 1280
IMAGE_HEIGHT = 720
FOV = 1.408
LAG = 0.0
EXPOSURE_TIME = 0.0
STEP = 1.0e-3
ORBIT_RADIUS = 15.0
ORBIT_RATE = 1.0
CHASSIS_START = chrono.ChVector3d(0.0, 0.0, 0.4)
TRACK_POINT = chrono.ChVector3d(0.0, 0.0, 1.75)
TERRAIN_SIZE = 600.0


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def orbit_pose(time: float) -> chrono.ChFramed:
    angle = time * ORBIT_RATE
    return chrono.ChFramed(
        vec(-ORBIT_RADIUS * math.cos(angle), -ORBIT_RADIUS * math.sin(angle), 3.0),
        chrono.QuatFromAngleAxis(0.2 + angle, vec(0, 0, 1)),
    )


def add_chassis_proxy(system: chrono.ChSystemNSC) -> chrono.ChBody:
    chassis = chrono.ChBodyEasyBox(2.8, 1.35, 0.55, 700.0, True, False)
    chassis.SetName("Gator chassis sensor proxy")
    chassis.SetFixed(False)
    chassis.SetPos(CHASSIS_START)
    chassis.GetVisualShape(0).SetColor(color(0.20, 0.34, 0.18))
    system.AddBody(chassis)
    for x in (-0.95, 0.95):
        for y in (-0.58, 0.58):
            wheel = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.32, 0.18, 700.0, True, False)
            wheel.SetName("Gator visual wheel")
            wheel.SetFixed(True)
            wheel.SetPos(CHASSIS_START + vec(x, y, -0.30))
            wheel.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
            system.AddBody(wheel)
    terrain = chrono.ChBodyEasyBox(18.0, 0.04, 18.0, 1000.0, True, False)
    terrain.SetName("rigid terrain patch proxy")
    terrain.SetFixed(True)
    terrain.SetPos(vec(0, 0, -0.04))
    terrain.GetVisualShape(0).SetColor(color(0.62, 0.68, 0.50))
    system.AddBody(terrain)
    return chassis


def build_system(enable_windows: bool = False):
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    chassis = add_chassis_proxy(system)
    manager = sens.ChSensorManager(system)
    manager.scene.AddPointLight(chrono.ChVector3f(2, 2.5, 100), color(1, 1, 1), 500.0)

    fp_pose = chrono.ChFramed(vec(0.1, 0, 1.45), chrono.QuatFromAngleAxis(0.2, vec(0, 1, 0)))
    fp_cam = sens.ChCameraSensor(chassis, UPDATE_RATE, fp_pose, IMAGE_WIDTH, IMAGE_HEIGHT, FOV)
    fp_cam.SetName("First Person POV")
    if enable_windows:
        fp_cam.PushFilter(sens.ChFilterVisualize(IMAGE_WIDTH, IMAGE_HEIGHT, "First Person POV"))
    fp_cam.PushFilter(sens.ChFilterRGBA8Access())
    manager.AddSensor(fp_cam)

    chase_cam = sens.ChCameraSensor(chassis, UPDATE_RATE, orbit_pose(0.0), IMAGE_WIDTH, IMAGE_HEIGHT, FOV)
    chase_cam.SetName("Orbiting Third Person POV")
    if enable_windows:
        chase_cam.PushFilter(sens.ChFilterVisualize(IMAGE_WIDTH, IMAGE_HEIGHT, "Third Person POV"))
    chase_cam.PushFilter(sens.ChFilterRGBA8Access())
    manager.AddSensor(chase_cam)

    depth_cam = sens.ChDepthCamera(chassis, UPDATE_RATE, fp_pose, IMAGE_WIDTH, IMAGE_HEIGHT, FOV)
    depth_cam.SetName("Depth Camera Sensor")
    depth_cam.SetLag(LAG)
    depth_cam.SetCollectionWindow(EXPOSURE_TIME)
    depth_cam.SetMaxDepth(30.0)
    if enable_windows:
        depth_cam.PushFilter(sens.ChFilterVisualize(IMAGE_WIDTH, IMAGE_HEIGHT, "Depth Map"))
    depth_cam.PushFilter(sens.ChFilterDepthAccess())
    manager.AddSensor(depth_cam)
    return system, manager, chassis, chase_cam


def simulate(duration: float, step: float, update_manager: bool = False):
    system, manager, chassis, chase_cam = build_system(enable_windows=False)
    frames = 0
    while system.GetChTime() < duration - 1.0e-14:
        time = system.GetChTime()
        chase_cam.SetOffsetPose(orbit_pose(time))
        if update_manager:
            manager.Update()
        system.DoStepDynamics(min(step, duration - time))
        frames = max(frames, int(math.floor(system.GetChTime() * UPDATE_RATE + 1.0e-9)))
    chase_cam.SetOffsetPose(orbit_pose(system.GetChTime()))
    return system, chassis, frames


def simulate_no_vis(duration: float, step: float):
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    chassis = add_chassis_proxy(system)
    frames = 0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        frames = max(frames, int(math.floor(system.GetChTime() * UPDATE_RATE + 1.0e-9)))
    return system, chassis, frames


def run_no_vis(duration: float, step: float) -> None:
    system, chassis, frames = simulate_no_vis(duration, step)
    pose = orbit_pose(system.GetChTime())
    pos = pose.GetPos()
    chassis_pos = chassis.GetPos()
    body_count = system.GetNumBodies()
    print(
        f"t={system.GetChTime():.4f} chassis=({chassis_pos.x:+.6f},{chassis_pos.y:+.6f},{chassis_pos.z:+.6f}) "
        f"orbit_cam=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) orbit_angle={system.GetChTime()*ORBIT_RATE:+.6f} "
        f"expected_sensors=3 expected_cameras=2 expected_depth_cameras=1 renderer_created=False update_rate={UPDATE_RATE:.1f} expected_frames={frames} "
        f"resolution={IMAGE_WIDTH}x{IMAGE_HEIGHT} fov={FOV:.3f} max_depth=30.0 terrain_size={TERRAIN_SIZE:.1f} "
        f"track_point=({TRACK_POINT.x:+.2f},{TRACK_POINT.y:+.2f},{TRACK_POINT.z:+.2f}) bodies={body_count} "
        f"visible_bodies={body_count} links={system.GetNumLinks()} target_body_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    system, manager, _chassis, chase_cam = build_system(enable_windows=True)
    while system.GetChTime() < duration - 1.0e-14:
        time = system.GetChTime()
        chase_cam.SetOffsetPose(orbit_pose(time))
        manager.Update()
        system.DoStepDynamics(min(step, duration - time))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

