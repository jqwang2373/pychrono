import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChCollisionSystem', 'ChContactMaterialSMC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChMeshFileLoader', 'ChContactSurfaceMesh', 'ChBuilderCableANCF', 'ChContactSurfaceNodeCloud', 'ChSolverMINRES', 'ChVisualShapeFEA']
PARAMETERS = {'CABLE_ELEMENTS': 10, 'CONTACT_YOUNG': 100000.0, 'FRICTION': 0.3, 'MARGIN': 0.006, 'NODE_CLOUD_RADIUS': 0.025, 'RESTITUTION': 0.2, 'SPHERE_SWEPT_THICKNESS': 0.002, 'STEP': 0.0005}
DIAGNOSTICS = ['contacts', 'max_contacts', 'cube', 'sphere', 'min_cube_y', 'min_sphere_y', 'tet_nodes', 'tet_elements']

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
