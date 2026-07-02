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


def build_system():
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    tire_model = "PAC02"
    tire_fallback_reason = "none"

    def create_feda(tire_type):
        feda = veh.FEDA()
        feda.SetContactMethod(chrono.ChContactMethod_SMC)
        feda.SetChassisCollisionType(veh.CollisionType_NONE)
        feda.SetChassisFixed(False)
        feda.SetInitPosition(chrono.ChCoordsysd(vec(0, 0, 0.5), chrono.QUNIT))
        feda.SetEngineType(veh.EngineModelType_SIMPLE_MAP)
        feda.SetTransmissionType(veh.TransmissionModelType_AUTOMATIC_SIMPLE_MAP)
        feda.SetTireType(tire_type)
        feda.SetTireStepSize(STEP)
        feda.Initialize()
        return feda

    try:
        feda = create_feda(veh.TireModelType_PAC02)
    except RuntimeError as exc:
        tire_model = "TMEASY fallback"
        tire_fallback_reason = str(exc).splitlines()[0][:120]
        feda = create_feda(veh.TireModelType_TMEASY)
    feda.SetChassisVisualizationType(chrono.VisualizationType_MESH)
    feda.SetSuspensionVisualizationType(chrono.VisualizationType_PRIMITIVES)
    feda.SetSteeringVisualizationType(chrono.VisualizationType_PRIMITIVES)
    feda.SetWheelVisualizationType(chrono.VisualizationType_MESH)
    feda.SetTireVisualizationType(chrono.VisualizationType_MESH)

    system = feda.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    patch_mat = chrono.ChContactMaterialSMC()
    patch_mat.SetFriction(0.9)
    patch_mat.SetRestitution(0.01)
    patch_mat.SetYoungModulus(2.0e7)
    terrain = veh.RigidTerrain(system)
    patch = terrain.AddPatch(patch_mat, chrono.CSYSNORM, 100.0, 100.0)
    patch.SetColor(chrono.ChColor(0.8, 0.8, 0.5))
    terrain.Initialize()
    return system, {"vehicle": feda, "terrain": terrain, "tire_model": tire_model, "tire_fallback_reason": tire_fallback_reason}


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
    print(
        f"t={system.GetChTime():.4f} model=FEDA mass={vehicle.GetMass():+.6f} "
        f"pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} min_z={min_z:+.6f} "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f} "
        f"contact=SMC engine=SIMPLE_MAP transmission=AUTOMATIC_SIMPLE_MAP tire=PAC02 "
        f"tire_model={items['tire_model']} tire_fallback_reason={items['tire_fallback_reason']} terrain=(100x100) tire_step={STEP:.4f}"
    )


def run_visual(duration, step, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system()
    inputs = make_driver_inputs(throttle, steering, braking)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono FED-alpha simple-map powertrain")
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
        step_modules(system, items, inputs, step)
        vis.Synchronize(system.GetChTime(), inputs)
        vis.Advance(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--throttle", type=float, default=0.24)
    parser.add_argument("--steering", type=float, default=0.035)
    parser.add_argument("--braking", type=float, default=0.0)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.throttle, args.steering, args.braking)
    else:
        run_visual(args.duration, args.step, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()
