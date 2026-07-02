import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChLinkLockPrismatic', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ChLoadBodyForce', 'ChLinkMotorRotationSpeed', 'ChFunctionConst']
PARAMETERS = {'DAMPING': 2.8284271247, 'FRICTION_DYNAMIC': 1.4715, 'GEAR_RATIO': -0.3333333333, 'INITIAL_VELOCITY': 10.0, 'LIMIT': 0.95, 'LIMIT_STIFFNESS': 800.0, 'MASS': 0.5, 'STEP': 0.0005, 'STIFFNESS': 100.0}
DIAGNOSTICS = ['x', 'velocity', 'forces', 'bristle', 'gear_w', 'ratio_error', 'spring_lengths', 'max_abs_x']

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
    spring = chrono.ChLinkTSDA()
    spring.SetName("tsda_spring_damper_from_graph")
    # spring.Initialize(body, ground, False, body.GetPos(), ground.GetPos())
    # spring.SetSpringCoefficient(PARAMETERS.get("k", PARAMETERS.get("K", 100.0)))
    # spring.AddVisualShape(chrono.ChVisualShapeSpring(0.04, 60, 8))
    objects["spring_damper"] = spring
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
