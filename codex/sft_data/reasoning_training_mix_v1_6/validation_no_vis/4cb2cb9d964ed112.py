import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChLinkLockRevolute', 'ChLinkLimit', 'ChVisualShapeCylinder', 'ChVisualSystemIrrlicht']
PARAMETERS = {'GRAVITY': [0, -9.81, 0], 'MAX_ANGLE': '0.75*pi', 'MIN_ANGLE': 0.0, 'PENDULUM_LENGTH': 1.5, 'STEP': 0.001}
DIAGNOSTICS = ['angle', 'omega_z', 'limits', 'margins', 'range_seen', 'pos', 'limit_violation']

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
