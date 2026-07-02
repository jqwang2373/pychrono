import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChLinkLockPrismatic', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ChFunctionConst', 'ChForce']
PARAMETERS = {'DAMPING': 8.0, 'FORCE_BOUNDS': [1.0, 1000.0], 'GENERATIONS': 2, 'INITIAL_DISPLACEMENT': -0.08, 'INITIAL_VELOCITY': 1.0, 'LENGTH': 0.5, 'OBJECTIVE_STEPS': 1000, 'POPULATION': 10, 'RANGE_REDUCTION': 0.7, 'REFERENCE_FORCE': 80.0, 'REFERENCE_MASS': 1.6, 'REFERENCE_STIFFNESS': 4000.0, 'SEED': 0, 'SENSOR_STEP': 0.002, 'T_END': 1.0}
DIAGNOSTICS = ['generations', 'population', 'evaluations', 'best_mass', 'best_spring', 'best_force', 'best_error', 'expected_optimum']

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
    spring = chrono.ChLinkTSDA()
    spring.SetName("tsda_spring_damper_from_graph")
    # spring.Initialize(body, ground, False, body.GetPos(), ground.GetPos())
    # spring.SetSpringCoefficient(PARAMETERS.get("k", PARAMETERS.get("K", 100.0)))
    # spring.AddVisualShape(chrono.ChVisualShapeSpring(0.04, 60, 8))
    objects["spring_damper"] = spring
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
