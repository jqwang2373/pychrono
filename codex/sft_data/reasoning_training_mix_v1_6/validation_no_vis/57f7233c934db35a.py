import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChVisualShapeBox', 'ChVisualShapeSphere', 'ChLinkRevolute', 'ChFramed', 'ChVisualSystemIrrlicht']
PARAMETERS = {'CONSTRAINTS': 5, 'GROUND_POS': [0.0, 0.0, -0.2], 'HINGE': [0.1, 0.5, 0.0], 'STEP': 0.005}
DIAGNOSTICS = ['hinge', 'swing_pos', 'swing_speed', 'hinge_error', 'max_hinge_error', 'constraint_norm', 'max_constraint_norm', 'constraints']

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
