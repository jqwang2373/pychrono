import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChLinkLockPrismatic', 'ChLinkLockRevolute', 'ChLinkLockPointPlane']
PARAMETERS = {'D_CONTROL': 400.0, 'N_CHAIN_LINKS': 4, 'P_CONTROL': 20000.0, 'length': 0.5, 'q': [0.02, -0.04, 0.03, -0.015], 'sensor_sum': 3.383616089, 'tip_y_error': 1.836e-05}
DIAGNOSTICS = ['mode', 'N_CHAIN_LINKS', 'length', 'P_CONTROL', 'D_CONTROL', 'joint_count', 'q_sum', 'tip']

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
