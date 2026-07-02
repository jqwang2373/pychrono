import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasySphere', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'CIRCLE_RADII': [0.3, 0.1], 'CONTACT_DAMPING': 0.0, 'CONTACT_SEGMENTS_PER_ELEMENT': 8, 'CONTACT_STIFFNESS': 1000.0, 'DENSITY': 7800.0, 'ELEMENTS': 32, 'GRAVITY_LOAD_SCALE': 400.0, 'HEIGHT': 0.001, 'LENGTH': 2.0, 'NODES': 33, 'TOTAL_CONTACT_SEGMENTS': 512, 'WIDTH': 0.001, 'YOUNG_MODULUS': 207000000000.0}
DIAGNOSTICS = ['elements', 'nodes', 'contact_connectors', 'segments_per_element', 'total_contact_segments', 'visible_contact_samples', 'large_gap', 'small_gap']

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
