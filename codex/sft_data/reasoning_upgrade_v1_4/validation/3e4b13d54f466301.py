import argparse
import json
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh


STEP = 0.002


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def make_inputs(throttle, steering, braking):
    inputs = veh.DriverInputs()
    inputs.m_throttle = throttle
    inputs.m_steering = steering
    inputs.m_braking = braking
    return inputs


def build_system():
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    vehicle_file = veh.GetVehicleDataFile("hmmwv/vehicle/HMMWV_Vehicle.json")
    engine_file = veh.GetVehicleDataFile("hmmwv/powertrain/HMMWV_EngineShafts.json")
    transmission_file = veh.GetVehicleDataFile("hmmwv/powertrain/HMMWV_AutomaticTransmissionShafts.json")
    tire_file = veh.GetVehicleDataFile("hmmwv/tire/HMMWV_Pac02Tire.json")
    terrain_file = veh.GetVehicleDataFile("terrain/RigidPlane.json")

    vehicle = veh.WheeledVehicle(vehicle_file, chrono.ChContactMethod_NSC)
    vehicle.Initialize(chrono.ChCoordsysd(vec(0, 0, 0.5), chrono.QUNIT))
    vehicle.SetChassisVisualizationType(chrono.VisualizationType_PRIMITIVES)
    vehicle.SetChassisRearVisualizationType(chrono.VisualizationType_PRIMITIVES)
    vehicle.SetSuspensionVisualizationType(chrono.VisualizationType_PRIMITIVES)
    vehicle.SetSteeringVisualizationType(chrono.VisualizationType_PRIMITIVES)
    vehicle.SetWheelVisualizationType(chrono.VisualizationType_NONE)

    engine = veh.ReadEngineJSON(engine_file)
    transmission = veh.ReadTransmissionJSON(transmission_file)
    vehicle.InitializePowertrain(veh.ChPowertrainAssembly(engine, transmission))
    tire_count = 0
    tire_model = "Pac02 JSON"
    tire_fallback_reason = "none"
    try:
        for axle in vehicle.GetAxles():
            for wheel in axle.GetWheels():
                tire = veh.ReadTireJSON(tire_file)
                vehicle.InitializeTire(tire, wheel, chrono.VisualizationType_MESH)
                tire_count += 1
    except RuntimeError as exc:
        tire_count = 0
        tire_model = "HMMWV_TMeasyTire fallback"
        tire_fallback_reason = str(exc).splitlines()[0][:120]
        for axle in vehicle.GetAxles():
            for wheel in axle.GetWheels():
                tire = veh.HMMWV_TMeasyTire("hmmwv_tmeasy_fallback")
                vehicle.InitializeTire(tire, wheel, chrono.VisualizationType_PRIMITIVES)
                tire_count += 1

    vehicle.GetSystem().SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    terrain = veh.RigidTerrain(vehicle.GetSystem(), terrain_file)
    terrain.Initialize()
    component_json = vehicle.ExportComponentList()
    try:
        component_data = json.loads(component_json)
        component_count = len(component_data) if isinstance(component_data, list) else len(component_data.keys())
    except Exception:
        component_count = len(component_json)
    return vehicle.GetSystem(), {
        "vehicle": vehicle,
        "terrain": terrain,
        "tire_count": tire_count,
        "component_json_len": len(component_json),
        "component_count": component_count,
        "tire_model": tire_model,
        "tire_fallback_reason": tire_fallback_reason,
    }


def run_no_vis(duration, step, throttle, steering, braking):
    system, items = build_system()
    inputs = make_inputs(throttle, steering, braking)
    max_speed = 0.0
    while items["vehicle"].GetSystem().GetChTime() < duration - 1e-14:
        dt = min(step, duration - items["vehicle"].GetSystem().GetChTime())
        time = items["vehicle"].GetSystem().GetChTime()
        items["vehicle"].Synchronize(time, inputs, items["terrain"])
        items["terrain"].Synchronize(time)
        items["vehicle"].Advance(dt)
        items["terrain"].Advance(dt)
        max_speed = max(max_speed, abs(items["vehicle"].GetSpeed()))
    pos = items["vehicle"].GetPos()
    print(
        f"t={items['vehicle'].GetSystem().GetChTime():.4f} vehicle_json=HMMWV_Vehicle.json tires={items['tire_count']} "
        f"component_json_len={items['component_json_len']} component_count={items['component_count']} "
        f"pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={items['vehicle'].GetSpeed():+.6f} max_speed={max_speed:+.6f} "
        f"throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f} "
        f"engine_json=HMMWV_EngineShafts transmission_json=HMMWV_AutomaticTransmissionShafts tire_json=HMMWV_Pac02Tire "
        f"tire_model={items['tire_model']} tire_fallback_reason={items['tire_fallback_reason']}"
    )


def run_visual(duration, step, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system()
    inputs = make_inputs(throttle, steering, braking)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono wheeled vehicle from JSON")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0, 0, 1.75), 6.0, 0.5)
    vis.Initialize()
    vis.AddLightDirectional()
    vis.AddSkyBox()
    vis.AttachVehicle(items["vehicle"])
    while vis.Run() and items["vehicle"].GetSystem().GetChTime() < duration:
        time = items["vehicle"].GetSystem().GetChTime()
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        items["vehicle"].Synchronize(time, inputs, items["terrain"])
        items["terrain"].Synchronize(time)
        items["vehicle"].Advance(step)
        items["terrain"].Advance(step)
        vis.Synchronize(time, inputs)
        vis.Advance(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--throttle", type=float, default=0.25)
    parser.add_argument("--steering", type=float, default=0.04)
    parser.add_argument("--braking", type=float, default=0.0)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.throttle, args.steering, args.braking)
    else:
        run_visual(args.duration, args.step, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()
