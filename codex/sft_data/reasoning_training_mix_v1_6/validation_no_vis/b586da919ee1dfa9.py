import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChVisualShapeLine']
PARAMETERS = {'E': 21000000000.0, 'EA': 210000000.0, 'EI': 175000.0, 'GA': 68627450.0, 'NX': 16, 'NY': 4, 'dx': 0.5, 'dy': 0.5, 'elements_x': 60, 'elements_y': 12, 'nodes': 64, 'tip_load_y': -100000.0, 'total_elements': 72}
DIAGNOSTICS = ['mode', 'NX', 'NY', 'nodes', 'elements_x', 'elements_y', 'total_elements', 'tip']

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
