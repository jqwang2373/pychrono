import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChVisualShapeSegment']
PARAMETERS = {'DLS_DAMPING': 0.006, 'HT_TOOL_Z': 0.08, 'IK_MAX_ITERS': 70, 'JOINTS': 6, 'SAMPLE_DT': 0.025, 'STEP': 0.002}
DIAGNOSTICS = ['q', 'q_sum', 'tcp', 'target', 'pos_error', 'rot_error', 'path_max_error', 'path_success']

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
