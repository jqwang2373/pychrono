import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyCylinder', 'ChVisualShapeSegment']
PARAMETERS = {'max_damping_path': 502.654825, 'q': [0.0, 0.3613, 0.7226, 0.0, 0.3613, 0.0], 'qd_norm': 3.07812, 'tcp': [-0.067398, -0.15, 0.385156], 'torque_scaled_sum': -0.191626692}
DIAGNOSTICS = ['mode', 'joint_count', 'q_sum', 'qd_norm', 'torque_scaled_sum', 'max_damping_path', 'tcp', 'tip']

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
