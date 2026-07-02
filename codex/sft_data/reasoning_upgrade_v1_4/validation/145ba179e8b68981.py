import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh


STEP = 0.002


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def make_driver_inputs(throttle, steering, braking):
    inputs = veh.DriverInputs()
    inputs.m_throttle = throttle
    inputs.m_steering = steering
    inputs.m_braking = braking
    return inputs


def build_system():
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    hmmwv = veh.HMMWV_Full()
    hmmwv.SetContactMethod(chrono.ChContactMethod_NSC)
    hmmwv.SetChassisFixed(False)
    hmmwv.SetInitPosition(chrono.ChCoordsysd(vec(-10, -2, 0.6), chrono.QUNIT))
    hmmwv.SetEngineType(veh.EngineModelType_SIMPLE)
    hmmwv.SetTransmissionType(veh.TransmissionModelType_AUTOMATIC_SIMPLE_MAP)
    hmmwv.SetDriveType(veh.DrivelineTypeWV_AWD)
    hmmwv.SetTireType(veh.TireModelType_TMEASY)
    hmmwv.SetTireStepSize(0.001)
    hmmwv.Initialize()
    hmmwv.SetChassisVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetSuspensionVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetSteeringVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetWheelVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetTireVisualizationType(chrono.VisualizationType_MESH)

    system = hmmwv.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    terrain = veh.RigidTerrain(system)

    patch1_mat = chrono.ChContactMaterialNSC()
    patch1_mat.SetFriction(0.9)
    patch1_mat.SetRestitution(0.01)
    patch1 = terrain.AddPatch(patch1_mat, chrono.ChCoordsysd(vec(-16, 0, 0), chrono.QUNIT), 32, 20)
    patch1.SetColor(chrono.ChColor(0.8, 0.8, 0.5))

    patch2_mat = chrono.ChContactMaterialNSC()
    patch2_mat.SetFriction(0.9)
    patch2_mat.SetRestitution(0.01)
    patch2 = terrain.AddPatch(patch2_mat, chrono.ChCoordsysd(vec(16, 0, 0.15), chrono.QUNIT), 32, 30)
    patch2.SetColor(chrono.ChColor(1.0, 0.5, 0.5))

    patch3_mat = chrono.ChContactMaterialNSC()
    patch3_mat.SetFriction(0.9)
    patch3_mat.SetRestitution(0.01)
    patch3 = terrain.AddPatch(
        patch3_mat,
        chrono.ChCoordsysd(vec(0, -42, 0), chrono.QUNIT),
        veh.GetVehicleDataFile("terrain/meshes/bump.obj"),
    )
    patch3.SetColor(chrono.ChColor(0.5, 0.5, 0.8))

    patch4_mat = chrono.ChContactMaterialNSC()
    patch4_mat.SetFriction(0.9)
    patch4_mat.SetRestitution(0.01)
    patch4 = terrain.AddPatch(
        patch4_mat,
        chrono.ChCoordsysd(vec(0, 42, 0), chrono.QUNIT),
        veh.GetVehicleDataFile("terrain/height_maps/bump64.bmp"),
        64.0,
        64.0,
        0.0,
        3.0,
    )
    patch4.SetColor(chrono.ChColor(0.5, 0.9, 0.5))
    terrain.Initialize()
    return system, {"hmmwv": hmmwv, "terrain": terrain, "patch_count": 4}


def advance_vehicle(system, items, inputs, step):
    time = system.GetChTime()
    items["terrain"].Synchronize(time)
    items["hmmwv"].Synchronize(time, inputs, items["terrain"])
    items["terrain"].Advance(step)
    items["hmmwv"].Advance(step)


def run_no_vis(duration, step, throttle, steering, braking):
    system, items = build_system()
    inputs = make_driver_inputs(throttle, steering, braking)
    max_speed = 0.0
    min_z = items["hmmwv"].GetVehicle().GetPos().z
    while system.GetChTime() < duration - 1e-14:
        advance_vehicle(system, items, inputs, min(step, duration - system.GetChTime()))
        vehicle = items["hmmwv"].GetVehicle()
        max_speed = max(max_speed, abs(vehicle.GetSpeed()))
        min_z = min(min_z, vehicle.GetPos().z)

    vehicle = items["hmmwv"].GetVehicle()
    pos = vehicle.GetPos()
    print(
        f"t={system.GetChTime():.4f} patch_count={items['patch_count']} mass={vehicle.GetMass():+.6f} "
        f"pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} min_z={min_z:+.6f} "
        f"throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f} "
        f"patch_types=(flat,raised,mesh,heightmap) contact=NSC tire_model=TMEASY"
    )


def run_visual(duration, step, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system()
    inputs = make_driver_inputs(throttle, steering, braking)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono HMMWV rigid multipatch terrain")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0, 0, 0.75), 6.0, 0.5)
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
    parser.add_argument("--throttle", type=float, default=0.30)
    parser.add_argument("--steering", type=float, default=0.04)
    parser.add_argument("--braking", type=float, default=0.0)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.throttle, args.steering, args.braking)
    else:
        run_visual(args.duration, args.step, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()
