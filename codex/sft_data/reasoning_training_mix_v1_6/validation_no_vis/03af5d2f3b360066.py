import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'HMMWV_Full', 'RigidTerrain', 'ChContactMaterialNSC', 'ChROSClockHandler', 'ChROSDriverInputsHandler', 'ChROSBodyHandler']
PARAMETERS = {'drive': 'AWD', 'engine': 'SHAFTS', 'handlers': ['clock', 'driver_inputs', 'vehicle_state'], 'steering': 'PITMAN_ARM', 'terrain_friction': 0.9, 'tire': 'TMEASY', 'transmission': 'AUTOMATIC_SHAFTS'}
DIAGNOSTICS = ['mode', 'vehicle', 'engine', 'transmission', 'drive', 'steering', 'tire', 'terrain_friction']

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
