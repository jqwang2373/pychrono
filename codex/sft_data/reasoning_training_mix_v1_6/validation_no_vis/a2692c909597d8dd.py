import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyMesh', 'ChBodyAuxRef', 'ChTriangleMeshConnected', 'ChVisualShapeTriangleMesh', 'ChCollisionShapeTriangleMesh', 'ChContactMaterialNSC', 'ChBodyEasyBox', 'ChVisualSystemIrrlicht']
PARAMETERS = {'AUX_COM_OFFSET': [0.12, 0, 0], 'AUX_MASS': 16.0, 'EASY_DENSITY': 7000.0, 'MESH_FILE': 'models/bulldozer/shoe_view.obj', 'STEP': 0.002}
DIAGNOSTICS = ['easy_pos', 'aux_pos', 'aux_ref_com_offset', 'masses', 'speeds', 'contacts', 'max_contacts', 'min_y']

def build_model():
    system = chrono.ChSystemNSC()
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
