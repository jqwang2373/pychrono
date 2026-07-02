import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'L': 1.0, 'force': [0.0, -0.001, 0.0], 'maxDisp': 0.017328, 'meshOrder': 1, 'spectralRadius': 0.7, 'tip_source': [1.000397, 0.085249, 0.127505], 'visibleNodes': 117, 'wy': 0.1, 'wz': 0.12}
DIAGNOSTICS = ['mode', 'L', 'wy', 'wz', 'meshOrder', 'force', 'spectralRadius', 'visibleNodes']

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
