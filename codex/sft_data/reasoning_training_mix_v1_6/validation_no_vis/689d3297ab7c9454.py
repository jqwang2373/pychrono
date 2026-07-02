import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBody', 'ChVisualShapeBox']
PARAMETERS = {'INERTIA_XX': [6.0, 1.0, 6.0], 'INERTIA_XY': [0.0, 1.0, 0.0], 'INITIAL_OMEGA': [0.0, 50.0, 20.0], 'INITIAL_VELOCITY': [0.2, 0.0, 0.0], 'MASS': 2.0, 'result': 5.511008835}
DIAGNOSTICS = ['mode', 'native_disp', 'user_disp', 'disp_diff', 'rot_diff', 'result', 'bodies']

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
