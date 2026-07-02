import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeLine']
PARAMETERS = {'L': 100.0, 'carrierRadius': 0.21, 'contactStiffness': 10000000.0, 'contact_segments': 24, 'elements_per_rope': 6, 'nodes_per_rope': 7, 'offset': 0.35, 'sagA': 0.16, 'sagB': 0.1, 'support_x': 5.0, 'useFriction': 1}
DIAGNOSTICS = ['mode', 'L', 'elements_per_rope', 'nodes_per_rope', 'carrierRadius', 'contact_segments', 'contactStiffness', 'useFriction']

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
