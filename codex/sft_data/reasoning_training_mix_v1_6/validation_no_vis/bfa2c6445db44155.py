import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChLoadContainer', 'ChLoadBodyTorque', 'ChLoadBodyForce', 'ChVisualShapeSphere', 'ChVisualShapeCylinder']
PARAMETERS = {'ANGLE_XX': 3.141592653589793, 'ANGLE_YY': 1.5707963267948966, 'ANGLE_ZZ': 1.5707963267948966, 'END_TIME': 4.0, 'HALF_SIZE': 0.25, 'INERTIA': [0.2, 0.2, 0.2], 'LOCAL_SENSOR': [0.05, 0.05, 0.05], 'MASS': 2.0, 'STEP': 0.001}
DIAGNOSTICS = ['t', 'omega_local', 'omega_norm', 'max_omega', 'rot', 'sensor', 'acc_local', 'acc_norm']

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
