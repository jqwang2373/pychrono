import argparse
import pychrono as chrono

API_TAGS = ['HMMWV_Full', 'RigidTerrain', 'ChContactMaterialSMC', 'DoubleLaneChangePath', 'ChPathFollowerDriver', 'SetLookAheadDistance', 'SetGains', 'DriverInputs', 'ChWheeledVehicleVisualSystemIrrlicht']
PARAMETERS = {'LOOKAHEAD': 5.0, 'SPEED_GAINS': [0.4, 0, 0], 'STEERING_GAINS': [0.8, 0, 0], 'STEP': 0.002, 'TARGET_SPEED': 12.0}
DIAGNOSTICS = ['mass', 'pos', 'speed', 'max_speed', 'target_speed', 'throttle', 'max_throttle', 'steering']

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
    material = "choose ChContactMaterialNSC or ChContactMaterialSMC to match the system"
    objects["contact_material_note"] = material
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
