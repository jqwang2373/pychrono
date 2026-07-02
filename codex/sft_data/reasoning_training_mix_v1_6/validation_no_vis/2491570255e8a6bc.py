import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'DENSITY': 7800.0, 'EA': 10000000.0, 'EI': 20.833333333333332, 'ELEMENTS': 16, 'GA': 3267973.8562091505, 'HEIGHT': 0.005, 'LENGTH': 2.0, 'STEP': 0.002, 'TIME_SCALE': 20.0, 'WIDTH': 0.01, 'YOUNG_MODULUS': 200000000000.0}
DIAGNOSTICS = ['source_t', 'elements', 'nodes_per_beam', 'GE_tip', 'ANCF_base_x', 'ANCF_phi', 'ANCF_tip', 'EA']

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
