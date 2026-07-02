import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChVisualShapeBox']
PARAMETERS = {'MASS': 1.0, 'OMEGA_Z': 31.41592653589793, 'PHI0': 0.017453292519943295, 'RADIUS': 0.01, 'STEP': 0.0005, 'WIDTH': 0.001}
DIAGNOSTICS = ['position', 'vy', 'omega_z', 'rolling_speed', 'height_error', 'path_error', 'max_path_error', 'tilt']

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
