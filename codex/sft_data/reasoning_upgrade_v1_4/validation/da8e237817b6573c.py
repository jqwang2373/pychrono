import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.robot as turtlebot


STEP = 0.002
LEFT_DRIVE_WHEEL = 0
RIGHT_DRIVE_WHEEL = 1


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


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, -9.81))
    chrono.ChCollisionModel.SetDefaultSuggestedEnvelope(0.0025)
    chrono.ChCollisionModel.SetDefaultSuggestedMargin(0.0025)
    ground = make_ground(system)

    robot = turtlebot.TurtleBot(system, vec(0, 0.2, 0), chrono.QUNIT)
    robot.Initialize()
    return system, {"robot": robot, "ground": ground}


def commanded_speeds(time, turn_left_time, turn_right_time):
    left = -math.pi
    right = -math.pi
    mode = "straight"
    if time >= turn_left_time:
        left = 0.0
        right = -math.pi
        mode = "left_turn"
    if time >= turn_right_time:
        left = -math.pi
        right = 0.0
        mode = "right_turn"
    return left, right, mode


def apply_driver(robot, time, turn_left_time, turn_right_time):
    left, right, mode = commanded_speeds(time, turn_left_time, turn_right_time)
    robot.SetMotorSpeed(left, LEFT_DRIVE_WHEEL)
    robot.SetMotorSpeed(right, RIGHT_DRIVE_WHEEL)
    return left, right, mode


def run_no_vis(duration, step, turn_left_time, turn_right_time):
    system, items = build_system()
    robot = items["robot"]
    max_left_ang = 0.0
    max_right_ang = 0.0
    mode = "straight"
    cmd_left = cmd_right = -math.pi
    while system.GetChTime() < duration - 1e-14:
        cmd_left, cmd_right, mode = apply_driver(robot, system.GetChTime(), turn_left_time, turn_right_time)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_left_ang = max(max_left_ang, vector_norm(robot.GetActiveWheelAngVel(LEFT_DRIVE_WHEEL)))
        max_right_ang = max(max_right_ang, vector_norm(robot.GetActiveWheelAngVel(RIGHT_DRIVE_WHEEL)))

    left_speed = robot.GetActiveWheelSpeed(LEFT_DRIVE_WHEEL)
    right_speed = robot.GetActiveWheelSpeed(RIGHT_DRIVE_WHEEL)
    left_ang = robot.GetActiveWheelAngVel(LEFT_DRIVE_WHEEL)
    right_ang = robot.GetActiveWheelAngVel(RIGHT_DRIVE_WHEEL)
    print(
        f"t={system.GetChTime():.4f} bodies={system.GetNumBodies()} contacts={system.GetNumContacts()} mode={mode} "
        f"cmd_left={cmd_left:+.6f} cmd_right={cmd_right:+.6f} "
        f"left_speed=({left_speed.x:+.6f},{left_speed.y:+.6f},{left_speed.z:+.6f}) "
        f"right_speed=({right_speed.x:+.6f},{right_speed.y:+.6f},{right_speed.z:+.6f}) "
        f"left_ang_norm={vector_norm(left_ang):+.6f} right_ang_norm={vector_norm(right_ang):+.6f} "
        f"max_left_ang_norm={max_left_ang:+.6f} max_right_ang_norm={max_right_ang:+.6f} "
        f"turn_times=({turn_left_time:.3f},{turn_right_time:.3f}) gravity=(0,0,-9.81)"
    )


def run_visual(duration, step, turn_left_time, turn_right_time):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    robot = items["robot"]
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetCameraVertical(chrono.CameraVerticalDir_Z)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono TurtleBot motor schedule")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 1.5, 0.2), vec(0, 0, 0.2))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        apply_driver(robot, system.GetChTime(), turn_left_time, turn_right_time)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--turn-left-time", type=float, default=0.05)
    parser.add_argument("--turn-right-time", type=float, default=0.12)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.turn_left_time, args.turn_right_time)
    else:
        run_visual(args.duration, args.step, args.turn_left_time, args.turn_right_time)


if __name__ == "__main__":
    main()
