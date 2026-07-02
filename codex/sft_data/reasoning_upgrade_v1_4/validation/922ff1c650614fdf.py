import argparse

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh


STEP = 0.001
HEIGHTMAP = "terrain/height_maps/bump64.bmp"
TEXTURE = "terrain/textures/dirt.jpg"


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
    vehicle = veh.HMMWV_Full()
    vehicle.SetContactMethod(chrono.ChContactMethod_SMC)
    vehicle.SetChassisCollisionType(veh.CollisionType_NONE)
    vehicle.SetChassisFixed(False)
    vehicle.SetInitPosition(chrono.ChCoordsysd(vec(-15, 0, 1.2), chrono.QUNIT))
    vehicle.SetTireType(veh.TireModelType_RIGID)
    vehicle.SetTireStepSize(STEP)
    vehicle.Initialize()
    vehicle.SetChassisVisualizationType(chrono.VisualizationType_MESH)
    vehicle.SetSuspensionVisualizationType(chrono.VisualizationType_MESH)
    vehicle.SetSteeringVisualizationType(chrono.VisualizationType_MESH)
    vehicle.SetWheelVisualizationType(chrono.VisualizationType_MESH)
    vehicle.SetTireVisualizationType(chrono.VisualizationType_MESH)
    vehicle.GetSystem().SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    terrain = veh.SCMTerrain(vehicle.GetSystem())
    terrain.SetSoilParameters(2e6, 0, 1.1, 0, 30, 0.01, 2e8, 3e4)
    moving_patch_enabled = hasattr(terrain, "AddMovingPatch")
    if moving_patch_enabled:
        terrain.AddMovingPatch(vehicle.GetChassisBody(), vec(0, 0, 0), vec(5, 3, 1))
    terrain.SetPlotType(veh.SCMTerrain.PLOT_SINKAGE, 0, 0.1)
    terrain.Initialize(veh.GetVehicleDataFile(HEIGHTMAP), 40.0, 40.0, -1.0, 1.0, 0.02)
    terrain.SetTexture(veh.GetVehicleDataFile(TEXTURE), 6.0, 6.0)
    return vehicle.GetSystem(), {"vehicle": vehicle, "terrain": terrain, "moving_patch_enabled": moving_patch_enabled}


def step_modules(system, items, inputs, step):
    time = system.GetChTime()
    items["terrain"].Synchronize(time)
    items["vehicle"].Synchronize(time, inputs, items["terrain"])
    items["terrain"].Advance(step)
    items["vehicle"].Advance(step)


def run_no_vis(duration, step, throttle, steering, braking):
    system, items = build_system()
    inputs = make_driver_inputs(throttle, steering, braking)
    max_speed = 0.0
    min_z = items["vehicle"].GetVehicle().GetPos().z
    max_contacts = 0
    while system.GetChTime() < duration - 1e-14:
        step_modules(system, items, inputs, min(step, duration - system.GetChTime()))
        vehicle = items["vehicle"].GetVehicle()
        max_speed = max(max_speed, abs(vehicle.GetSpeed()))
        min_z = min(min_z, vehicle.GetPos().z)
        max_contacts = max(max_contacts, system.GetNumContacts())

    vehicle = items["vehicle"].GetVehicle()
    pos = vehicle.GetPos()
    sinkage_proxy = max(0.0, 1.2 - pos.z)
    print(
        f"t={system.GetChTime():.4f} model=HMMWV_Full terrain=SCMTerrain heightmap=bump64.bmp texture=dirt.jpg "
        f"pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} min_z={min_z:+.6f} "
        f"sinkage_proxy={sinkage_proxy:+.6e} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f} moving_patch_enabled={items['moving_patch_enabled']} "
        f"soil=(Kphi=2e6,Kc=0,n=1.1,coh=0,mu=30,shear=0.01,K=2e8,R=3e4) grid=(40x40,height=-1..1,delta=0.02) tire=RIGID"
    )


def run_visual(duration, step, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system()
    inputs = make_driver_inputs(throttle, steering, braking)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono HMMWV SCM hill terrain")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0.0, 0.0, 1.71), 6.0, 0.5)
    vis.Initialize()
    vis.AddLightDirectional()
    vis.AddSkyBox()
    vis.AttachVehicle(items["vehicle"].GetVehicle())
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        step_modules(system, items, inputs, step)
        vis.Synchronize(system.GetChTime(), inputs)
        vis.Advance(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--throttle", type=float, default=0.18)
    parser.add_argument("--steering", type=float, default=0.02)
    parser.add_argument("--braking", type=float, default=0.0)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.throttle, args.steering, args.braking)
    else:
        run_visual(args.duration, args.step, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()
