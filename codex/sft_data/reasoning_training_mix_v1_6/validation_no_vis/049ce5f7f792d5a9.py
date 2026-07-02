import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasyCylinder', 'ChLinkMotorRotationSpeed', 'ChLinkLockRevolute', 'ChLinkLockPrismatic', 'ChFunctionConst', 'ChVisualSystemIrrlicht']
PARAMETERS = {'ANGULAR_SPEED': 'pi rad/s', 'CRANK_CENTER': [-1.0, 0.5, 0.0], 'CRANK_RADIUS': 0.4, 'ROD_LENGTH': 1.5, 'STEP': 0.001}
DIAGNOSTICS = ['crank_angle', 'piston_x', 'piston_vx', 'travel', 'expected_x', 'kinematic_error', 'motor_speed']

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
