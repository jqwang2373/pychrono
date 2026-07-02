import argparse

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh


STEP = 0.001


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def make_driver_inputs(throttle, steering, braking):
    inputs = veh.DriverInputs()
    inputs.m_throttle = throttle
    inputs.m_steering = steering
    inputs.m_braking = braking
    return inputs


def powertrain_from_name(name):
    if name == "shafts":
        return veh.EngineModelType_SHAFTS, veh.TransmissionModelType_AUTOMATIC_SHAFTS, "SHAFTS/AUTOMATIC_SHAFTS"
    if name == "simple":
        return veh.EngineModelType_SIMPLE, veh.TransmissionModelType_AUTOMATIC_SIMPLE_MAP, "SIMPLE/AUTOMATIC_SIMPLE_MAP"
    raise ValueError(f"unsupported powertrain {name}")


def build_system(powertrain):
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    engine_type, transmission_type, powertrain_label = powertrain_from_name(powertrain)

    hmmwv = veh.HMMWV_Full()
    hmmwv.SetContactMethod(chrono.ChContactMethod_NSC)
    hmmwv.SetChassisCollisionType(veh.CollisionType_NONE)
    hmmwv.SetChassisFixed(False)
    hmmwv.SetInitPosition(chrono.ChCoordsysd(vec(0, 0, 0.5), chrono.QUNIT))
    hmmwv.SetTireType(veh.TireModelType_TMEASY)
    hmmwv.SetTireStepSize(STEP)
    hmmwv.SetEngineType(engine_type)
    hmmwv.SetTransmissionType(transmission_type)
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
    patch = terrain.AddPatch(patch_mat, chrono.ChCoordsysd(vec(0, 0, 0), chrono.QUNIT), 100.0, 100.0)
    patch.SetColor(chrono.ChColor(0.8, 0.8, 0.5))
    terrain.Initialize()
    return system, {"hmmwv": hmmwv, "terrain": terrain, "powertrain_label": powertrain_label}


def advance_vehicle(system, items, inputs, step):
    time = system.GetChTime()
    items["terrain"].Synchronize(time)
    items["hmmwv"].Synchronize(time, inputs, items["terrain"])
    items["terrain"].Advance(step)
    items["hmmwv"].Advance(step)


def run_no_vis(duration, step, powertrain, throttle, steering, braking):
    system, items = build_system(powertrain)
    inputs = make_driver_inputs(throttle, steering, braking)
    max_speed = 0.0
    while system.GetChTime() < duration - 1e-14:
        advance_vehicle(system, items, inputs, min(step, duration - system.GetChTime()))
        max_speed = max(max_speed, abs(items["hmmwv"].GetVehicle().GetSpeed()))

    vehicle = items["hmmwv"].GetVehicle()
    pos = vehicle.GetPos()
    print(
        f"t={system.GetChTime():.4f} powertrain={items['powertrain_label']} mass={vehicle.GetMass():+.6f} "
        f"pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} "
        f"throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f} "
        f"tire_model=TMEASY terrain_friction=0.9 contact=NSC step={step:.4f}"
    )


def run_visual(duration, step, powertrain, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system(powertrain)
    inputs = make_driver_inputs(throttle, steering, braking)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono HMMWV powertrain choice")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(-3.0, 0.0, 1.1), 6.0, 0.5)
    vis.Initialize()
    vis.AddLightDirectional()
    vis.AddSkyBox()
    vis.AttachVehicle(items["hmmwv"].GetVehicle())
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        advance_vehicle(system, items, inputs, step)
        vis.Synchronize(system.GetChTime(), inputs)
        vis.Advance(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--powertrain", choices=["shafts", "simple"], default="shafts")
    parser.add_argument("--throttle", type=float, default=0.4)
    parser.add_argument("--steering", type=float, default=0.05)
    parser.add_argument("--braking", type=float, default=0.0)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.powertrain, args.throttle, args.steering, args.braking)
    else:
        run_visual(args.duration, args.step, args.powertrain, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()
