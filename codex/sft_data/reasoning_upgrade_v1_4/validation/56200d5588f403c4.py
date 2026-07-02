import argparse
import math
from pathlib import Path

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.robot as robosimian

STEP = 0.001


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def create_terrain(system, robot, length=8.0, width=2.0):
    ground_mat = chrono.ChContactMaterial.DefaultMaterial(system.GetContactMethod())
    ground_mat.SetFriction(0.8)
    ground_mat.SetRestitution(0.0)
    if system.GetContactMethod() == chrono.ChContactMethod_SMC:
        chrono.CastToChContactMaterialSMC(ground_mat).SetYoungModulus(1.0e7)

    z = robot.GetWheelPos(robosimian.FR).z - 0.15
    ground = chrono.ChBody()
    ground.SetFixed(True)
    ground.EnableCollision(True)
    ground.AddCollisionShape(
        chrono.ChCollisionShapeBox(ground_mat, length, width, 0.2),
        chrono.ChFramed(vec(length / 4.0, 0, z - 0.1), chrono.QUNIT),
    )
    box = chrono.ChVisualShapeBox(length, width, 0.2)
    box.SetTexture(chrono.GetChronoDataFile("textures/pinkwhite.png"), 10 * length, 10 * width)
    ground.AddVisualShape(box, chrono.ChFramed(vec(length / 4.0, 0, z - 0.1), chrono.QUNIT))
    system.AddBody(ground)
    return ground, z


def set_contact_properties(robot):
    friction = 0.8
    young = 1.0e7
    restitution = 0.0
    robot.GetSledContactMaterial().SetFriction(friction)
    robot.GetSledContactMaterial().SetRestitution(restitution)
    robot.GetWheelContactMaterial().SetFriction(friction)
    robot.GetWheelContactMaterial().SetRestitution(restitution)
    if robot.GetSystem().GetContactMethod() == chrono.ChContactMethod_SMC:
        chrono.CastToChContactMaterialSMC(robot.GetSledContactMaterial()).SetYoungModulus(young)
        chrono.CastToChContactMaterialSMC(robot.GetWheelContactMaterial()).SetYoungModulus(young)


def build_driver(mode):
    if mode == "walk":
        driver = robosimian.RS_Driver("", chrono.GetChronoDataFile("robot/robosimian/actuation/walking_cycle.txt"), "", True)
        locomotion = robosimian.LocomotionMode_WALK
    elif mode == "drive":
        driver = robosimian.RS_Driver(
            chrono.GetChronoDataFile("robot/robosimian/actuation/driving_start.txt"),
            chrono.GetChronoDataFile("robot/robosimian/actuation/driving_cycle.txt"),
            chrono.GetChronoDataFile("robot/robosimian/actuation/driving_stop.txt"),
            True,
        )
        locomotion = robosimian.LocomotionMode_DRIVE
    else:
        raise ValueError(f"unsupported RoboSimian mode {mode}")
    return driver, locomotion


def build_system(mode="walk"):
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.GetSolver().AsIterative().SetMaxIterations(200)
    system.SetSolverType(chrono.ChSolver.Type_BARZILAIBORWEIN)
    system.SetGravitationalAcceleration(vec(0, 0, -9.8))

    robot = robosimian.RoboSimian(system, True, True)
    robot.SetOutputDirectory(str(Path(".").resolve() / "ROBOSIMIAN_RIGID_CURATED"))
    robot.Initialize(chrono.ChCoordsysd(vec(0, 0, 0), chrono.QuatFromAngleX(chrono.CH_PI)))

    driver, locomotion = build_driver(mode)
    callback = robosimian.RS_DriverCallback(robot)
    driver.RegisterPhaseChangeCallback(callback)
    driver.SetTimeOffsets(0.05, 0.05)
    robot.SetDriver(driver)

    ground, ground_z = create_terrain(system, robot)
    set_contact_properties(robot)
    robot.GetChassisBody().SetFixed(False)

    return system, {"robot": robot, "driver": driver, "callback": callback, "ground": ground, "ground_z": ground_z, "locomotion": locomotion}


def run_no_vis(duration, step, mode):
    system, items = build_system(mode)
    robot = items["robot"]
    max_chassis_speed = 0.0
    max_wheel_height = -1.0e9
    min_wheel_height = 1.0e9
    while system.GetChTime() < duration - 1.0e-14:
        robot.DoStepDynamics(min(step, duration - system.GetChTime()))
        chassis_speed = norm(robot.GetChassisBody().GetPosDt())
        max_chassis_speed = max(max_chassis_speed, chassis_speed)
        for limb in [robosimian.FL, robosimian.FR, robosimian.RL, robosimian.RR]:
            wheel_z = robot.GetWheelPos(limb).z
            max_wheel_height = max(max_wheel_height, wheel_z)
            min_wheel_height = min(min_wheel_height, wheel_z)

    chassis = robot.GetChassisBody()
    pos = chassis.GetPos()
    vel = chassis.GetPosDt()
    wheel_fr = robot.GetWheelPos(robosimian.FR)
    print(
        f"t={system.GetChTime():.4f} mode={mode} bodies={system.GetNumBodies()} contacts={system.GetNumContacts()} "
        f"chassis=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) chassis_speed={norm(vel):+.6f} max_chassis_speed={max_chassis_speed:+.6f} "
        f"fr_wheel=({wheel_fr.x:+.6f},{wheel_fr.y:+.6f},{wheel_fr.z:+.6f}) min_wheel_z={min_wheel_height:+.6f} max_wheel_z={max_wheel_height:+.6f} "
        f"terrain_z={items['ground_z']:+.6f} friction=0.8 young=1e7 driver_offsets=(0.05,0.05)"
    )


def run_visual(duration, step, mode):
    import pychrono.irrlicht as chronoirr

    system, items = build_system(mode)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetCameraVertical(chrono.CameraVerticalDir_Z)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono RoboSimian rigid terrain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1, -2.75, 0.2), vec(1, 0, 0))
    vis.AddLight(vec(100, 100, 100), 290)
    vis.AddLight(vec(100, -100, 80), 190)
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        items["robot"].DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--mode", choices=["walk", "drive"], default="walk")
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.mode)
    else:
        run_visual(args.duration, args.step, args.mode)


if __name__ == "__main__":
    main()
