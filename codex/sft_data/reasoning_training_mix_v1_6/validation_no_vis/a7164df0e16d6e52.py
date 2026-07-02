import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChVisualShapeLine', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChBodyEasyCylinder', 'ChLinkLockRevolute']
PARAMETERS = {'lambda': 0.314159, 'r_front': 0.35, 'r_rear': 0.3, 'trail': 0.08, 'v_x0': 4.0, 'wheel_base': 1.02}
DIAGNOSTICS = ['rear', 'front', 'roll_x', 'steer_z', 'local_marker_frames', 'wheel_base', 'rear_radius', 'front_radius']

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
