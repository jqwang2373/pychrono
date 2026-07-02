import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox']
PARAMETERS = {'n_bodies_list': [20, 40, 100, 400, 1000, 5000], 'omega0': [0.01, 0.03, 0.0], 'sampled_bodies': 50, 'threads': [1, 2, 3, 4, 6, 8, 10, 12]}
DIAGNOSTICS = ['mode', 'nBodiesList', 'threads', 'sampledBodies', 'omega0', 'bodies', 'links']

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
