import argparse

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh

STEP = 0.001


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def make_inputs(throttle, steering, braking):
    inputs = veh.DriverInputs()
    inputs.m_throttle = throttle
    inputs.m_steering = steering
    inputs.m_braking = braking
    return inputs


def build_system(throttle=0.25, steering=0.04, braking=0.0):
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    hmmwv = veh.HMMWV_Full()
    hmmwv.SetContactMethod(chrono.ChContactMethod_SMC)
    hmmwv.SetChassisCollisionType(veh.CollisionType_NONE)
    hmmwv.SetChassisFixed(False)
    hmmwv.SetInitPosition(chrono.ChCoordsysd(vec(-8, 0, 0.6), chrono.QUNIT))
    hmmwv.SetTireType(veh.TireModelType_RIGID)
    hmmwv.SetTireStepSize(STEP)
    hmmwv.Initialize()
    hmmwv.SetChassisVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetSuspensionVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetSteeringVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetWheelVisualizationType(chrono.VisualizationType_MESH)
    hmmwv.SetTireVisualizationType(chrono.VisualizationType_MESH)

    system = hmmwv.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    terrain = veh.SCMTerrain(system)
    terrain.SetSoilParameters(2.0e6, 0.0, 1.1, 0.0, 30.0, 0.01, 2.0e8, 3.0e4)
    moving_patch_enabled = False
    moving_patch_error = ""
    try:
        terrain.AddMovingPatch(hmmwv.GetChassisBody(), vec(0, 0, 0), vec(5, 3, 1))
        moving_patch_enabled = True
    except Exception as exc:
        moving_patch_error = exc.__class__.__name__
    terrain.SetPlotType(veh.SCMTerrain.PLOT_SINKAGE, 0.0, 0.1)
    terrain.Initialize(20.0, 20.0, 0.02)
    inputs = make_inputs(throttle, steering, braking)
    return system, {"hmmwv": hmmwv, "terrain": terrain, "inputs": inputs, "moving_patch_enabled": moving_patch_enabled, "moving_patch_error": moving_patch_error}


def step_modules(system, items, step):
    time = system.GetChTime()
    items["terrain"].Synchronize(time)
    items["hmmwv"].Synchronize(time, items["inputs"], items["terrain"])
    items["terrain"].Advance(step)
    items["hmmwv"].Advance(step)


def run_no_vis(duration, step, throttle, steering, braking):
    system, items = build_system(throttle, steering, braking)
    max_speed = 0.0
    min_z = items["hmmwv"].GetVehicle().GetPos().z
    while system.GetChTime() < duration - 1.0e-14:
        step_modules(system, items, min(step, duration - system.GetChTime()))
        pos = items["hmmwv"].GetVehicle().GetPos()
        max_speed = max(max_speed, abs(items["hmmwv"].GetVehicle().GetSpeed()))
        min_z = min(min_z, pos.z)

    vehicle = items["hmmwv"].GetVehicle()
    pos = vehicle.GetPos()
    inputs = items["inputs"]
    print(
        f"t={system.GetChTime():.4f} mass={vehicle.GetMass():+.6f} pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} min_z={min_z:+.6f} "
        f"throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f} "
        f"scm_grid=(20,20,0.02) soil=(Kphi=2e6,Kc=0,n=1.1,cohesion=0,friction=30,Janosi=0.01,K=2e8,R=3e4) "
        f"plot=SINKAGE moving_patch={items['moving_patch_enabled']} moving_patch_error={items['moving_patch_error'] or 'none'}"
    )


def run_visual(duration, step, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system(throttle, steering, braking)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono HMMWV SCM terrain")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0, 0, 1.71), 6.0, 0.5)
    vis.Initialize()
    vis.AddLightDirectional()
    vis.AddSkyBox()
    vis.AttachVehicle(items["hmmwv"].GetVehicle())
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        step_modules(system, items, step)
        vis.Synchronize(system.GetChTime(), items["inputs"])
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
