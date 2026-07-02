import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChLinkLockRevolute', 'ChVisualShapeSegment']
PARAMETERS = {'A': 0.5, 'B': 0.05, 'GRAVITY': 9.81, 'INITIAL_ANGLE': -0.85, 'INITIAL_OMEGA': 2.0, 'LENGTH': 1.0, 'MASS': 12.0, 'STEP': 0.001, 'WIDTH': 0.1}
DIAGNOSTICS = ['pos', 'tip', 'angle_z', 'omega_z', 'pivot_error', 'max_pivot_error', 'inertia_pivot_z', 'energy_delta']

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
