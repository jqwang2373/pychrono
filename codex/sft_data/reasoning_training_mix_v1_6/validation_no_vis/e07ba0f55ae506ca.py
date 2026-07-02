import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyCylinder', 'ChLinkRSDA', 'ChVisualShapeRotSpring', 'ChVisualShapeSegment', 'ChLinkRSDA', 'ChVisualShapeRotSpring']
PARAMETERS = {'max_tsd_damping': 2010.619298, 'q': [1.4451, 0.0, -0.7226, 0.0, 0.0, 0.0], 'q_sum': 0.72256631, 'qd_norm': 5.619852, 'tcp': [0.248922, 0.773615, 0.385484]}
DIAGNOSTICS = ['mode', 'joint_count', 'q_sum', 'qd_norm', 'max_tsd_damping', 'tcp', 'tip', 'bodies']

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
    torsion = chrono.ChLinkRSDA()
    torsion.SetName("rsda_rotational_spring_from_graph")
    objects["rotational_spring"] = torsion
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
