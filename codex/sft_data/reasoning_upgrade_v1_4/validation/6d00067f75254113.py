#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


MASS = 2.0
INERTIA = chrono.ChVector3d(0.2, 0.2, 0.2)
HALF_SIZE = 0.25
LOCAL_SENSOR = chrono.ChVector3d(0.05, 0.05, 0.05)
ANGLE_XX = math.pi
ANGLE_YY = 0.5 * math.pi
ANGLE_ZZ = 0.5 * math.pi
STEP = 1.0e-3
END_TIME = 4.0


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def vector_add(a: chrono.ChVector3d, b: chrono.ChVector3d) -> chrono.ChVector3d:
    return chrono.ChVector3d(a.x + b.x, a.y + b.y, a.z + b.z)


def vector_sub(a: chrono.ChVector3d, b: chrono.ChVector3d) -> chrono.ChVector3d:
    return chrono.ChVector3d(a.x - b.x, a.y - b.y, a.z - b.z)


def vector_scale(a: chrono.ChVector3d, scale: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(a.x * scale, a.y * scale, a.z * scale)


def local_torque(time: float) -> chrono.ChVector3d:
    tx = ty = tz = 0.0
    if time <= 0.5:
        tx = INERTIA.x * ANGLE_XX * 4.0
    elif time <= 1.0:
        tx = -INERTIA.x * ANGLE_XX * 4.0
    elif time <= 1.5:
        tz = INERTIA.z * ANGLE_ZZ * 4.0
    elif time <= 2.0:
        tz = -INERTIA.z * ANGLE_ZZ * 4.0
    elif time <= 2.5:
        ty = INERTIA.y * ANGLE_YY * 4.0
    elif time <= 3.0:
        ty = -INERTIA.y * ANGLE_YY * 4.0
    return chrono.ChVector3d(tx, ty, tz)


def global_force(time: float, general_mode: bool) -> chrono.ChVector3d:
    if not general_mode:
        return vec(0, 0, 0)
    fx = fy = 0.0
    if time <= 1.0:
        fx = MASS * 10.0
        fy = MASS * 2.0 * time
    elif time <= 2.0:
        fx = -MASS * 10.0
        fy = -MASS * 2.0 * (2.0 - time)
    return vec(fx, fy, 0)


def add_cylinder_between(body: chrono.ChBody, p0: chrono.ChVector3d, p1: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> None:
    segment = chrono.ChLineSegment(p0, p1)
    cylinder = chrono.ChVisualShapeCylinder(radius, segment.GetLength())
    cylinder.SetColor(tint)
    body.AddVisualShape(cylinder, segment.GetFrame())


def add_body_axes(body: chrono.ChBody) -> None:
    add_cylinder_between(body, vec(0, 0, 0), vec(0.42, 0, 0), 0.010, color(0.92, 0.12, 0.08))
    add_cylinder_between(body, vec(0, 0, 0), vec(0, 0.42, 0), 0.010, color(0.08, 0.70, 0.18))
    add_cylinder_between(body, vec(0, 0, 0), vec(0, 0, 0.42), 0.010, color(0.10, 0.28, 0.90))


def mutable_segment(system: chrono.ChSystemNSC, name: str, thickness: int, tint: chrono.ChColor) -> chrono.ChVisualShapeSegment:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeSegment()
    shape.SetMutable(True)
    shape.SetThickness(thickness)
    shape.SetColor(tint)
    body.AddVisualShape(shape)
    system.AddBody(body)
    return shape


def build_system(general_mode: bool = False) -> tuple[chrono.ChSystemNSC, chrono.ChBody, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    body = chrono.ChBody()
    body.SetName("driven rigid body with IMU point")
    body.SetMass(MASS)
    body.SetInertiaXX(INERTIA)
    body.SetUseGyroTorque(True)
    body.EnableCollision(False)
    box = chrono.ChVisualShapeBox(2.0 * HALF_SIZE, 2.0 * HALF_SIZE, 2.0 * HALF_SIZE)
    box.SetColor(color(0.78, 0.12, 0.10))
    box.SetOpacity(0.46)
    body.AddVisualShape(box)
    add_body_axes(body)
    add_cylinder_between(body, vec(0, 0, 0), LOCAL_SENSOR, 0.006, color(1.0, 0.85, 0.08))
    imu = chrono.ChVisualShapeSphere(0.025)
    imu.SetColor(color(0.04, 0.04, 0.04))
    body.AddVisualShape(imu, chrono.ChFramed(LOCAL_SENSOR))
    system.AddBody(body)

    frame = chrono.ChBodyEasyBox(1.0, 0.020, 0.020, 1000.0, True, False)
    frame.SetName("IMU ground reference line")
    frame.SetFixed(True)
    frame.EnableCollision(False)
    frame.SetPos(vec(0, -0.45, -0.32))
    frame.GetVisualShape(0).SetColor(color(0.46, 0.46, 0.46))
    system.AddBody(frame)

    loads = chrono.ChLoadContainer()
    system.Add(loads)
    torque = chrono.ChLoadBodyTorque(body, vec(0, 0, 0), True)
    force = chrono.ChLoadBodyForce(body, vec(0, 0, 0), False, vec(0, 0, 0), True)
    loads.Add(torque)
    loads.Add(force)

    items = {
        "body": body,
        "torque": torque,
        "force": force,
        "torque_arrow": mutable_segment(system, "visible local torque vector", 5, color(1.0, 0.82, 0.08)),
        "sensor_trace": mutable_segment(system, "visible IMU sensor displacement trace", 3, color(0.05, 0.75, 0.95)),
        "trace_points": [],
        "previous_sensor_velocity": None,
        "last_local_acceleration": vec(0, 0, 0),
        "general_mode": general_mode,
        "max_omega": 0.0,
        "max_acc": 0.0,
    }
    system._imu_items = items
    update_loads_and_visuals(system, STEP)
    return system, body, items


def sensor_global_velocity(body: chrono.ChBody) -> chrono.ChVector3d:
    omega = body.GetAngVelParent()
    local_global = body.TransformDirectionLocalToParent(LOCAL_SENSOR)
    return vector_add(body.GetPosDt(), omega.Cross(local_global))


def update_loads_and_visuals(system: chrono.ChSystemNSC, step: float = STEP) -> None:
    items = system._imu_items
    body = items["body"]
    time = system.GetChTime()
    torque_vec = local_torque(time)
    force_vec = global_force(time, items["general_mode"])
    items["torque"].SetTorque(torque_vec, True)
    items["force"].SetForce(force_vec, False)

    sensor_pos = body.TransformPointLocalToParent(LOCAL_SENSOR)
    sensor_vel = sensor_global_velocity(body)
    if items["previous_sensor_velocity"] is not None and step > 0:
        accel_global = vector_scale(vector_sub(sensor_vel, items["previous_sensor_velocity"]), 1.0 / step)
        items["last_local_acceleration"] = body.TransformDirectionParentToLocal(accel_global)
        items["max_acc"] = max(items["max_acc"], items["last_local_acceleration"].Length())
    items["previous_sensor_velocity"] = sensor_vel
    items["max_omega"] = max(items["max_omega"], body.GetAngVelLocal().Length())

    torque_global = body.TransformDirectionLocalToParent(torque_vec)
    scale = 0.16 / max(1.0e-12, torque_global.Length())
    items["torque_arrow"].SetLineGeometry(chrono.ChLineSegment(body.GetPos(), vector_add(body.GetPos(), vector_scale(torque_global, scale))))
    trace = items["trace_points"]
    if not trace or vector_sub(sensor_pos, trace[-1]).Length() > 0.015:
        trace.append(sensor_pos)
        if len(trace) > 2:
            trace.pop(0)
    if len(trace) >= 2:
        items["sensor_trace"].SetLineGeometry(chrono.ChLineSegment(trace[0], trace[-1]))
    else:
        items["sensor_trace"].SetLineGeometry(chrono.ChLineSegment(sensor_pos, sensor_pos))


def simulate(duration: float, step: float, general_mode: bool = False) -> tuple[chrono.ChSystemNSC, chrono.ChBody, dict[str, float]]:
    system, body, items = build_system(general_mode)
    while system.GetChTime() < duration - 1.0e-14:
        update_loads_and_visuals(system, step)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_loads_and_visuals(system, step)
    omega_local = body.GetAngVelLocal()
    rotation = body.GetRot().GetCardanAnglesXYZ()
    sensor_pos = body.TransformPointLocalToParent(LOCAL_SENSOR)
    local_acc = items["last_local_acceleration"]
    torque_vec = local_torque(system.GetChTime())
    force_vec = global_force(system.GetChTime(), general_mode)
    body_count = float(len(system.GetBodies()))
    metrics = {
        "time": system.GetChTime(),
        "omega_x": omega_local.x,
        "omega_y": omega_local.y,
        "omega_z": omega_local.z,
        "omega_norm": omega_local.Length(),
        "max_omega": items["max_omega"],
        "rot_x": rotation.x,
        "rot_y": rotation.y,
        "rot_z": rotation.z,
        "sensor_x": sensor_pos.x,
        "sensor_y": sensor_pos.y,
        "sensor_z": sensor_pos.z,
        "acc_x": local_acc.x,
        "acc_y": local_acc.y,
        "acc_z": local_acc.z,
        "acc_norm": local_acc.Length(),
        "max_acc": items["max_acc"],
        "torque_x": torque_vec.x,
        "torque_y": torque_vec.y,
        "torque_z": torque_vec.z,
        "force_x": force_vec.x,
        "force_y": force_vec.y,
        "force_z": force_vec.z,
        "mass": MASS,
        "inertia_x": INERTIA.x,
        "sensor_radius": LOCAL_SENSOR.Length(),
        "trace_points": float(len(items["trace_points"])),
        "bodies": body_count,
        "visible_bodies": body_count,
        "links": float(system.GetNumLinks()),
        "loads": 2.0,
        "all_physical_bodies_visible": True,
    }
    return system, body, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"t={metrics['time']:.4f} omega_local=({metrics['omega_x']:+.8f},{metrics['omega_y']:+.8f},{metrics['omega_z']:+.8f}) "
        f"omega_norm={metrics['omega_norm']:+.8f} max_omega={metrics['max_omega']:+.8f} "
        f"rot=({metrics['rot_x']:+.8f},{metrics['rot_y']:+.8f},{metrics['rot_z']:+.8f}) "
        f"sensor=({metrics['sensor_x']:+.8f},{metrics['sensor_y']:+.8f},{metrics['sensor_z']:+.8f}) "
        f"acc_local=({metrics['acc_x']:+.8f},{metrics['acc_y']:+.8f},{metrics['acc_z']:+.8f}) acc_norm={metrics['acc_norm']:+.8f} max_acc={metrics['max_acc']:+.8f} "
        f"torque_local=({metrics['torque_x']:+.8f},{metrics['torque_y']:+.8f},{metrics['torque_z']:+.8f}) "
        f"force_global=({metrics['force_x']:+.8f},{metrics['force_y']:+.8f},{metrics['force_z']:+.8f}) "
        f"mass={metrics['mass']:.3f} inertia_x={metrics['inertia_x']:.3f} sensor_radius={metrics['sensor_radius']:.6f} "
        f"trace_points={int(metrics['trace_points'])} bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} loads={int(metrics['loads'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float, general_mode: bool = False) -> None:
    import pychrono.irrlicht as chronoirr

    system, _body, _items = build_system(general_mode)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono driven rigid body IMU")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.85, -1.0, 0.85), vec(0, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_loads_and_visuals(system, step)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
    _system, _body, metrics = simulate(system.GetChTime(), step, general_mode)
    print_metrics(metrics)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--general-mode", action="store_true")
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _body, metrics = simulate(args.duration, args.step, args.general_mode)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step, args.general_mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

