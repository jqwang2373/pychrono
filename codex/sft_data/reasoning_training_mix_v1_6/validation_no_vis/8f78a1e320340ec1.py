import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChBodyEasyBox', 'ChBody', 'ChCollisionShapeSphere', 'ChVisualShapeSphere', 'ChVisualShapeBox', 'ChContactMaterialSMC']
PARAMETERS = {'INITIAL_OMEGA': [0, 0.4, 200], 'MASS': 0.01, 'RADIUS': 0.2, 'STEM_RADIUS': 0.04, 'STEP': 0.0002}
DIAGNOSTICS = ['pos', 'omega', 'main_center', 'stem_center', 'tilt', 'max_tilt', 'spin_energy', 'max_spin']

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
