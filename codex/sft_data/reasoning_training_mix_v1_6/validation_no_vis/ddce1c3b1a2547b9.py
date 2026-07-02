import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'CONTACT_DAMPING': 100.0, 'CONTACT_STIFFNESS': 100000.0, 'DAMPING_WHEEL_1': 1.0, 'DISTANCE_WHEELS': 2.0, 'DRY_FRICTION': 0.5, 'ELEMENTS': 32, 'ELEMENTS_PER_SECTION': 8, 'NODE_COUNT': 32, 'PRESTRETCH': -0.002, 'SECTIONS': 4, 'TORQUE_Z': -20.0, 'WHEEL_RADIUS': 0.5}
DIAGNOSTICS = ['time', 'elements', 'nodes', 'sections', 'contact_segments', 'contact_markers', 'patches', 'path_length']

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
