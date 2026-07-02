import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyCylinder', 'ChVisualShapeSegment']
PARAMETERS = {'iterations': 26, 'pos_error': 2.622e-08, 'q': [-0.0865, -1.5441, -1.3516, -1.8167, 1.5708, 4.6259], 'q_sum': 1.397828379, 'rot_error': 3.397e-08, 'target_pos': [0.4526, -0.1488, 0.5275]}
DIAGNOSTICS = ['mode', 'target_pos', 'joint_count', 'q_sum', 'pos_error', 'rot_error', 'iterations', 'tip']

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
