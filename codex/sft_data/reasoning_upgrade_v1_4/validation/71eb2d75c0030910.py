import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "nl2api_precise"

import pychrono.sensor as sens
import pychrono.vehicle as veh


STEP = 1.0e-3
UPDATE_RATE = 10.0
GPS_REFERENCE = chrono.ChVector3d(-89.400, 43.070, 260.0)
TERRAIN_LENGTH = 100.0
TERRAIN_WIDTH = 100.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def make_inputs(throttle, steering, braking):
    inputs = veh.DriverInputs()
    inputs.m_throttle = throttle
    inputs.m_steering = steering
    inputs.m_braking = braking
    return inputs


def build_system(throttle=0.22, steering=0.02, braking=0.0):
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    hmmwv = veh.HMMWV_Full()
    hmmwv.SetContactMethod(chrono.ChContactMethod_NSC)
    hmmwv.SetChassisCollisionType(veh.CollisionType_NONE)
    hmmwv.SetChassisFixed(False)
    hmmwv.SetInitPosition(chrono.ChCoordsysd(vec(0, 0, 0.5), chrono.QUNIT))
    hmmwv.SetTireType(veh.TireModelType_TMEASY)
    hmmwv.SetTireStepSize(STEP)
    hmmwv.Initialize()
    hmmwv.SetChassisVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetSuspensionVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetSteeringVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetWheelVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetTireVisualizationType(chrono.VisualizationType_MESH)
    system = hmmwv.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    patch_mat = chrono.ChContactMaterialNSC()
    patch_mat.SetFriction(0.9)
    patch_mat.SetRestitution(0.01)
    terrain = veh.RigidTerrain(system)
    patch = terrain.AddPatch(patch_mat, chrono.ChCoordsysd(vec(0, 0, 0), chrono.QUNIT), TERRAIN_LENGTH, TERRAIN_WIDTH)
    patch.SetColor(chrono.ChColor(0.8, 0.8, 0.5))
    terrain.Initialize()

    manager = sens.ChSensorManager(system)
    offset_pose = chrono.ChFramed(vec(-8, 0, 1), chrono.QuatFromAngleAxis(0, vec(0, 1, 0)))
    imu = sens.ChAccelerometerSensor(hmmwv.GetChassisBody(), UPDATE_RATE, offset_pose, sens.ChNoiseNone())
    imu.SetName("HMMWV accelerometer")
    imu.SetLag(0)
    imu.SetCollectionWindow(0)
    imu.PushFilter(sens.ChFilterAccelAccess())
    manager.AddSensor(imu)

    gps = sens.ChGPSSensor(hmmwv.GetChassisBody(), UPDATE_RATE, offset_pose, GPS_REFERENCE, sens.ChNoiseNone())
    gps.SetName("HMMWV GPS")
    gps.SetLag(0)
    gps.SetCollectionWindow(0)
    gps.PushFilter(sens.ChFilterGPSAccess())
    manager.AddSensor(gps)
    return system, hmmwv, terrain, manager, imu, gps, make_inputs(throttle, steering, braking)


def step_modules(system, vehicle, terrain, inputs, step):
    time = system.GetChTime()
    terrain.Synchronize(time)
    vehicle.Synchronize(time, inputs, terrain)
    terrain.Advance(step)
    vehicle.Advance(step)


def simulate(duration, step, throttle, steering, braking):
    system, hmmwv, terrain, manager, imu, gps, inputs = build_system(throttle, steering, braking)
    accel_frames = 0
    gps_frames = 0
    max_accel_norm = 0.0
    last_accel = None
    last_gps = None
    max_speed = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        manager.Update()
        accel_buffer = imu.GetMostRecentAccelBuffer()
        if accel_buffer.HasData():
            data = accel_buffer.GetAccelData()
            flat = data.reshape(-1)
            last_accel = flat[:3]
            max_accel_norm = max(max_accel_norm, math.sqrt(sum(float(v) * float(v) for v in last_accel)))
            accel_frames += 1
        gps_buffer = gps.GetMostRecentGPSBuffer()
        if gps_buffer.HasData():
            last_gps = gps_buffer.GetGPSData().reshape(-1)[:3]
            gps_frames += 1
        step_modules(system, hmmwv, terrain, inputs, min(step, duration - system.GetChTime()))
        max_speed = max(max_speed, abs(hmmwv.GetVehicle().GetSpeed()))
    manager.Update()
    return system, hmmwv, terrain, manager, imu, gps, inputs, accel_frames, gps_frames, max_accel_norm, last_accel, last_gps, max_speed


def format_array(value, width=3):
    if value is None:
        return "(" + ",".join("nan" for _ in range(width)) + ")"
    return "(" + ",".join(f"{float(value[i]):+.8f}" for i in range(width)) + ")"


def print_state(system, hmmwv, terrain, manager, imu, gps, inputs, accel_frames, gps_frames, max_accel_norm, last_accel, last_gps, max_speed):
    pos = hmmwv.GetVehicle().GetPos()
    print(
        f"t={system.GetChTime():.4f} model=HMMWV_Full mass={hmmwv.GetVehicle().GetMass():+.6f} "
        f"pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) speed={hmmwv.GetVehicle().GetSpeed():+.8f} max_speed={max_speed:+.8f} "
        f"accel_frames={accel_frames} gps_frames={gps_frames} last_accel={format_array(last_accel)} last_gps={format_array(last_gps)} "
        f"max_accel_norm={max_accel_norm:+.8f} gps_reference=({GPS_REFERENCE.x:+.3f},{GPS_REFERENCE.y:+.3f},{GPS_REFERENCE.z:+.3f}) "
        f"throttle={inputs.m_throttle:+.4f} steering={inputs.m_steering:+.4f} braking={inputs.m_braking:+.4f} "
        f"update_rate={UPDATE_RATE:.1f} terrain=({TERRAIN_LENGTH:.0f},{TERRAIN_WIDTH:.0f}) "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"contacts={system.GetNumContacts()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step, throttle, steering, braking):
    system, hmmwv, terrain, manager, imu, gps, inputs = build_system(throttle, steering, braking)
    while system.GetChTime() < duration:
        manager.Update()
        step_modules(system, hmmwv, terrain, inputs, step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--throttle", type=float, default=0.22)
    parser.add_argument("--steering", type=float, default=0.02)
    parser.add_argument("--braking", type=float, default=0.0)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step, args.throttle, args.steering, args.braking))
    else:
        run_visual(args.duration, args.step, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()

