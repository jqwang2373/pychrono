import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChContactMaterialSMC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChTriangleMeshConnected', 'ChVisualShapeTriangleMesh']
PARAMETERS = {'CONTACT_STIFFNESS': 20000.0, 'FRICTION': 0.2, 'GRAVITY': 9.81, 'MASS': 0.2, 'PATCH_SIZE': 1.0, 'RADIUS': 0.1, 'RESTITUTION': 0.75, 'STEP': 0.0002}
DIAGNOSTICS = ['avg_z', 'triangle_avg_z', 'quad_avg_z', 'avg_z_delta', 'position_norm', 'max_position_norm', 'min_avg_z', 'speed_sums']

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
