import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh


STEP = 0.001
MAX_MOTOR_VOLTAGE_RATIO = 0.16
STALL_TORQUE = 0.3
ROLLING_RESISTANCE = 0.06


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def build_driver(vehicle):
    entries = veh.vector_Entry(
        [
            veh.DataDriverEntry(0.0, 0.0, 0.0, 0.0),
            veh.DataDriverEntry(0.1, 1.0, 0.0, 0.0),
            veh.DataDriverEntry(0.5, 1.0, 0.7, 0.0),
        ]
    )
    driver = veh.ChDataDriver(vehicle, entries)
    driver.Initialize()
    return driver


def build_system():
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    car = veh.ARTcar()
    car.SetContactMethod(chrono.ChContactMethod_NSC)
    car.SetChassisCollisionType(veh.CollisionType_NONE)
    car.SetChassisFixed(False)
    car.SetInitPosition(chrono.ChCoordsysd(vec(0, 0, 0.5), chrono.QUNIT))
    car.SetTireType(veh.TireModelType_TMEASY)
    car.SetTireStepSize(STEP)
    car.SetMaxMotorVoltageRatio(MAX_MOTOR_VOLTAGE_RATIO)
    car.SetStallTorque(STALL_TORQUE)
    car.SetTireRollingResistance(ROLLING_RESISTANCE)
    car.Initialize()
    car.SetChassisVisualizationType(chrono.VisualizationType_PRIMITIVES)
    car.SetSuspensionVisualizationType(chrono.VisualizationType_PRIMITIVES)
    car.SetSteeringVisualizationType(chrono.VisualizationType_PRIMITIVES)
    car.SetWheelVisualizationType(chrono.VisualizationType_PRIMITIVES)
    car.SetTireVisualizationType(chrono.VisualizationType_PRIMITIVES)

    system = car.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    patch_mat = chrono.ChContactMaterialNSC()
    patch_mat.SetFriction(0.9)
    patch_mat.SetRestitution(0.01)
    terrain = veh.RigidTerrain(system)
    patch = terrain.AddPatch(patch_mat, chrono.ChCoordsysd(vec(0, 0, 0), chrono.QUNIT), 100.0, 100.0)
    patch.SetColor(chrono.ChColor(0.8, 0.8, 0.5))
    terrain.Initialize()
    driver = build_driver(car.GetVehicle())
    return system, {"vehicle": car, "terrain": terrain, "driver": driver}


def step_modules(system, items, step):
    time = system.GetChTime()
    driver = items["driver"]
    terrain = items["terrain"]
    car = items["vehicle"]
    inputs = driver.GetInputs()
    driver.Synchronize(time)
    terrain.Synchronize(time)
    car.Synchronize(time, inputs, terrain)
    driver.Advance(step)
    terrain.Advance(step)
    car.Advance(step)
    return inputs


def run_no_vis(duration, step):
    system, items = build_system()
    max_speed = 0.0
    min_z = items["vehicle"].GetVehicle().GetPos().z
    max_contacts = 0
    max_throttle = 0.0
    max_abs_steering = 0.0
    last_inputs = None
    while system.GetChTime() < duration - 1e-14:
        last_inputs = step_modules(system, items, min(step, duration - system.GetChTime()))
        vehicle = items["vehicle"].GetVehicle()
        max_speed = max(max_speed, abs(vehicle.GetSpeed()))
        min_z = min(min_z, vehicle.GetPos().z)
        max_contacts = max(max_contacts, system.GetNumContacts())
        max_throttle = max(max_throttle, last_inputs.m_throttle)
        max_abs_steering = max(max_abs_steering, abs(last_inputs.m_steering))

    vehicle = items["vehicle"].GetVehicle()
    pos = vehicle.GetPos()
    inputs = last_inputs if last_inputs is not None else items["driver"].GetInputs()
    print(
        f"t={system.GetChTime():.4f} model=ARTcar mass={vehicle.GetMass():+.6f} "
        f"pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} min_z={min_z:+.6f} "
        f"throttle={inputs.m_throttle:+.6f} max_throttle={max_throttle:+.6f} steering={inputs.m_steering:+.6f} max_abs_steering={max_abs_steering:+.6f} braking={inputs.m_braking:+.6f} "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} data_driver_entries=3 max_motor_voltage_ratio={MAX_MOTOR_VOLTAGE_RATIO:+.6f} "
        f"stall_torque={STALL_TORQUE:+.6f} rolling_resistance={ROLLING_RESISTANCE:+.6f} contact=NSC tire=TMEASY terrain=(100x100)"
    )


def run_visual(duration, step):
    import pychrono.vehicle as veh_vis

    system, items = build_system()
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono ARTcar data-driver motor demo")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0.0, 0.0, 0.2), 6.0, 0.5)
    vis.Initialize()
    vis.AddLightDirectional()
    vis.AddSkyBox()
    vis.AttachVehicle(items["vehicle"].GetVehicle())
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        inputs = step_modules(system, items, step)
        vis.Synchronize(system.GetChTime(), inputs)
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
