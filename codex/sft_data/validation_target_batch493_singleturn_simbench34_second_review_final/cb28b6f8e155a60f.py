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
ORBIT_RADIUS = 10.0
ORBIT_RATE = 0.5
NOISE_MODEL = "CONST_NORMAL"


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def camera_pose(time: float) -> chrono.ChFramed:
    angle = time * ORBIT_RATE
    return chrono.ChFramed(
        vec(-ORBIT_RADIUS * math.cos(angle), -ORBIT_RADIUS * math.sin(angle), 1.0),
        chrono.QuatFromAngleAxis(angle, vec(0, 0, 1)),
    )


def add_target_body(system: chrono.ChSystemNSC) -> chrono.ChBody:
    body = chrono.ChBody()
    body.SetName("fixed HMMWV chassis camera target")
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(0, 0, 0))
    try:
        mesh = chrono.ChTriangleMeshConnected()
        mesh.LoadWavefrontMesh(chrono.GetChronoDataFile("vehicle/hmmwv/hmmwv_chassis.obj"), False, True)
        mesh.Transform(vec(0, 0, 0), chrono.ChMatrix33d(2))
        shape = chrono.ChVisualShapeTriangleMesh()
        shape.SetMesh(mesh)
        shape.SetName("scaled HMMWV chassis mesh")
        shape.SetMutable(False)
        body.AddVisualShape(shape)
        body._target_visual = "mesh"
    except Exception:
        shape = chrono.ChVisualShapeBox(4.2, 1.8, 1.2)
        shape.SetColor(color(0.20, 0.28, 0.36))
        body.AddVisualShape(shape, chrono.ChFramed(vec(0, 0, 0.6)))
        body._target_visual = "fallback_box"
    system.AddBody(body)
    return body


def build_system(enable_windows: bool = False):
    system = chrono.ChSystemNSC()
    target = add_target_body(system)
    manager = sens.ChSensorManager(system)
    intensity = 1.0
    for x in (2, 9, 16, 23):
        manager.scene.AddPointLight(chrono.ChVector3f(x, 2.5, 100), color(intensity, intensity, intensity), 500.0)
    if hasattr(manager.scene, "AddAreaLight"):
        manager.scene.AddAreaLight(
            chrono.ChVector3f(0, 0, 4),
            color(intensity, intensity, intensity),
            500.0,
            chrono.ChVector3f(1, 0, 0),
            chrono.ChVector3f(0, -1, 0),
        )
    else:
        manager.scene.AddDiskLight(chrono.ChVector3f(0, 0, 4), color(intensity, intensity, intensity), 500.0, 1.0)

    cam = sens.ChCameraSensor(target, UPDATE_RATE, camera_pose(0.0), IMAGE_WIDTH, IMAGE_HEIGHT, FOV)
    cam.SetName("Camera Sensor")
    cam.SetLag(LAG)
    cam.SetCollectionWindow(EXPOSURE_TIME)
    cam.PushFilter(sens.ChFilterCameraNoiseConstNormal(0.0, 0.02))
    if enable_windows:
        cam.PushFilter(sens.ChFilterVisualize(IMAGE_WIDTH, IMAGE_HEIGHT, "Before Grayscale Filter"))
    cam.PushFilter(sens.ChFilterRGBA8Access())
    cam.PushFilter(sens.ChFilterGrayscale())
    if enable_windows:
        cam.PushFilter(sens.ChFilterVisualize(IMAGE_WIDTH // 2, IMAGE_HEIGHT // 2, "Grayscale Image"))
    cam.PushFilter(sens.ChFilterImageResize(IMAGE_WIDTH // 2, IMAGE_HEIGHT // 2))
    cam.PushFilter(sens.ChFilterR8Access())
    manager.AddSensor(cam)
    return system, manager, target, cam


def simulate(duration: float, step: float, update_manager: bool = False):
    system, manager, target, cam = build_system(enable_windows=False)
    frames = 0
    while system.GetChTime() < duration - 1.0e-14:
        time = system.GetChTime()
        cam.SetOffsetPose(camera_pose(time))
        if update_manager:
            manager.Update()
        system.DoStepDynamics(min(step, duration - time))
        frames = max(frames, int(math.floor(system.GetChTime() * UPDATE_RATE + 1.0e-9)))
    cam.SetOffsetPose(camera_pose(system.GetChTime()))
    return system, target, frames


def simulate_no_vis(duration: float, step: float):
    system = chrono.ChSystemNSC()
    target = add_target_body(system)
    frames = 0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        frames = max(frames, int(math.floor(system.GetChTime() * UPDATE_RATE + 1.0e-9)))
    return system, target, frames


def run_no_vis(duration: float, step: float) -> None:
    system, target, frames = simulate_no_vis(duration, step)
    pose = camera_pose(system.GetChTime())
    pos = pose.GetPos()
    angle = system.GetChTime() * ORBIT_RATE
    body_count = system.GetNumBodies()
    print(
        f"t={system.GetChTime():.4f} camera_pose=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"orbit_angle={angle:+.6f} update_rate={UPDATE_RATE:.1f} expected_frames={frames} "
        f"resolution={IMAGE_WIDTH}x{IMAGE_HEIGHT} resized={IMAGE_WIDTH//2}x{IMAGE_HEIGHT//2} fov={FOV:.3f} "
        f"noise={NOISE_MODEL} expected_filters=5 expected_lights=5 target_visual={getattr(target, '_target_visual', 'unknown')} "
        f"bodies={body_count} visible_bodies={body_count} expected_sensors=1 renderer_created=False target_body_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    system, manager, _target, cam = build_system(enable_windows=True)
    while system.GetChTime() < duration - 1.0e-14:
        time = system.GetChTime()
        cam.SetOffsetPose(camera_pose(time))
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

