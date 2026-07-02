import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChVisualShapeLine']
PARAMETERS = {'E': 207000000000.0, 'EA': 10350000000.0, 'EI': 215625000.0, 'GA': 3382337000.0, 'L': 2.0, 'elements': 16, 'force': [44194170.0, -44194170.0, 0], 'nodes': 17, 'phi': 0.7853981633974483, 'reference_tip_y': -2.211502835381, 'torque_z': -500000000.0}
DIAGNOSTICS = ['mode', 'elements', 'nodes', 'EA', 'EI', 'GA', 'force', 'torque_z']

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
