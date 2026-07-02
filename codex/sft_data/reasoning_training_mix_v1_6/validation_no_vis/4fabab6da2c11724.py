import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasyCylinder', 'ChVisualShapeBox', 'ChVisualShapeSphere']
PARAMETERS = {'LENGTH': 0.8, 'STEP': 0.004, 'TREE0_LINKS': 2, 'TREE1_LINKS': 7}
DIAGNOSTICS = ['tree0_q_norm', 'tree1_q_norm', 'tree1_offsets_norm', 'tree0_q', 'tree1_q', 'tree1_offsets', 'tip0', 'tip1']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.08, 0.2, 1000.0, True, False)
    body.SetName("visible_cylinder_from_graph")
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
