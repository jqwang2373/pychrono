import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'CIRCLE_RADII': [0.2, 0.1], 'CONTACT_DAMPING': 20.0, 'CONTACT_STIFFNESS': 1000.0, 'ELEMENTS': 8, 'HEIGHT': 0.001, 'LENGTH': 2.0, 'WIDTH': 0.001, 'YOUNG_MODULUS': 207000000000.0}
DIAGNOSTICS = ['elements', 'nodes', 'contact_segments', 'large_gap', 'small_gap', 'min_abs_gap', 'tip', 'EA']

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
