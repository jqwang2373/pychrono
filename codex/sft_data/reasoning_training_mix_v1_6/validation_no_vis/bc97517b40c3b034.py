import argparse
import pychrono as chrono

API_TAGS = ['M113', 'TrackShoeType_SINGLE_PIN', 'DrivelineTypeTV_BDS', 'ChTrackedVehicleVisualSystemIrrlicht', 'RigidTerrain', 'ChContactMaterialSMC', 'ChSolver.Type_BARZILAIBORWEIN', 'DriverInputs']
PARAMETERS = {'CONTACT': 'SMC', 'DRIVELINE': 'BDS', 'INIT': [0, 0, 1.1], 'STEP': 0.0005, 'TRACK_SHOE': 'SINGLE_PIN'}
DIAGNOSTICS = ['model', 'mass', 'pos', 'speed', 'max_speed', 'min_z', 'contacts', 'max_contacts']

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
