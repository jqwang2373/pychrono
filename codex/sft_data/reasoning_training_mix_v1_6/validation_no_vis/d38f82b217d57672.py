import argparse
import pychrono as chrono

API_TAGS = ['ChWorldFrame.SetYUP', 'HMMWV_Reduced', 'QuatFromAngleY', 'RigidTerrain', 'QuatFromAngleX', 'CameraVerticalDir_Y', 'DriverInputs']
PARAMETERS = {'INIT': [0, 1, 10], 'STEP': 0.003, 'TERRAIN_ROTATION': '-pi/2 about X', 'TIRE': 'TMEASY', 'WORLD_FRAME': 'YUP'}
DIAGNOSTICS = ['model', 'world_frame', 'vertical_axis', 'pos', 'speed', 'max_speed', 'min_y', 'contacts']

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
