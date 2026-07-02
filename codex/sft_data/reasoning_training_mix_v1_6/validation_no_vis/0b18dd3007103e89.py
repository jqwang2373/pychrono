import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChLinkLockPointLine', 'ChLinkLockSpherical']
PARAMETERS = {'BODY_LENGTH': 0.6, 'BODY_WIDTH': 0.2, 'JOINT_Z_OFFSET': 0.1, 'MASS': 2.0, 'N_BODIES': 4, 'STEP': 0.001}
DIAGNOSTICS = ['first', 'last', 'min_last_y', 'support_lateral_gap', 'max_support_lateral_gap', 'spherical_gaps', 'max_spherical_gap', 'chain_metric']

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
