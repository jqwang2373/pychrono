import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChLinkLockRevolute', 'ChVisualShapeLine']
PARAMETERS = {'E': 100000000.0, 'EA': 2000.0, 'EI': 0.0006666666667, 'L': 0.5, 'b': 0.01, 'elements': 10, 'generated_beam': True, 'h': 0.002, 'nodes': 11, 'rho': 1000.0, 'step': 0.0025, 'theta_0p2': -0.843927}
DIAGNOSTICS = ['mode', 'elements', 'nodes', 'generated_beam', 'theta_0p2', 'EA', 'EI', 'tip']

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
    hinge = chrono.ChLinkLockRevolute()
    hinge.SetName("revolute_joint_from_graph")
    objects["revolute_joint"] = hinge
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
