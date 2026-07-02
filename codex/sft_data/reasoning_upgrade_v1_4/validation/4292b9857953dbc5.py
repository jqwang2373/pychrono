import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.robot as viper


STEP = 0.001
MAX_STEERING = math.pi / 6.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def vector_norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_ground(system):
    ground_mat = chrono.ChContactMaterialNSC()
    ground = chrono.ChBodyEasyBox(20, 20, 1, 1000, True, True, ground_mat)
    ground.SetPos(vec(0, 0, -1))
    ground.SetFixed(True)
    ground.GetVisualShape(0).SetTexture(chrono.GetChronoDataFile("textures/concrete.jpg"))
    system.Add(ground)
    return ground


def steering_profile(time, start_time, peak_time, end_time):
    if time <= start_time:
        return 0.0
    if time <= peak_time:
        return MAX_STEERING * (time - start_time) / (peak_time - start_time)
    if time <= end_time:
        return MAX_STEERING * (end_time - time) / (end_time - peak_time)
    return 0.0


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    chrono.ChCollisionModel.SetDefaultSuggestedEnvelope(0.0025)
    chrono.ChCollisionModel.SetDefaultSuggestedMargin(0.0025)
    ground = make_ground(system)

    rover = viper.Viper(system)
    driver = viper.ViperDCMotorControl()
    rover.SetDriver(driver)
    rover.Initialize(chrono.ChFramed(vec(0, 0.2, 0), chrono.QUNIT))
    return system, {"rover": rover, "driver": driver, "ground": ground}


def run_no_vis(duration, step, start_time, peak_time, end_time):
    system, items = build_system()
    rover = items["rover"]
    driver = items["driver"]
    max_steering = 0.0
    max_speed = 0.0
    steering = 0.0
    while system.GetChTime() < duration - 1e-14:
        steering = steering_profile(system.GetChTime(), start_time, peak_time, end_time)
        driver.SetSteering(steering)
        rover.Update()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_steering = max(max_steering, abs(steering))
        max_speed = max(max_speed, vector_norm(rover.GetChassisVel()))

    pos = rover.GetChassisPos()
    vel = rover.GetChassisVel()
    wheel0_ang = rover.GetWheelAngVel(0)
    print(
        f"t={system.GetChTime():.4f} bodies={system.GetNumBodies()} contacts={system.GetNumContacts()} "
        f"chassis=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) chassis_speed={vector_norm(vel):+.6f} "
        f"max_chassis_speed={max_speed:+.6f} steering={steering:+.6f} max_steering={max_steering:+.6f} "
        f"wheel0_ang_norm={vector_norm(wheel0_ang):+.6f} rover_mass={rover.GetRoverMass():+.6f} "
        f"steering_profile=piecewise_linear max={MAX_STEERING:.6f}"
    )


def run_visual(duration, step, start_time, peak_time, end_time):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    rover = items["rover"]
    driver = items["driver"]
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetCameraVertical(chrono.CameraVerticalDir_Z)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono Viper rover steering")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 2.5, 1.5), vec(0, 0, 1))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        driver.SetSteering(steering_profile(system.GetChTime(), start_time, peak_time, end_time))
        rover.Update()
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--start-time", type=float, default=0.02)
    parser.add_argument("--peak-time", type=float, default=0.10)
    parser.add_argument("--end-time", type=float, default=0.18)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.start_time, args.peak_time, args.end_time)
    else:
        run_visual(args.duration, args.step, args.start_time, args.peak_time, args.end_time)


if __name__ == "__main__":
    main()
