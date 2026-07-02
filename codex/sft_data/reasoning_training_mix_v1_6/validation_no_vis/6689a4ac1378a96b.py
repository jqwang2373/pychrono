import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChVisualShapeLine']
PARAMETERS = {'L': 100.0, 'carrier_contact_segments': 24, 'contactStiffness': 10000000.0, 'dynamic_reference': -2.229081157259, 'elements_per_rope': 6, 'nodes_per_rope': 7, 'offset': 0.35, 'static_reference': -2.197321886931, 'useFriction': 1}
DIAGNOSTICS = ['mode', 'L', 'elements_per_rope', 'nodes_per_rope', 'carrier_contact_segments', 'static_reference', 'dynamic_reference', 'testResult']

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
