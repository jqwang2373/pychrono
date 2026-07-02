import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChVisualShapeLine']
PARAMETERS = {'EA': 10000.0, 'EI': 0.64, 'L': 1.0, 'amplitude': 0.02233458, 'dmFList': [0.5, 0.75, 0.9], 'nElements': 16, 'nMasses': 16, 'nominalAmplitude': 0.02233458, 'step': 0.0004, 'vALE_target': 5.4}
DIAGNOSTICS = ['mode', 'L', 'nElements', 'nMasses', 'vALE_target', 'vALE_now', 'sALE', 'nominalAmplitude']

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
