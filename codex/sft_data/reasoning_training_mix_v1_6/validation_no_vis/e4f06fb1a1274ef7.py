import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChLinkMotorRotationAngle', 'ChFunctionRamp', 'ChLinkLockCylindrical', 'ChLinkUniversal', 'ChVisualShapeBox', 'ChVisualShapeCylinder', 'ChVisualSystemIrrlicht']
PARAMETERS = {'BEND_ANGLE': 'pi/6', 'HALF_LENGTH': 2.0, 'INPUT_SPEED': 1.0, 'STEP': 0.001}
DIAGNOSTICS = ['input_angle', 'bend_angle', 'omega1_z', 'omega2_z', 'ratio', 'expected_ratio', 'ratio_error']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBody()
    body.SetName("body_from_graph")
    system.Add(body)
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
