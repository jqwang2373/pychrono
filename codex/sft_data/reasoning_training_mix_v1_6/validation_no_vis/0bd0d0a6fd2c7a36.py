import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChCollisionSystem', 'ChContactMaterialSMC', 'ChContactMaterialCompositeSMC', 'AddContactCallback', 'ReportContactCallback', 'ChBodyEasyBox', 'ChVisualSystemIrrlicht']
PARAMETERS = {'BASE_FRICTION': 0.6, 'BOX_INITIAL_SPEED': 5.0, 'HIGH_MU_EFF_Z_NONPOSITIVE': 0.8, 'LOW_MU_EFF_Z_POSITIVE': 0.3, 'STEP': 0.001}
DIAGNOSTICS = ['contacts', 'max_contacts', 'callback_counts', 'box_forces', 'box_speeds', 'reported_contacts', 'reported_force_sums', 'mu_eff_zones']

def build_model():
    system = chrono.ChSystemSMC()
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
