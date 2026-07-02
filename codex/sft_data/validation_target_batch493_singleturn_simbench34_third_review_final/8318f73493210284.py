import argparse
import math
from pathlib import Path

import pychrono.core as chrono
import pychrono.vehicle as veh


STEP = 0.001


def resolve_example_file(relative):
    starts = [Path.cwd(), Path(__file__).resolve().parent, Path(chrono.GetChronoDataPath())]
    for start in starts:
        for candidate in (start, *start.parents):
            path = candidate / relative
            if path.exists():
                return path
    return None


HIGHWAY_COL = resolve_example_file("vehicle/terrains/meshes/Highway_col.obj")
HIGHWAY_VIS = resolve_example_file("vehicle/terrains/meshes/Highway_vis.obj")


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
    vehicle.SetContactMethod(chrono.ChContactMethod_NSC)
    vehicle.SetChassisCollisionType(veh.CollisionType_NONE)
    vehicle.SetChassisFixed(False)
    vehicle.SetInitPosition(chrono.ChCoordsysd(vec(6, -70, 0.5), chrono.QuatFromAngleZ(1.57)))
    vehicle.SetTireType(veh.TireModelType_TMEASY)
    vehicle.SetTireStepSize(STEP)
    vehicle.Initialize()
    vehicle.SetChassisVisualizationType(chrono.VisualizationType_MESH)
    vehicle.SetSuspensionVisualizationType(chrono.VisualizationType_MESH)
    vehicle.SetSteeringVisualizationType(chrono.VisualizationType_MESH)
    vehicle.SetWheelVisualizationType(chrono.VisualizationType_MESH)
    vehicle.SetTireVisualizationType(chrono.VisualizationType_MESH)

    system = vehicle.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    patch_mat = chrono.ChContactMaterialNSC()
    patch_mat.SetFriction(0.9)
    patch_mat.SetRestitution(0.01)
    terrain = veh.RigidTerrain(system)
    if HIGHWAY_COL is not None:
        patch = terrain.AddPatch(
            patch_mat,
            chrono.ChCoordsysd(vec(0, 0, 0), chrono.QUNIT),
            str(HIGHWAY_COL),
            True,
            0.01,
            False,
        )
    else:
        patch = terrain.AddPatch(
            patch_mat,
            chrono.ChCoordsysd(vec(0, -40, 0), chrono.QUNIT),
            240.0,
            120.0,
        )
    if HIGHWAY_VIS is not None:
        vis_mesh = chrono.ChTriangleMeshConnected().CreateFromWavefrontFile(
            str(HIGHWAY_VIS),
            True,
            True,
        )
        tri_mesh_shape = chrono.ChVisualShapeTriangleMesh()
        tri_mesh_shape.SetMesh(vis_mesh)
        tri_mesh_shape.SetMutable(False)
        patch.GetGroundBody().AddVisualShape(tri_mesh_shape)
    terrain.Initialize()
    return system, {"vehicle": vehicle, "terrain": terrain, "patch": patch}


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
    travel_xy = 0.0
    last_pos = items["vehicle"].GetVehicle().GetPos()
    while system.GetChTime() < duration - 1e-14:
        step_modules(system, items, inputs, min(step, duration - system.GetChTime()))
        vehicle = items["vehicle"].GetVehicle()
        pos = vehicle.GetPos()
        dx = pos.x - last_pos.x
        dy = pos.y - last_pos.y
        travel_xy += math.sqrt(dx * dx + dy * dy)
        last_pos = chrono.ChVector3d(pos.x, pos.y, pos.z)
        max_speed = max(max_speed, abs(vehicle.GetSpeed()))
        min_z = min(min_z, pos.z)
        max_contacts = max(max_contacts, system.GetNumContacts())

    vehicle = items["vehicle"].GetVehicle()
    pos = vehicle.GetPos()
    mesh_loaded = HIGHWAY_COL is not None
    terrain_label = "Highway_mesh" if mesh_loaded else "flat_patch_fallback"
    contact_mesh = HIGHWAY_COL.name if HIGHWAY_COL is not None else "flat_patch_fallback"
    visual_mesh = HIGHWAY_VIS.name if HIGHWAY_VIS is not None else "none"
    print(
        f"t={system.GetChTime():.4f} terrain={terrain_label} mesh_loaded={mesh_loaded} contact_mesh={contact_mesh} visual_mesh={visual_mesh} "
        f"mass={vehicle.GetMass():+.6f} pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={vehicle.GetSpeed():+.6f} "
        f"max_speed={max_speed:+.6f} min_z={min_z:+.6f} travel_xy={travel_xy:+.6f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f} contact=NSC tire=TMEASY init_yaw=1.57"
    )


def run_visual(duration, step, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system()
    inputs = make_driver_inputs(throttle, steering, braking)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono HMMWV on rigid highway mesh")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(-3.0, 0.0, 1.1), 6.0, 0.5)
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
    parser.add_argument("--steering", type=float, default=0.02)
    parser.add_argument("--braking", type=float, default=0.0)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.throttle, args.steering, args.braking)
    else:
        run_visual(args.duration, args.step, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()
