import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChVisualShapeSegment']
PARAMETERS = {'model': 'UR5', 'nJoints': 6, 'q': [0.06, -0.18, 0.31, 0.12, 0.28, 0.13256631], 'q_sum_source': 0.72256631, 'qd_norm': 5.619852, 'tcp': [0.191163, -0.812188, 0.277561], 'trajectory_segments': 4}
DIAGNOSTICS = ['mode', 'model', 'nJoints', 'joint_count', 'q_sum', 'q_sum_source', 'qd_norm', 'tcp']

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
