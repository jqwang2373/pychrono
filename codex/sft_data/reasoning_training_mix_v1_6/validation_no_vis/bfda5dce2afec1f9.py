import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChCollisionSystem', 'ChBodyEasyBox', 'TurtleBot', 'SetMotorSpeed', 'GetActiveWheelSpeed', 'GetActiveWheelAngVel', 'ChVisualSystemIrrlicht']
PARAMETERS = {'LEFT_DRIVE_WHEEL': 0, 'MOTOR_SPEED': '-pi', 'RIGHT_DRIVE_WHEEL': 1, 'STEP': 0.002, 'TURN_LEFT_TIME': 0.05, 'TURN_RIGHT_TIME': 0.12}
DIAGNOSTICS = ['bodies', 'contacts', 'mode', 'cmd_left', 'cmd_right', 'left_speed', 'right_speed', 'left_ang_norm']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBodyEasyBox(0.2, 0.1, 0.1, 1000.0, True, False)
    body.SetName("visible_box_from_graph")
    system.AddBody(body)
    objects["body"] = body
    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("motor_driver_from_graph")
    objects["motor"] = motor
    return system, objects

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=1.0e-3)
    args = parser.parse_args()
    print(
        f"api_sketch_only=True no_vis={args.no_vis} duration={args.duration} "
        f"step={args.step} diagnostics={','.join(DIAGNOSTICS[:4])}"
    )

if __name__ == "__main__":
    main()
