import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChLinkMotorRotationSpeed', 'ChLinkMotorRotationAngle', 'ChLinkMotorLinearPosition', 'ChLinkMotorLinearSpeed', 'ChFunctionConst', 'ChFunctionSine', 'ChBodyEasyBox', 'ChBodyEasyCylinder', 'ChVisualSystemIrrlicht']
PARAMETERS = {'ANGLE_AMPLITUDE': 0.55, 'ANGLE_FREQUENCY': 0.5, 'LINEAR_POSITION_AMPLITUDE': 0.55, 'LINEAR_SPEED_AMPLITUDE': 1.15, 'ROT_SPEED': 'pi/2', 'STEP': 0.002}
DIAGNOSTICS = ['rot_speed', 'rot_angle', 'lin_pos', 'lin_speed', 'max_errors']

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
