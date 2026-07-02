import argparse
import pychrono as chrono

API_TAGS = ['HMMWV_Full', 'RigidTerrain', 'CirclePath', 'ChPathSteeringController', 'SetLookAheadDistance', 'SetGains', 'DriverInputs']
PARAMETERS = {'GAINS': [0.8, 0, 0], 'LOOKAHEAD': 5.0, 'PATH_LENGTH': 40.0, 'RADIUS': 20.0, 'STEP': 0.002, 'THROTTLE': 0.3}
DIAGNOSTICS = ['path', 'points', 'pos', 'speed', 'max_speed', 'steering', 'max_abs_steering', 'sentinel_target_gap']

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
