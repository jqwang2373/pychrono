import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChContactMaterialSMC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChTriangleMeshConnected', 'ChVisualShapeTriangleMesh', 'ChVisualShapeSegment']
PARAMETERS = {'CONTACT_DAMPING': 0.0, 'CONTACT_STIFFNESS': 100000.0, 'FRICTION': 0.2, 'GRAVITY': 10.0, 'MASS': 1.6, 'PATCH_A': 0.25, 'RADIUS': 0.1, 'RESTITUTION': 0.5, 'STEP': 0.0002}
DIAGNOSTICS = ['spheres', 'avg_z', 'min_z', 'max_z', 'min_avg_z', 'avg_speed', 'max_speed', 'max_speed_seen']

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
