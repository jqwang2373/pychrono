import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'L': 1.0, 'acceleration': [-19.947995922, -2.633805829, 0.0], 'elements': 8, 'lElem': 0.125, 'nodes': 9, 'rotation_z': -0.407392787, 'sensor_body': [0.887266015, -0.40835727, 0.0], 'tip': [0.900385718, -0.415188258, 0.0], 'velocity': [-1.76108367, -3.676201456, 0.0]}
DIAGNOSTICS = ['mode', 'elements', 'nodes', 'lElem', 'tip', 'sensor_body', 'velocity', 'acceleration']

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
