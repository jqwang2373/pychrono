import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'HCB': 'RBE2', 'elements': ['C3D4', 'C3D10', 'C3D8', 'C3D20', 'C3D20R'], 'nModes': 5, 'source_result': 0.0005885208722206333, 'tips': [[-1.3975328e-05, -8.83250776e-05, 9.86454888e-07], [-1.73664007e-05, -0.000104237155, 1.86678663e-10], [-1.70545446e-05, -0.000103215074, 6.31348275e-08], [-1.72124324e-05, -0.000104326514, -9.10211089e-11], [-1.72278715e-05, -0.00010486354, 5.83371018e-08]]}
DIAGNOSTICS = ['mode', 'elements', 'nModes', 'HCB', 'source_result', 'tip_sum_replay', 'bodies', 'links']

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
