import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChLinkMotorRotationAngle', 'ChFunctionSine', 'ChVector3d', 'ChVisualSystemIrrlicht']
PARAMETERS = {'GRAVITY': 9.81, 'LENGTH': 1.0, 'MASS': 1.0, 'OMEGA': 0.5, 'STEP': 0.001, 'WIDTH': 0.055}
DIAGNOSTICS = ['motor_count', 'phi0', 'relative_angle', 'desired_angles', 'angle_errors', 'tip_position']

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
