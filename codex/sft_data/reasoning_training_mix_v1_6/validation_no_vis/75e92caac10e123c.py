import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChVisualShapeLine', 'ChBodyEasySphere', 'ChBodyEasyBox']
PARAMETERS = {'E': 200000000.0, 'L': 0.4, 'boltD': 0.03, 'bushingD': 0.06, 'h': 0.02, 'meshH': 0.01, 'nModes': 8, 'rho': 7850, 'w': 0.04}
DIAGNOSTICS = ['meshH', 'rho', 'E', 'nModes', 'boltD', 'bushingD', 'nodes', 'tip']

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
