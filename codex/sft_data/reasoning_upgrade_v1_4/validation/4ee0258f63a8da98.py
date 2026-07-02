import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh


STEP = 0.002


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def distance(a, b):
    d = a - b
    return math.sqrt(d.x * d.x + d.y * d.y + d.z * d.z)


def make_inputs(throttle, steering, braking):
    inputs = veh.DriverInputs()
    inputs.m_throttle = throttle
    inputs.m_steering = steering
    inputs.m_braking = braking
    return inputs


def build_system():
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    vehicle_file = veh.GetVehicleDataFile("sedan/vehicle/Sedan_Vehicle.json")
    vehicle_tire_file = veh.GetVehicleDataFile("sedan/tire/Sedan_TMeasyTire.json")
    vehicle_engine_file = veh.GetVehicleDataFile("sedan/powertrain/Sedan_EngineSimpleMap.json")
    vehicle_transmission_file = veh.GetVehicleDataFile("sedan/powertrain/Sedan_AutomaticTransmissionSimpleMap.json")
    trailer_file = veh.GetVehicleDataFile("ultra_tow/UT_Trailer.json")
    trailer_tire_file = veh.GetVehicleDataFile("ultra_tow/UT_TMeasyTire.json")
    terrain_file = veh.GetVehicleDataFile("terrain/RigidPlane.json")

    vehicle = veh.WheeledVehicle(vehicle_file, chrono.ChContactMethod_NSC)
    vehicle.Initialize(chrono.ChCoordsysd(vec(0, 0, 0.5), chrono.QUNIT))
    vehicle.SetChassisVisualizationType(chrono.VisualizationType_MESH)
    vehicle.SetSuspensionVisualizationType(chrono.VisualizationType_PRIMITIVES)
    vehicle.SetSteeringVisualizationType(chrono.VisualizationType_PRIMITIVES)
    vehicle.SetWheelVisualizationType(chrono.VisualizationType_MESH)

    for axle in vehicle.GetAxles():
        tire_left = veh.TMeasyTire(vehicle_tire_file)
        vehicle.InitializeTire(tire_left, axle.m_wheels[0], chrono.VisualizationType_MESH)
        tire_right = veh.TMeasyTire(vehicle_tire_file)
        vehicle.InitializeTire(tire_right, axle.m_wheels[1], chrono.VisualizationType_MESH)

    engine = veh.ReadEngineJSON(vehicle_engine_file)
    transmission = veh.ReadTransmissionJSON(vehicle_transmission_file)
    vehicle.InitializePowertrain(veh.ChPowertrainAssembly(engine, transmission))

    trailer = veh.WheeledTrailer(vehicle.GetSystem(), trailer_file)
    trailer.Initialize(vehicle.GetChassis())
    trailer.SetChassisVisualizationType(chrono.VisualizationType_PRIMITIVES)
    trailer.SetSuspensionVisualizationType(chrono.VisualizationType_PRIMITIVES)
    trailer.SetWheelVisualizationType(chrono.VisualizationType_NONE)
    for axle in trailer.GetAxles():
        tire_left = veh.TMeasyTire(trailer_tire_file)
        trailer.InitializeTire(tire_left, axle.m_wheels[0], chrono.VisualizationType_PRIMITIVES)
        tire_right = veh.TMeasyTire(trailer_tire_file)
        trailer.InitializeTire(tire_right, axle.m_wheels[1], chrono.VisualizationType_PRIMITIVES)

    vehicle.GetSystem().SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    terrain = veh.RigidTerrain(vehicle.GetSystem(), terrain_file)
    terrain.Initialize()
    return vehicle.GetSystem(), {"vehicle": vehicle, "trailer": trailer, "terrain": terrain}


def run_no_vis(duration, step, throttle, steering, braking):
    system, items = build_system()
    inputs = make_inputs(throttle, steering, braking)
    max_speed = 0.0
    max_hitch_gap = 0.0
    while system.GetChTime() < duration - 1e-14:
        dt = min(step, duration - system.GetChTime())
        time = items["vehicle"].GetChTime()
        items["vehicle"].Synchronize(time, inputs, items["terrain"])
        items["trailer"].Synchronize(time, inputs, items["terrain"])
        items["terrain"].Synchronize(time)
        items["vehicle"].Advance(dt)
        items["trailer"].Advance(dt)
        items["terrain"].Advance(dt)
        sedan_pos = items["vehicle"].GetPos()
        trailer_pos = items["trailer"].GetChassis().GetPos()
        max_hitch_gap = max(max_hitch_gap, distance(sedan_pos, trailer_pos))
        max_speed = max(max_speed, abs(items["vehicle"].GetSpeed()))

    sedan_pos = items["vehicle"].GetPos()
    trailer_pos = items["trailer"].GetChassis().GetPos()
    print(
        f"t={items['vehicle'].GetChTime():.4f} vehicle=Sedan trailer=UltraTow axles={len(items['vehicle'].GetAxles())}+{len(items['trailer'].GetAxles())} "
        f"sedan=({sedan_pos.x:+.6f},{sedan_pos.y:+.6f},{sedan_pos.z:+.6f}) trailer=({trailer_pos.x:+.6f},{trailer_pos.y:+.6f},{trailer_pos.z:+.6f}) "
        f"hitch_distance={distance(sedan_pos,trailer_pos):+.6f} max_hitch_distance={max_hitch_gap:+.6f} "
        f"speed={items['vehicle'].GetSpeed():+.6f} max_speed={max_speed:+.6f} "
        f"throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f}"
    )


def run_visual(duration, step, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system()
    inputs = make_inputs(throttle, steering, braking)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono Sedan plus trailer")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0, 0, 1.75), 6.0, 0.5)
    vis.Initialize()
    vis.AddLightDirectional()
    vis.AddSkyBox()
    vis.AttachVehicle(items["vehicle"])
    while vis.Run() and items["vehicle"].GetChTime() < duration:
        time = items["vehicle"].GetChTime()
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        items["vehicle"].Synchronize(time, inputs, items["terrain"])
        items["trailer"].Synchronize(time, inputs, items["terrain"])
        items["terrain"].Synchronize(time)
        items["vehicle"].Advance(step)
        items["trailer"].Advance(step)
        items["terrain"].Advance(step)
        vis.Synchronize(time, inputs)
        vis.Advance(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--throttle", type=float, default=0.25)
    parser.add_argument("--steering", type=float, default=0.03)
    parser.add_argument("--braking", type=float, default=0.0)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.throttle, args.steering, args.braking)
    else:
        run_visual(args.duration, args.step, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()
