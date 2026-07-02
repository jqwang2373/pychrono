import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChLinkLockPrismatic', 'ChLinkForce', 'ChForce', 'ChFunctionSine', 'ChVisualShapeCylinder', 'ChVisualShapeBox']
PARAMETERS = {'AMPLITUDE': 4.0, 'FREQUENCY': 1.0, 'SLIDER_MASS': 1.0, 'STEP': 0.001}
DIAGNOSTICS = ['force', 'slider_link', 'slider_body', 'expected', 'errors', 'pair_gap', 'max_gap', 'max_speed']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBody()
    body.SetName("body_from_graph")
    system.Add(body)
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
