import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh


STEP = 0.002
TERRAIN_LENGTH = 16.0
TERRAIN_WIDTH = 8.0
DELTA = 0.05


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


class RampSteeringDriver(veh.ChDriver):
    def __init__(self, vehicle, delay):
        super().__init__(vehicle)
        self.delay = delay

    def Synchronize(self, time):
        eff_time = time - self.delay
        if eff_time < 0:
            self.SetThrottle(0.0)
            self.SetSteering(0.0)
            self.SetBraking(0.0)
            return
        if eff_time > 0.2:
            self.SetThrottle(0.7)
        else:
            self.SetThrottle(3.5 * eff_time)
        if eff_time < 2:
            self.SetSteering(0.0)
        else:
            self.SetSteering(0.6 * math.sin(2.0 * math.pi * (eff_time - 2.0) / 6.0))
        self.SetBraking(0.0)


def build_system(delay):
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    hmmwv = veh.HMMWV_Full()
    hmmwv.SetContactMethod(chrono.ChContactMethod_SMC)
    hmmwv.SetInitPosition(chrono.ChCoordsysd(vec(-5, -2, 0.6), chrono.QUNIT))
    hmmwv.SetEngineType(veh.EngineModelType_SHAFTS)
    hmmwv.SetTransmissionType(veh.TransmissionModelType_AUTOMATIC_SHAFTS)
    hmmwv.SetDriveType(veh.DrivelineTypeWV_AWD)
    hmmwv.SetTireType(veh.TireModelType_RIGID)
    hmmwv.Initialize()
    hmmwv.SetChassisVisualizationType(chrono.VisualizationType_NONE)
    hmmwv.SetSuspensionVisualizationType(chrono.VisualizationType_PRIMITIVES)
    hmmwv.SetSteeringVisualizationType(chrono.VisualizationType_PRIMITIVES)
    hmmwv.SetWheelVisualizationType(chrono.VisualizationType_NONE)
    hmmwv.SetTireVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.GetSystem().SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    driver = RampSteeringDriver(hmmwv.GetVehicle(), delay)
    driver.Initialize()

    terrain = veh.SCMTerrain(hmmwv.GetSystem())
    terrain.SetSoilParameters(
        2.0e6,
        0.0,
        1.1,
        0.0,
        30.0,
        0.01,
        2.0e8,
        3.0e4,
    )
    moving_patch_enabled = hasattr(terrain, "AddMovingPatch")
    if moving_patch_enabled:
        terrain.AddMovingPatch(hmmwv.GetChassisBody(), vec(0, 0, 0), vec(5, 3, 1))
    terrain.SetPlotType(veh.SCMTerrain.PLOT_SINKAGE, 0, 0.1)
    terrain.Initialize(TERRAIN_LENGTH, TERRAIN_WIDTH, DELTA)
    return hmmwv.GetSystem(), {"vehicle": hmmwv, "terrain": terrain, "driver": driver, "moving_patch_enabled": moving_patch_enabled}


def step_modules(system, items, step):
    time = system.GetChTime()
    driver = items["driver"]
    terrain = items["terrain"]
    hmmwv = items["vehicle"]
    driver.Synchronize(time)
    inputs = driver.GetInputs()
    terrain.Synchronize(time)
    hmmwv.Synchronize(time, inputs, terrain)
    driver.Advance(step)
    terrain.Advance(step)
    hmmwv.Advance(step)
    return inputs


def run_no_vis(duration, step, delay):
    system, items = build_system(delay)
    max_speed = 0.0
    min_z = items["vehicle"].GetVehicle().GetPos().z
    max_throttle = 0.0
    max_abs_steering = 0.0
    last_inputs = None
    while system.GetChTime() < duration - 1e-14:
        last_inputs = step_modules(system, items, min(step, duration - system.GetChTime()))
        vehicle = items["vehicle"].GetVehicle()
        max_speed = max(max_speed, abs(vehicle.GetSpeed()))
        min_z = min(min_z, vehicle.GetPos().z)
        max_throttle = max(max_throttle, last_inputs.m_throttle)
        max_abs_steering = max(max_abs_steering, abs(last_inputs.m_steering))

    vehicle = items["vehicle"].GetVehicle()
    pos = vehicle.GetPos()
    inputs = last_inputs if last_inputs is not None else items["driver"].GetInputs()
    sinkage_proxy = max(0.0, 0.6 - pos.z)
    print(
        f"t={system.GetChTime():.4f} model=HMMWV_Full terrain=SCMTerrain moving_patch_requested=True "
        f"pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} min_z={min_z:+.6f} "
        f"sinkage_proxy={sinkage_proxy:+.6e} throttle={inputs.m_throttle:+.6f} max_throttle={max_throttle:+.6f} "
        f"steering={inputs.m_steering:+.6f} max_abs_steering={max_abs_steering:+.6f} delay={delay:+.3f} moving_patch_enabled={items['moving_patch_enabled']} "
        f"soil=(Kphi=2e6,Kc=0,n=1.1,coh=0,mu=30,shear=0.01,K=2e8,R=3e4) grid=({TERRAIN_LENGTH}x{TERRAIN_WIDTH},delta={DELTA}) tire=RIGID"
    )


def run_visual(duration, step, delay):
    import pychrono.vehicle as veh_vis

    system, items = build_system(delay)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono HMMWV deformable SCM soil")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0.0, 0.0, 1.75), 6.0, 0.5)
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
    parser.add_argument("--delay", type=float, default=0.5)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.delay)
    else:
        run_visual(args.duration, args.step, args.delay)


if __name__ == "__main__":
    main()
