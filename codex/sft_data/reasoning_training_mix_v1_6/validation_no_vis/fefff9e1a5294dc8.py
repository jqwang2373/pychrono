import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChVisualShapeLine', 'ChVisualShapeSegment', 'ChBodyEasySphere', 'ChBodyEasyBox']
PARAMETERS = {'DAMPING': 0.045, 'EA': 52500000.0, 'EI': 10937.5, 'ELEMENTS': 25, 'LENGTH': 1.0, 'RHO_A': 10.0, 'STEP': 0.002}
DIAGNOSTICS = ['nodes', 'elements', 'tip', 'tip_speed', 'max_tip_speed', 'theta', 'omega', 'chord_length']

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
