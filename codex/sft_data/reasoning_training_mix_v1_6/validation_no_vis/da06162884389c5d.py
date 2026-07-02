import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeLine', 'ChVisualShapeSpring']
PARAMETERS = {'EI': 1.0, 'END_TIME': 4.0, 'GRAVITY': 9.81, 'LENGTH': 2.0, 'MASS': 2.0, 'RHO_A': 1.0, 'ROTATIONAL_SPRING_STIFFNESS': 32.0, 'SEGMENTS': 64, 'SEGMENT_LENGTH': 0.03125, 'SEGMENT_WIDTH': 0.05, 'STEP': 0.001}
DIAGNOSTICS = ['t', 'segments', 'L', 'segment_length', 'polyline_length', 'avg_segment', 'min_segment', 'max_segment']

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
