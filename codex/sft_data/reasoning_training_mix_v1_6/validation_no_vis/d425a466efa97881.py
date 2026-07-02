import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasyBox', 'ChLinkLockRevolute', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ForceFunctor', 'ChVisualShapeSegment']
PARAMETERS = {'ACTUATOR_L0': 0.3535533905932738, 'DAMPING_HA': 200000.0, 'GRAVITY': 9.81, 'INITIAL_PRESSURE': 2000000.0, 'LENGTH': 1.0, 'MASS_ARM': 120.0, 'NOMINAL_FLOW': 2e-05, 'OIL_BULK_MODULUS': 100000000000.0, 'PISTON_AREA': 0.01, 'STEP': 0.001, 'SYSTEM_PRESSURE': 20000000.0}
DIAGNOSTICS = ['angle_z', 'distance', 'target', 'target_error', 'connector_force', 'user_force', 'pressures', 'pressure_delta']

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
    hinge = chrono.ChLinkLockRevolute()
    hinge.SetName("revolute_joint_from_graph")
    objects["revolute_joint"] = hinge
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
