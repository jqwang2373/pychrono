import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChVisualShapeLine', 'ChVisualShapeSegment', 'numpy.linalg.eigvals']
PARAMETERS = {'DOF': 15, 'EA_REDUCED': 2070.0, 'EI': 17.25, 'ELEMENTS': 4, 'LENGTH': 2.0, 'NODE_COUNT': 5, 'RHO_A': 78.0, 'STEP': 1e-05, 'TIP_LOAD_Y': -1000.0}
DIAGNOSTICS = ['tip', 'eigen_f6', 'eigen_reference', 'eigen_error', 'linear_tip_y', 'replay_scale', 'regression', 'reference']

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
