import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh


STEP = 0.005


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def distance(a, b):
    d = a - b
    return math.sqrt(d.x * d.x + d.y * d.y + d.z * d.z)


def make_driver(entries):
    return veh.vector_Entry([veh.DataDriverEntry(*entry) for entry in entries])


def build_vehicle(system, init_pos, steering_sign):
    hmmwv = veh.HMMWV_Reduced(system)
    hmmwv.SetInitPosition(chrono.ChCoordsysd(init_pos, chrono.QUNIT))
    hmmwv.SetEngineType(veh.EngineModelType_SIMPLE)
    hmmwv.SetTransmissionType(veh.TransmissionModelType_AUTOMATIC_SIMPLE_MAP)
    hmmwv.SetDriveType(veh.DrivelineTypeWV_RWD)
    hmmwv.SetTireType(veh.TireModelType_RIGID)
    hmmwv.Initialize()
    hmmwv.SetChassisVisualizationType(chrono.VisualizationType_PRIMITIVES)
    hmmwv.SetSuspensionVisualizationType(chrono.VisualizationType_PRIMITIVES)
    hmmwv.SetSteeringVisualizationType(chrono.VisualizationType_PRIMITIVES)
    hmmwv.SetWheelVisualizationType(chrono.VisualizationType_NONE)
    hmmwv.SetTireVisualizationType(chrono.VisualizationType_PRIMITIVES)
    data = make_driver([
        (0.00, 0.00, 0.00, 0.00, 0.00),
        (0.04, 0.00, 0.00, 0.00, 0.00),
        (0.08, steering_sign * 0.30, 0.70, 0.00, 0.00),
        (0.16, steering_sign * 0.30, 0.70, 0.00, 0.00),
        (0.25, steering_sign * 0.50, 0.10, 0.00, 0.00),
    ])
    driver = veh.ChDataDriver(hmmwv.GetVehicle(), data)
    driver.Initialize()
    return hmmwv, driver


def build_system():
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    system.SetSolverType(chrono.ChSolver.Type_BARZILAIBORWEIN)
    system.GetSolver().AsIterative().SetMaxIterations(150)
    system.SetMaxPenetrationRecoverySpeed(4.0)

    patch_mat = chrono.ChContactMaterialNSC()
    patch_mat.SetFriction(0.9)
    patch_mat.SetRestitution(0.01)
    terrain = veh.RigidTerrain(system)
    patch = terrain.AddPatch(patch_mat, chrono.CSYSNORM, 200, 100)
    patch.SetColor(chrono.ChColor(0.8, 0.8, 0.5))
    terrain.Initialize()

    car1, driver1 = build_vehicle(system, vec(0, -1.5, 1.0), +1.0)
    car2, driver2 = build_vehicle(system, vec(7, 1.5, 1.0), -1.0)
    return system, {"terrain": terrain, "car1": car1, "car2": car2, "driver1": driver1, "driver2": driver2}


def step_all(system, items, step):
    time = system.GetChTime()
    driver_inputs_1 = items["driver1"].GetInputs()
    driver_inputs_2 = items["driver2"].GetInputs()
    items["driver1"].Synchronize(time)
    items["driver2"].Synchronize(time)
    items["car1"].Synchronize(time, driver_inputs_1, items["terrain"])
    items["car2"].Synchronize(time, driver_inputs_2, items["terrain"])
    items["terrain"].Synchronize(time)
    items["driver1"].Advance(step)
    items["driver2"].Advance(step)
    items["car1"].Advance(step)
    items["car2"].Advance(step)
    items["terrain"].Advance(step)
    system.DoStepDynamics(step)


def run_no_vis(duration, step):
    system, items = build_system()
    min_separation = distance(items["car1"].GetVehicle().GetPos(), items["car2"].GetVehicle().GetPos())
    max_speed_1 = 0.0
    max_speed_2 = 0.0
    while system.GetChTime() < duration - 1e-14:
        step_all(system, items, min(step, duration - system.GetChTime()))
        pos1 = items["car1"].GetVehicle().GetPos()
        pos2 = items["car2"].GetVehicle().GetPos()
        min_separation = min(min_separation, distance(pos1, pos2))
        max_speed_1 = max(max_speed_1, abs(items["car1"].GetVehicle().GetSpeed()))
        max_speed_2 = max(max_speed_2, abs(items["car2"].GetVehicle().GetSpeed()))

    inputs1 = items["driver1"].GetInputs()
    inputs2 = items["driver2"].GetInputs()
    pos1 = items["car1"].GetVehicle().GetPos()
    pos2 = items["car2"].GetVehicle().GetPos()
    print(
        f"t={system.GetChTime():.4f} cars=2 bodies={system.GetNumBodies()} contacts={system.GetNumContacts()} "
        f"car1=({pos1.x:+.6f},{pos1.y:+.6f},{pos1.z:+.6f}) car2=({pos2.x:+.6f},{pos2.y:+.6f},{pos2.z:+.6f}) "
        f"separation={distance(pos1,pos2):+.6f} min_separation={min_separation:+.6f} "
        f"speed1={items['car1'].GetVehicle().GetSpeed():+.6f} speed2={items['car2'].GetVehicle().GetSpeed():+.6f} "
        f"max_speed1={max_speed_1:+.6f} max_speed2={max_speed_2:+.6f} "
        f"driver1=(steer={inputs1.m_steering:+.3f},thr={inputs1.m_throttle:+.3f}) "
        f"driver2=(steer={inputs2.m_steering:+.3f},thr={inputs2.m_throttle:+.3f})"
    )


def run_visual(duration, step):
    import pychrono.vehicle as veh_vis

    system, items = build_system()
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono two HMMWV data drivers")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0, 0, 0.75), 6.0, 0.5)
    vis.Initialize()
    vis.AddLightDirectional()
    vis.AddSkyBox()
    vis.AttachVehicle(items["car1"].GetVehicle())
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        step_all(system, items, step)
        vis.Synchronize(system.GetChTime(), items["driver1"].GetInputs())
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
