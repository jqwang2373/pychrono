import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChVisualShapeSegment']
PARAMETERS = {'bed_particles': 720, 'cup': [0.89013, -0.37515, 0.14151], 'cup_H': 0.15, 'cup_R': 0.07, 'cycle_time': 3.45, 'q': [-0.202, 0.704, -2.564, 0.0, 0.0, -2.601], 'q_sum': -4.663380135, 'qd_norm': 9.77221, 'tcp': [0.69214, -0.29515, 0.13687]}
DIAGNOSTICS = ['mode', 'cycle_time', 'joint_count', 'q_sum', 'qd_norm', 'tcp', 'cup', 'bed_particles']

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
