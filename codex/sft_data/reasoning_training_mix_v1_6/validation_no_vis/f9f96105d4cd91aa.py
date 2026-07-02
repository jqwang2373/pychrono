import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ChVisualShapeSegment']
PARAMETERS = {'DAMPING': 1.0, 'INITIAL_X': 1.05, 'LOAD': 10.0, 'MASS': 1.0, 'OMEGA': '4*pi', 'REPLAY_STEP': 0.001, 'REST_LENGTH': 1.0, 'SOURCE_STEP': 0.005, 'STIFFNESS': 100.0}
DIAGNOSTICS = ['python_pos', 'python_vel', 'python_norm', 'python_load', 'symbolic_pos', 'symbolic_vel', 'symbolic_norm', 'symbolic_load']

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
