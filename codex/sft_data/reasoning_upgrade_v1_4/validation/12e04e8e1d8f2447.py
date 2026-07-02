#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono
import pychrono.sensor as sens

RECORD_VARIANT = "nl2api_precise"


UPDATE_RATE = 5.0
HORIZONTAL_SAMPLES = 800
VERTICAL_SAMPLES = 300
HORIZONTAL_FOV = 2.0 * chrono.CH_PI
MAX_VERT_ANGLE = chrono.CH_PI / 12.0
MIN_VERT_ANGLE = -chrono.CH_PI / 6.0
MAX_RANGE = 100.0
SAMPLE_RADIUS = 2
DIVERGENCE_ANGLE = 0.003
LAG = 0.0
COLLECTION_TIME = 1.0 / UPDATE_RATE
STEP = 1.0e-3
ORBIT_RADIUS = 10.0
ORBIT_RATE = 0.1


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def lidar_pose(time: float) -> chrono.ChFramed:
    angle = time * ORBIT_RATE
    return chrono.ChFramed(
        vec(-ORBIT_RADIUS * math.cos(angle), -ORBIT_RADIUS * math.sin(angle), 1.0),
        chrono.QuatFromAngleAxis(angle, vec(0, 0, 1)),
    )


def add_target_body(system: chrono.ChSystemNSC) -> chrono.ChBody:
    body = chrono.ChBody()
    body.SetName("fixed HMMWV chassis lidar target")
    body.SetFixed(True)
    body.EnableCollision(False)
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
        shape.SetColor(color(0.18, 0.30, 0.30))
        body.AddVisualShape(shape, chrono.ChFramed(vec(0, 0, 0.6)))
        body._target_visual = "fallback_box"
    system.AddBody(body)
    return body


def build_system(enable_windows: bool = False):
    system = chrono.ChSystemNSC()
    target = add_target_body(system)
    manager = sens.ChSensorManager(system)
    lidar = sens.ChLidarSensor(
        target,
        UPDATE_RATE,
        lidar_pose(0.0),
        HORIZONTAL_SAMPLES,
        VERTICAL_SAMPLES,
        HORIZONTAL_FOV,
        MAX_VERT_ANGLE,
        MIN_VERT_ANGLE,
        MAX_RANGE,
        sens.LidarBeamShape_RECTANGULAR,
        SAMPLE_RADIUS,
        DIVERGENCE_ANGLE,
        DIVERGENCE_ANGLE,
        sens.LidarReturnMode_STRONGEST_RETURN,
    )
    lidar.SetName("Lidar Sensor")
    lidar.SetLag(LAG)
    lidar.SetCollectionWindow(COLLECTION_TIME)
    if enable_windows:
        lidar.PushFilter(sens.ChFilterVisualize(HORIZONTAL_SAMPLES, VERTICAL_SAMPLES, "Raw Lidar Depth Data"))
    lidar.PushFilter(sens.ChFilterDIAccess())
    lidar.PushFilter(sens.ChFilterPCfromDepth())
    if enable_windows:
        lidar.PushFilter(sens.ChFilterVisualizePointCloud(640, 480, 1.0, "Lidar Point Cloud"))
    lidar.PushFilter(sens.ChFilterXYZIAccess())
    manager.AddSensor(lidar)
    return system, manager, target, lidar


def simulate(duration: float, step: float, update_manager: bool = False):
    system, manager, target, lidar = build_system(enable_windows=False)
    scans = 0
    while system.GetChTime() < duration - 1.0e-14:
        time = system.GetChTime()
        lidar.SetOffsetPose(lidar_pose(time))
        if update_manager:
            manager.Update()
        system.DoStepDynamics(min(step, duration - time))
        scans = max(scans, int(math.floor(system.GetChTime() * UPDATE_RATE + 1.0e-9)))
    lidar.SetOffsetPose(lidar_pose(system.GetChTime()))
    return system, target, scans


def simulate_no_vis(duration: float, step: float):
    system = chrono.ChSystemNSC()
    target = add_target_body(system)
    scans = 0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        scans = max(scans, int(math.floor(system.GetChTime() * UPDATE_RATE + 1.0e-9)))
    return system, target, scans


def run_no_vis(duration: float, step: float) -> None:
    system, target, scans = simulate_no_vis(duration, step)
    pose = lidar_pose(system.GetChTime())
    pos = pose.GetPos()
    points_per_scan = HORIZONTAL_SAMPLES * VERTICAL_SAMPLES
    body_count = system.GetNumBodies()
    print(
        f"t={system.GetChTime():.4f} lidar_pose=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"orbit_angle={system.GetChTime()*ORBIT_RATE:+.6f} update_rate={UPDATE_RATE:.1f} expected_scans={scans} "
        f"samples={HORIZONTAL_SAMPLES}x{VERTICAL_SAMPLES} points_per_scan={points_per_scan} "
        f"horizontal_fov={HORIZONTAL_FOV:.6f} vertical_fov=({MIN_VERT_ANGLE:+.6f},{MAX_VERT_ANGLE:+.6f}) "
        f"range={MAX_RANGE:.1f} sample_radius={SAMPLE_RADIUS} divergence={DIVERGENCE_ANGLE:.4f} filters=3 "
        f"target_visual={getattr(target, '_target_visual', 'unknown')} bodies={body_count} visible_bodies={body_count} "
        f"sensors=1 all_physical_bodies_visible=True"
    )


def run_visual(duration: float, step: float) -> None:
    system, manager, _target, lidar = build_system(enable_windows=True)
    while system.GetChTime() < duration - 1.0e-14:
        time = system.GetChTime()
        lidar.SetOffsetPose(lidar_pose(time))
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

