import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChLinkLockRevolute', 'ChLinkForce', 'ChVisualShapeBox', 'ChVisualShapeCylinder']
PARAMETERS = {'D_CONTROL': 20.0, 'GRAVITY': [0.0, -9.81, 0.0], 'L1': 0.5, 'L2': 1.0, 'L3': 1.0, 'STEP': 0.005, 'TARGET_OMEGA_Z': 5.0}
DIAGNOSTICS = ['omega_z', 'target_omega', 'omega_error', 'control_torque', 'max_abs_torque', 'coupler_mid', 'joint_gaps', 'loop_error']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBodyEasyBox(0.2, 0.1, 0.1, 1000.0, True, False)
    body.SetName("visible_box_from_graph")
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
