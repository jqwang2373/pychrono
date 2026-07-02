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


def tractor_body(vehicle):
    if hasattr(vehicle, "GetTractor"):
        return vehicle.GetTractor()
    if hasattr(vehicle, "GetVehicle"):
        return vehicle.GetVehicle()
    return vehicle


def build_system(throttle=0.25, steering=0.03, braking=0.0):
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    kraz = veh.Kraz()
    kraz.SetContactMethod(chrono.ChContactMethod_NSC)
    kraz.SetChassisCollisionType(veh.CollisionType_NONE)
    kraz.SetChassisFixed(False)
    kraz.SetInitPosition(chrono.ChCoordsysd(vec(0, 0, 0.5), chrono.QUNIT))
    kraz.Initialize()
    kraz.SetChassisVisualizationType(chrono.VisualizationType_MESH, chrono.VisualizationType_MESH)
    kraz.SetSteeringVisualizationType(chrono.VisualizationType_MESH)
    kraz.SetSuspensionVisualizationType(chrono.VisualizationType_MESH, chrono.VisualizationType_MESH)
    kraz.SetWheelVisualizationType(chrono.VisualizationType_MESH, chrono.VisualizationType_MESH)
    kraz.SetTireVisualizationType(chrono.VisualizationType_MESH, chrono.VisualizationType_MESH)

    system = kraz.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    patch_mat = chrono.ChContactMaterialNSC()
    patch_mat.SetFriction(0.9)
    patch_mat.SetRestitution(0.01)
    terrain = veh.RigidTerrain(system)
    patch = terrain.AddPatch(patch_mat, chrono.ChCoordsysd(vec(0, 0, 0), chrono.QUNIT), 100.0, 100.0)
    patch.SetColor(chrono.ChColor(0.8, 0.8, 0.5))
    terrain.Initialize()

    inputs = make_inputs(throttle, steering, braking)
    return system, {"kraz": kraz, "terrain": terrain, "inputs": inputs}


def step_modules(system, items, step):
    time = system.GetChTime()
    items["terrain"].Synchronize(time)
    items["kraz"].Synchronize(time, items["inputs"], items["terrain"])
    items["terrain"].Advance(step)
    items["kraz"].Advance(step)


def run_no_vis(duration, step, throttle, steering, braking):
    system, items = build_system(throttle, steering, braking)
    body = tractor_body(items["kraz"])
    max_speed = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        step_modules(system, items, min(step, duration - system.GetChTime()))
        max_speed = max(max_speed, abs(body.GetSpeed()))

    pos = body.GetPos()
    inputs = items["inputs"]
    print(
        f"t={system.GetChTime():.4f} vehicle=Kraz mass={body.GetMass():+.6f} pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"speed={body.GetSpeed():+.6f} max_speed={max_speed:+.6f} throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f} "
        f"bodies={system.GetNumBodies()} contacts={system.GetNumContacts()} terrain=(100,100) friction=0.9 restitution=0.01 contact=NSC"
    )


def run_visual(duration, step, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system(throttle, steering, braking)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono Kraz demo")
    vis.SetWindowSize(1180, 760)
    vis.SetChaseCamera(vec(0, 0, 2.1), 25.0, 1.5)
    vis.Initialize()
    vis.AddLightDirectional()
    vis.AddSkyBox()
    vis.AttachVehicle(tractor_body(items["kraz"]))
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
    parser.add_argument("--steering", type=float, default=0.03)
    parser.add_argument("--braking", type=float, default=0.0)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.throttle, args.steering, args.braking)
    else:
        run_visual(args.duration, args.step, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()
