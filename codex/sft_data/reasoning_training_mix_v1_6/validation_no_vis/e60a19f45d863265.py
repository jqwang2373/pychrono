import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChLinkLockRevolute', 'ChLinkMotorRotationSpeed', 'ChLinkLockGear', 'ChLinkLockPulley', 'ChVisualShapeSegment']
PARAMETERS = {'MOTOR_SPEED': 6.0, 'RAD_A': 2.0, 'RAD_B': 4.0, 'RAD_C': 10.0, 'RAD_D': 5.0, 'RAD_E': 2.0, 'STEP': 0.001}
DIAGNOSTICS = ['omega', 'ratios', 'carrier_angle', 'carrier_speed', 'max_carrier_speed', 'belt_spans', 'max_belt_speed', 'motor_speed']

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
    hinge = chrono.ChLinkLockRevolute()
    hinge.SetName("revolute_joint_from_graph")
    objects["revolute_joint"] = hinge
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
