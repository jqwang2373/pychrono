import argparse
import math

import pychrono.core as chrono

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


def safe_rest_length(component):
    try:
        return component.GetRestLength()
    except Exception:
        return float("nan")


def build_system():
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    tire_model = "PAC02"
    tire_fallback_reason = "none"

    def create_uaz(tire_type):
        uaz = veh.UAZBUS()
        uaz.SetContactMethod(chrono.ChContactMethod_NSC)
        uaz.SetChassisFixed(False)
        uaz.SetInitPosition(chrono.ChCoordsysd(vec(0, 0, 0.4), chrono.QUNIT))
        uaz.SetTireType(tire_type)
        uaz.SetTireStepSize(STEP)
        uaz.SetInitFwdVel(0.0)
        uaz.Initialize()
        return uaz

    try:
        uaz = create_uaz(veh.TireModelType_PAC02)
    except RuntimeError as exc:
        tire_model = "TMEASY fallback"
        tire_fallback_reason = str(exc).splitlines()[0][:120]
        uaz = create_uaz(veh.TireModelType_TMEASY)
    uaz.SetChassisVisualizationType(chrono.VisualizationType_MESH)
    uaz.SetSuspensionVisualizationType(chrono.VisualizationType_PRIMITIVES)
    uaz.SetSteeringVisualizationType(chrono.VisualizationType_PRIMITIVES)
    uaz.SetWheelVisualizationType(chrono.VisualizationType_MESH)
    uaz.SetTireVisualizationType(chrono.VisualizationType_MESH)

    front = veh.CastToChToeBarLeafspringAxle(uaz.GetVehicle().GetSuspension(0))
    rear = veh.CastToChLeafspringAxle(uaz.GetVehicle().GetSuspension(1))
    spring_fl = front.GetSpring(veh.LEFT)
    shock_fr = front.GetShock(veh.RIGHT)
    spring_rl = rear.GetSpring(veh.LEFT)
    shock_rr = rear.GetShock(veh.RIGHT)

    system = uaz.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    patch_mat = chrono.ChContactMaterialNSC()
    patch_mat.SetFriction(0.9)
    patch_mat.SetRestitution(0.01)
    terrain = veh.RigidTerrain(system)
    patch = terrain.AddPatch(patch_mat, chrono.CSYSNORM, 200.0, 200.0)
    patch.SetColor(chrono.ChColor(0.8, 0.8, 1.0))
    terrain.Initialize()
    return system, {
        "vehicle": uaz,
        "terrain": terrain,
        "front_axle": front,
        "rear_axle": rear,
        "spring_fl": spring_fl,
        "shock_fr": shock_fr,
        "spring_rl": spring_rl,
        "shock_rr": shock_rr,
        "tire_model": tire_model,
        "tire_fallback_reason": tire_fallback_reason,
    }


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
    max_kingpin_deg = 0.0
    while system.GetChTime() < duration - 1e-14:
        step_modules(system, items, inputs, min(step, duration - system.GetChTime()))
        front = items["front_axle"]
        left_angle = front.GetKingpinAngleLeft() * 180.0 / chrono.CH_PI
        right_angle = front.GetKingpinAngleRight() * 180.0 / chrono.CH_PI
        max_kingpin_deg = max(max_kingpin_deg, abs(left_angle), abs(right_angle))
        vehicle = items["vehicle"].GetVehicle()
        max_speed = max(max_speed, abs(vehicle.GetSpeed()))
        min_z = min(min_z, vehicle.GetPos().z)
        max_contacts = max(max_contacts, system.GetNumContacts())

    vehicle = items["vehicle"].GetVehicle()
    pos = vehicle.GetPos()
    left_angle = items["front_axle"].GetKingpinAngleLeft() * 180.0 / chrono.CH_PI
    right_angle = items["front_axle"].GetKingpinAngleRight() * 180.0 / chrono.CH_PI
    print(
        f"t={system.GetChTime():.4f} model=UAZBUS mass={vehicle.GetMass():+.6f} "
        f"pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} min_z={min_z:+.6f} "
        f"kingpin_deg=({left_angle:+.6f},{right_angle:+.6f}) max_kingpin_deg={max_kingpin_deg:+.6f} "
        f"spring_rest=(front {safe_rest_length(items['spring_fl']):+.6f}, rear {safe_rest_length(items['spring_rl']):+.6f}) "
        f"shock_rest=(front {safe_rest_length(items['shock_fr']):+.6f}, rear {safe_rest_length(items['shock_rr']):+.6f}) "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f} "
        f"contact=NSC tire=PAC02 tire_model={items['tire_model']} tire_fallback_reason={items['tire_fallback_reason']} terrain=(200x200)"
    )


def run_visual(duration, step, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system()
    inputs = make_driver_inputs(throttle, steering, braking)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono UAZBUS leafspring suspension")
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
    parser.add_argument("--throttle", type=float, default=0.25)
    parser.add_argument("--steering", type=float, default=0.05)
    parser.add_argument("--braking", type=float, default=0.0)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.throttle, args.steering, args.braking)
    else:
        run_visual(args.duration, args.step, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()
