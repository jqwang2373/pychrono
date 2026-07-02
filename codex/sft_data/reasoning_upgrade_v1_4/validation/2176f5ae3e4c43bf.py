import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh


STEP = 0.002
THROTTLE = 0.30


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def clamp(value, lo=-1.0, hi=1.0):
    return max(lo, min(hi, value))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def build_system():
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    hmmwv = veh.HMMWV_Full()
    hmmwv.SetContactMethod(chrono.ChContactMethod_SMC)
    hmmwv.SetChassisFixed(False)
    hmmwv.SetInitPosition(chrono.ChCoordsysd(vec(-75, 0, 0.5), chrono.QUNIT))
    hmmwv.SetEngineType(veh.EngineModelType_SHAFTS)
    hmmwv.SetTransmissionType(veh.TransmissionModelType_AUTOMATIC_SHAFTS)
    hmmwv.SetDriveType(veh.DrivelineTypeWV_RWD)
    hmmwv.SetSteeringType(veh.SteeringTypeWV_PITMAN_ARM)
    hmmwv.SetTireType(veh.TireModelType_TMEASY)
    hmmwv.SetTireStepSize(STEP)
    hmmwv.Initialize()
    hmmwv.SetChassisVisualizationType(chrono.VisualizationType_PRIMITIVES)
    hmmwv.SetSuspensionVisualizationType(chrono.VisualizationType_PRIMITIVES)
    hmmwv.SetSteeringVisualizationType(chrono.VisualizationType_PRIMITIVES)
    hmmwv.SetWheelVisualizationType(chrono.VisualizationType_NONE)
    hmmwv.SetTireVisualizationType(chrono.VisualizationType_PRIMITIVES)

    system = hmmwv.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    material_data = chrono.ChContactMaterialData()
    material_data.mu = 0.8
    material_data.cr = 0.01
    material_data.Y = 2.0e7
    patch_mat = material_data.CreateMaterial(system.GetContactMethod())
    terrain = veh.RigidTerrain(system)
    patch = terrain.AddPatch(patch_mat, chrono.CSYSNORM, 200, 200)
    patch.SetColor(chrono.ChColor(1, 1, 1))
    terrain.Initialize()

    path = veh.CirclePath(vec(-75, 0, 0.6), 20.0, 40.0, True, 10)
    controller = veh.ChPathSteeringController(path)
    controller.SetLookAheadDistance(5.0)
    controller.SetGains(0.8, 0.0, 0.0)
    return system, {"hmmwv": hmmwv, "terrain": terrain, "path": path, "controller": controller}


def run_no_vis(duration, step):
    system, items = build_system()
    controller_output = 0.0
    max_abs_steering = 0.0
    max_sentinel_gap = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration - 1e-14:
        time = system.GetChTime()
        inputs = veh.DriverInputs()
        inputs.m_steering = clamp(controller_output)
        inputs.m_throttle = THROTTLE
        inputs.m_braking = 0.0
        items["terrain"].Synchronize(time)
        items["hmmwv"].Synchronize(time, inputs, items["terrain"])
        controller_output = items["controller"].Advance(items["hmmwv"].GetRefFrame(), time, min(step, duration - time))
        items["terrain"].Advance(min(step, duration - time))
        items["hmmwv"].Advance(min(step, duration - time))
        max_abs_steering = max(max_abs_steering, abs(inputs.m_steering))
        max_speed = max(max_speed, abs(items["hmmwv"].GetVehicle().GetSpeed()))
        max_sentinel_gap = max(max_sentinel_gap, norm(items["controller"].GetTargetLocation() - items["controller"].GetSentinelLocation()))

    vehicle = items["hmmwv"].GetVehicle()
    pos = vehicle.GetPos()
    print(
        f"t={system.GetChTime():.4f} path=CirclePath radius=20.0 turns=40.0 points={items['path'].GetNumPoints()} "
        f"pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} "
        f"steering={clamp(controller_output):+.6f} max_abs_steering={max_abs_steering:+.6f} throttle={THROTTLE:+.6f} "
        f"sentinel_target_gap={norm(items['controller'].GetTargetLocation() - items['controller'].GetSentinelLocation()):+.6f} "
        f"max_sentinel_target_gap={max_sentinel_gap:+.6f} lookahead=5.0 gains=(0.8,0,0)"
    )


def run_visual(duration, step):
    import pychrono.vehicle as veh_vis

    system, items = build_system()
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono HMMWV circle steering controller")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0, 0, 1.75), 6.0, 0.5)
    vis.Initialize()
    vis.AddLightDirectional()
    vis.AddSkyBox()
    vis.AttachVehicle(items["hmmwv"].GetVehicle())
    controller_output = 0.0
    while vis.Run() and system.GetChTime() < duration:
        time = system.GetChTime()
        inputs = veh.DriverInputs()
        inputs.m_steering = clamp(controller_output)
        inputs.m_throttle = THROTTLE
        inputs.m_braking = 0.0
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        items["terrain"].Synchronize(time)
        items["hmmwv"].Synchronize(time, inputs, items["terrain"])
        controller_output = items["controller"].Advance(items["hmmwv"].GetRefFrame(), time, step)
        items["terrain"].Advance(step)
        items["hmmwv"].Advance(step)
        vis.Synchronize(time, inputs)
        vis.Advance(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
