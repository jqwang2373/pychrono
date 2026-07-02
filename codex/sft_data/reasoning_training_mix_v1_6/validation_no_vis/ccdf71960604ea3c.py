import argparse
import pychrono as chrono

API_TAGS = ['WheeledVehicle', 'WheeledTrailer', 'TMeasyTire', 'ReadEngineJSON', 'ReadTransmissionJSON', 'ChPowertrainAssembly', 'RigidTerrain', 'DriverInputs']
PARAMETERS = {'STEP': 0.002, 'THROTTLE': 0.25, 'TRAILER_JSON': 'ultra_tow/UT_Trailer.json', 'VEHICLE_JSON': 'sedan/vehicle/Sedan_Vehicle.json'}
DIAGNOSTICS = ['vehicle', 'trailer', 'axles', 'sedan', 'trailer_pos', 'hitch_distance', 'max_hitch_distance', 'speed']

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
