import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh


STEP = 0.002
TARGET_SPEED = 12.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def vector_norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def build_system(target_speed):
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")

    hmmwv = veh.HMMWV_Full()
    hmmwv.SetContactMethod(chrono.ChContactMethod_SMC)
    hmmwv.SetChassisFixed(False)
    hmmwv.SetInitPosition(chrono.ChCoordsysd(vec(-50, 0, 0.7), chrono.QUNIT))
    hmmwv.SetEngineType(veh.EngineModelType_SHAFTS)
    hmmwv.SetTransmissionType(veh.TransmissionModelType_AUTOMATIC_SHAFTS)
    hmmwv.SetDriveType(veh.DrivelineTypeWV_AWD)
    hmmwv.SetSteeringType(veh.SteeringTypeWV_PITMAN_ARM)
    hmmwv.SetTireType(veh.TireModelType_TMEASY)
    hmmwv.SetTireStepSize(0.001)
    hmmwv.Initialize()
    hmmwv.SetChassisVisualizationType(chrono.VisualizationType_NONE)
    hmmwv.SetSuspensionVisualizationType(chrono.VisualizationType_PRIMITIVES)
    hmmwv.SetSteeringVisualizationType(chrono.VisualizationType_PRIMITIVES)
    hmmwv.SetWheelVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetTireVisualizationType(chrono.VisualizationType_MESH)

    system = hmmwv.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    terrain = veh.RigidTerrain(system)
    patch_mat = chrono.ChContactMaterialSMC()
    patch_mat.SetFriction(0.9)
    patch_mat.SetRestitution(0.01)
    patch_mat.SetYoungModulus(2.0e7)
    patch = terrain.AddPatch(patch_mat, chrono.CSYSNORM, 300, 50)
    patch.SetColor(chrono.ChColor(0.8, 0.8, 0.5))
    terrain.Initialize()

    path = veh.DoubleLaneChangePath(vec(-50, 0, 0.7), 13.5, 4.0, 11.0, 50.0, True)
    driver = veh.ChPathFollowerDriver(hmmwv.GetVehicle(), path, "double_lane_change", target_speed)
    driver.GetSteeringController().SetLookAheadDistance(5.0)
    driver.GetSteeringController().SetGains(0.8, 0.0, 0.0)
    driver.GetSpeedController().SetGains(0.4, 0.0, 0.0)
    driver.Initialize()

    return system, {"hmmwv": hmmwv, "terrain": terrain, "driver": driver, "path": path}


def step_modules(system, items, step):
    time = system.GetChTime()
    driver = items["driver"]
    terrain = items["terrain"]
    hmmwv = items["hmmwv"]
    driver.Synchronize(time)
    terrain.Synchronize(time)
    hmmwv.Synchronize(time, driver.GetInputs(), terrain)
    driver.Advance(step)
    terrain.Advance(step)
    hmmwv.Advance(step)


def run_no_vis(duration, step, target_speed):
    system, items = build_system(target_speed)
    max_abs_steering = 0.0
    max_throttle = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration - 1e-14:
        step_modules(system, items, min(step, duration - system.GetChTime()))
        inputs = items["driver"].GetInputs()
        max_abs_steering = max(max_abs_steering, abs(inputs.m_steering))
        max_throttle = max(max_throttle, inputs.m_throttle)
        max_speed = max(max_speed, abs(items["hmmwv"].GetVehicle().GetSpeed()))

    vehicle = items["hmmwv"].GetVehicle()
    inputs = items["driver"].GetInputs()
    pos = vehicle.GetPos()
    sentinel = items["driver"].GetSteeringController().GetSentinelLocation()
    target = items["driver"].GetSteeringController().GetTargetLocation()
    sentinel_target_gap = vector_norm(target - sentinel)
    print(
        f"t={system.GetChTime():.4f} mass={vehicle.GetMass():+.6f} pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} target_speed={target_speed:+.6f} "
        f"throttle={inputs.m_throttle:+.6f} max_throttle={max_throttle:+.6f} steering={inputs.m_steering:+.6f} "
        f"max_abs_steering={max_abs_steering:+.6f} sentinel_target_gap={sentinel_target_gap:+.6f} "
        f"path=DoubleLaneChangePath lookahead=5.0 steering_gains=(0.8,0,0) speed_gains=(0.4,0,0)"
    )


def run_visual(duration, step, target_speed):
    system, items = build_system(target_speed)
    import pychrono.vehicle as veh_vis

    hmmwv = items["hmmwv"]
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono HMMWV path follower")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0, 0, 1.75), 6.0, 0.5)
    vis.Initialize()
    vis.AddLightDirectional()
    vis.AddSkyBox()
    vis.AttachVehicle(hmmwv.GetVehicle())
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        step_modules(system, items, step)
        vis.Synchronize(system.GetChTime(), items["driver"].GetInputs())
        vis.Advance(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--target-speed", type=float, default=TARGET_SPEED)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.target_speed)
    else:
        run_visual(args.duration, args.step, args.target_speed)


if __name__ == "__main__":
    main()
