import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChVisualShapeSegment', 'ChVisualShapeLine']
PARAMETERS = {'GRAVITY': 9.81, 'LENGTH': 0.8, 'MASS': 2.5, 'REFERENCE_SUM_P0': -1.0825265797698322, 'STEP': 0.001}
DIAGNOSTICS = ['p0', 'p1', 'v0', 'v1', 'constraints', 'max_abs_constraint', 'result', 'reference']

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
