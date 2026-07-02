import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChLinkMotorRotationSpeed', 'ChLinkLockCylindrical', 'ChLinkUniversal', 'ChVisualShapeCylinder', 'ChVisualShapeBox']
PARAMETERS = {'BEND_ANGLE': '45 deg', 'LENGTH': 1.0, 'OMEGA': 10.0, 'RADIUS': 0.3, 'STEP': 0.001}
DIAGNOSTICS = ['omega1_local', 'omega2_local', 'omega2_abs_z', 'analytical_speed', 'speed_error', 'max_abs_speed_error', 'bend_angle', 'input_speed']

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
