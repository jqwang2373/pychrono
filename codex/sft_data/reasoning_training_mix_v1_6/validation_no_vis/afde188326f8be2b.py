import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyMesh', 'ChBodyAuxRef', 'ChTriangleMeshConnected', 'ChVisualShapeTriangleMesh', 'ChCollisionShapeTriangleMesh', 'ChBodyEasyBox']
PARAMETERS = {'AUX_MASS': 16.0, 'ENVELOPE': 0.001, 'MARGIN': 0.001, 'MESH_FILE': 'models/bulldozer/shoe_view.obj', 'STEP': 0.005}
DIAGNOSTICS = ['easy_pos', 'aux_com', 'aux_ref', 'easy_mass', 'aux_mass', 'min_y', 'max_speed', 'contacts']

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
