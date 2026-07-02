import argparse
import contextlib
import os
import sys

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


@contextlib.contextmanager
def suppress_native_output():
    stdout_fd = os.dup(1)
    stderr_fd = os.dup(2)
    with open(os.devnull, "w") as devnull:
        try:
            os.dup2(devnull.fileno(), 1)
            os.dup2(devnull.fileno(), 2)
            yield
        finally:
            os.dup2(stdout_fd, 1)
            os.dup2(stderr_fd, 2)
            os.close(stdout_fd)
            os.close(stderr_fd)


def build_system(throttle=0.27, steering=0.045, braking=0.0):
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")
    feda = veh.FEDA()
    feda.SetContactMethod(chrono.ChContactMethod_NSC)
    feda.SetChassisCollisionType(veh.CollisionType_NONE)
    feda.SetChassisFixed(False)
    feda.SetInitPosition(chrono.ChCoordsysd(vec(0, 0, 0.5), chrono.QUNIT))
    feda.SetTireType(veh.TireModelType_TMEASY)
    feda.SetTireStepSize(STEP)
    feda.Initialize()
    feda.SetChassisVisualizationType(chrono.VisualizationType_MESH)
    feda.SetSuspensionVisualizationType(chrono.VisualizationType_MESH)
    feda.SetSteeringVisualizationType(chrono.VisualizationType_MESH)
    feda.SetWheelVisualizationType(chrono.VisualizationType_MESH)
    feda.SetTireVisualizationType(chrono.VisualizationType_MESH)

    system = feda.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    patch_mat = chrono.ChContactMaterialNSC()
    patch_mat.SetFriction(0.9)
    patch_mat.SetRestitution(0.01)
    terrain = veh.RigidTerrain(system)
    patch = terrain.AddPatch(patch_mat, chrono.ChCoordsysd(vec(0, 0, 0), chrono.QUNIT), 100.0, 100.0)
    patch.SetColor(chrono.ChColor(0.8, 0.8, 0.5))
    terrain.Initialize()
    return system, {"vehicle": feda, "terrain": terrain, "inputs": make_inputs(throttle, steering, braking), "label": "FEDA"}


def step_modules(system, items, step):
    time = system.GetChTime()
    items["terrain"].Synchronize(time)
    items["vehicle"].Synchronize(time, items["inputs"], items["terrain"])
    items["terrain"].Advance(step)
    items["vehicle"].Advance(step)


def run_no_vis(duration, step, throttle, steering, braking, clean_exit=False):
    with suppress_native_output():
        system, items = build_system(throttle, steering, braking)
        vehicle = items["vehicle"].GetVehicle()
        max_speed = 0.0
        while system.GetChTime() < duration - 1.0e-14:
            step_modules(system, items, min(step, duration - system.GetChTime()))
            max_speed = max(max_speed, abs(vehicle.GetSpeed()))
        pos = vehicle.GetPos()
        inputs = items["inputs"]
        output = (
            f"t={system.GetChTime():.4f} model={items['label']} mass={vehicle.GetMass():+.6f} "
            f"pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) speed={vehicle.GetSpeed():+.6f} max_speed={max_speed:+.6f} "
            f"throttle={inputs.m_throttle:+.6f} steering={inputs.m_steering:+.6f} braking={inputs.m_braking:+.6f} "
            f"vis=(chassis=MESH,suspension=MESH,steering=MESH,wheel=MESH,tire=MESH) bodies={system.GetNumBodies()} contacts={system.GetNumContacts()} tire=TMEASY terrain=(100,100) friction=0.9 restitution=0.01 contact=NSC native_init_logs=suppressed"
        )
    print(output, flush=True)
    if clean_exit:
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(0)


def run_visual(duration, step, throttle, steering, braking):
    import pychrono.vehicle as veh_vis

    system, items = build_system(throttle, steering, braking)
    vis = veh_vis.ChWheeledVehicleVisualSystemIrrlicht()
    vis.SetWindowTitle("PyChrono FEDA model")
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
        step_modules(system, items, step)
        vis.Synchronize(system.GetChTime(), items["inputs"])
        vis.Advance(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--throttle", type=float, default=0.27)
    parser.add_argument("--steering", type=float, default=0.045)
    parser.add_argument("--braking", type=float, default=0.0)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.throttle, args.steering, args.braking, clean_exit=True)
    else:
        run_visual(args.duration, args.step, args.throttle, args.steering, args.braking)


if __name__ == "__main__":
    main()
