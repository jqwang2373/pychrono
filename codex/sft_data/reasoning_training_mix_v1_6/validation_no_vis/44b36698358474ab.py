import argparse
import pychrono as chrono

API_TAGS = ['HMMWV_Full', 'SetEngineType', 'SetTransmissionType', 'EngineModelType_SHAFTS', 'EngineModelType_SIMPLE', 'TransmissionModelType_AUTOMATIC_SHAFTS', 'TransmissionModelType_AUTOMATIC_SIMPLE_MAP', 'RigidTerrain', 'DriverInputs']
PARAMETERS = {'DEFAULT_POWERTRAIN': 'SHAFTS/AUTOMATIC_SHAFTS', 'FRICTION': 0.9, 'STEP': 0.001, 'TIRE': 'TMEASY'}
DIAGNOSTICS = ['powertrain', 'mass', 'pos', 'speed', 'max_speed', 'throttle', 'steering', 'braking']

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
