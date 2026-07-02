import argparse

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh

STEP = 0.0005


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def make_inputs(throttle, steering, braking):
    inputs = veh.DriverInputs()
    inputs.m_throttle = throttle
    inputs.m_steering = steering
    inputs.m_braking = braking
    return inputs


def build_system(throttle=0.28, steering=0.04, braking=0.0):
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    m113 = veh.M113()
    m113.SetContactMethod(chrono.ChContactMethod_SMC)
    m113.SetTrackShoeType(veh.TrackShoeType_SINGLE_PIN)
    m113.SetDrivelineType(veh.DrivelineTypeTV_BDS)
    m113.SetEngineType(veh.EngineModelType_SHAFTS)
    m113.SetTransmissionType(veh.TransmissionModelType_AUTOMATIC_SHAFTS)
    m113.SetBrakeType(veh.BrakeType_SIMPLE)
    m113.SetInitPosition(chrono.ChCoordsysd(vec(0, 0, 1.1), chrono.QUNIT))
    m113.Initialize()
    m113.SetChassisVisualizationType(chrono.VisualizationType_MESH)
    m113.SetSprocketVisualizationType(chrono.VisualizationType_MESH)
    m113.SetIdlerVisualizationType(chrono.VisualizationType_MESH)
    m113.SetIdlerWheelVisualizationType(chrono.VisualizationType_MESH)
    m113.SetSuspensionVisualizationType(chrono.VisualizationType_MESH)
    m113.SetRoadWheelVisualizationType(chrono.VisualizationType_MESH)
    m113.SetTrackShoeVisualizationType(chrono.VisualizationType_MESH)

    system = m113.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_BARZILAIBORWEIN)

    patch_mat = chrono.ChContactMaterialSMC()
    patch_mat.SetFriction(0.9)
    patch_mat.SetRestitution(0.01)
    terrain = veh.RigidTerrain(system)
    patch = terrain.AddPatch(patch_mat, chrono.ChCoordsysd(vec(0, 0, 0), chrono.QUNIT), 100.0, 100.0)
    patch.SetColor(chrono.ChColor(0.8, 0.8, 0.5))
    terrain.Initialize()
    return system, {"vehicle": m113, "terrain": terrain, "inputs": make_inputs(throttle, steering, braking), "label": "M113"}


def step_modules(system, items, step):
    time = system.GetChTime()
    items["terrain"].Synchronize(time)
    items["vehicle"].Synchronize(time, items["inputs"])
    items["terrain"].Advance(step)
    items["vehicle"].Advance(step)


def run_no_vis(duration, step, throttle, steering, braking):
    system, items = build_system(throttle, steering, braking)
    vehicle = items["vehicle"].GetVehicle()
    max_speed = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        step_modules(system, items, min(step, duration - system.GetChTime()))
        max_speed = max(max_speed, abs(vehicle.GetSpeed()))
    pos = vehicle.GetPos()
    inputs = items["inputs"]
    print(
        f"t={system.GetChTime():.4f} model={items['label']} mass={vehicle.GetMass():+.6f} "
        f"pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} "
        f"throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f} "
        f"bodies={system.GetNumBodies()} contacts={system.GetNumContacts()} shoe=SINGLE_PIN driveline=BDS engine=SHAFTS transmission=AUTOMATIC_SHAFTS brake=SIMPLE terrain=(100,100) friction=0.9 restitution=0.01 contact=SMC"
    )


def run_visual(duration, step, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system(throttle, steering, braking)
    vis = veh_vis.ChTrackedVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono M113 model wrapper")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0, 0, 0.1), 9.0, 1.5)
    vis.Initialize()
    vis.AddLightDirectional()
    vis.AddSkyBox()
    vis.AttachVehicle(items["vehicle"].GetVehicle())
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
    parser.add_argument("--throttle", type=float, default=0.28)
    parser.add_argument("--steering", type=float, default=0.04)
    parser.add_argument("--braking", type=float, default=0.0)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.throttle, args.steering, args.braking)
    else:
        run_visual(args.duration, args.step, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()
