import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChContactMaterialNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'SetCollisionSystemType', 'SetRestitution']
PARAMETERS = {'PROJECTILE_OFFSET': 0.26, 'PROJECTILE_SPEED': -1.55, 'RADIUS': 0.14, 'RESTITUTION': [1.0, 0.95, 0.8, 0.1], 'SPACING': 0.287, 'STEP': 0.00075}
DIAGNOSTICS = ['contacts', 'max_contacts', 'rows', 'spheres', 'first_vx', 'projectile_vx', 'row_ke', 'restitution_values']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBodyEasySphere(0.08, 1000.0, True, False)
    body.SetName("visible_sphere_from_graph")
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
