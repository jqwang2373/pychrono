import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeSegment']
PARAMETERS = {'best_r': [0.0397103985184, 0.0864875405012, 0.11875], 'best_x': [0.281653281859, 0.616708858237, 0.873968638839], 'generations': 10, 'mesh_size': 0.0625, 'n_modes': 8, 'objective': 22.474560278, 'population': 100, 'surrogate_fmin': 117.525439722, 'volume_wz': 0.352618862976}
DIAGNOSTICS = ['mode', 'generations', 'population', 'nModes', 'meshSize', 'best_x', 'best_r', 'volume_preserving_wz']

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
