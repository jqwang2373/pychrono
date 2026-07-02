import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasyCylinder', 'ChBodyEasySphere', 'ChLinkMotorRotationSpeed', 'ChFunctionConst', 'ChLinkLockRevolute', 'ChLinkLockPrismatic', 'ChFramed', 'ChVector3d', 'ChVisualSystemIrrlicht']
PARAMETERS = {'CRANK_RADIUS': 0.4, 'CRANK_THICKNESS': 0.1, 'MOTOR_SPEED': 'pi rad/s', 'ROD_LENGTH': 1.5, 'STEP': 0.001}
DIAGNOSTICS = ['motor_angle', 'motor_speed', 'piston_x', 'piston_vx', 'rod_x', 'joint_count']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBodyEasySphere(0.08, 1000.0, True, False)
    body.SetName("visible_sphere_from_graph")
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
