import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChVisualShapeLine', 'ChBodyEasySphere', 'ChBodyEasyBox']
PARAMETERS = {'E': 1000000.0, 'L': 1.0, 'a': 0.1, 'meshH': 0.2, 'nModes': 4, 'rho': 1000, 'targetTipY': -0.06953224923173523}
DIAGNOSTICS = ['meshH', 'rho', 'E', 'nModes', 'targetTipY', 'support', 'nodes', 'tip']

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
