import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChContactMaterialSMC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChVisualShapeSegment']
PARAMETERS = {'CONTACT_DAMPING': 20.0, 'CONTACT_STIFFNESS': 200000.0, 'FRICTION': 0.2, 'MASS': 0.2, 'N_SPHERES': 5, 'RADIUS': 0.1, 'STEP': 0.0005, 'TOP_SIZE': 0.8, 'TOP_THICKNESS': 0.05}
DIAGNOSTICS = ['avg_sphere_z', 'min_sphere_z', 'max_sphere_z', 'avg_sphere_speed', 'max_sphere_speed', 'top_z', 'top_vz', 'top_omega']

def build_model():
    system = chrono.ChSystemSMC()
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
