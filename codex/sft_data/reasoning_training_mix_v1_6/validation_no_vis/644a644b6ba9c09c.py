import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChLinkLockRevolute', 'ChLinkLockSpherical', 'ChVisualShapeBox', 'ChVisualShapeSphere', 'ChVisualShapeCylinder']
PARAMETERS = {'GRAVITY': 9.81, 'INERTIA_XX': [10.0, 7.0, 6.0], 'INERTIA_XY': [1.0, 2.0, 3.0], 'MASS': 25.0, 'S': 0.1, 'STEP': 0.001, 'SX': 0.3}
DIAGNOSTICS = ['centered_norm', 'offset_norm', 'diff_norm', 'max_diff_norm', 'root_gap_centered', 'elbow_gap_centered', 'root_gap_offset', 'elbow_gap_offset']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBody()
    body.SetName("body_from_graph")
    system.Add(body)
    objects["body"] = body
    hinge = chrono.ChLinkLockRevolute()
    hinge.SetName("revolute_joint_from_graph")
    objects["revolute_joint"] = hinge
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
