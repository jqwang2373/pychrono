import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChVisualShapeSegment', 'ChVisualShapeBox']
PARAMETERS = {'BELT_PATCHES': 32, 'OMEGA_FINAL': 12.0, 'PULLEY_SPACING': 0.3141592653589793, 'RADIUS_PULLEY': 0.09995, 'STEP': 0.001, 'T_ACC_END': 0.6, 'T_ACC_START': 0.05}
DIAGNOSTICS = ['drive_angle', 'drive_omega', 'belt_speed', 'max_belt_speed', 'sample_patch', 'path_length', 'patches', 'radius']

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
