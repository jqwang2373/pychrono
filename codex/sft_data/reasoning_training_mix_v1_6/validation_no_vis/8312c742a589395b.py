import argparse
import pychrono as chrono

API_TAGS = ['WheeledVehicle', 'ReadEngineJSON', 'ReadTransmissionJSON', 'ReadTireJSON', 'ChPowertrainAssembly', 'ExportComponentList', 'RigidTerrain', 'DriverInputs']
PARAMETERS = {'STEP': 0.002, 'THROTTLE': 0.25, 'TIRE_JSON': 'hmmwv/tire/HMMWV_Pac02Tire.json', 'VEHICLE_JSON': 'hmmwv/vehicle/HMMWV_Vehicle.json'}
DIAGNOSTICS = ['vehicle_json', 'tires', 'component_json_len', 'component_count', 'pos', 'speed', 'max_speed', 'driver_inputs']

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
