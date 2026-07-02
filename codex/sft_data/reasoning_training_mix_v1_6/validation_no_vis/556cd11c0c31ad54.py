import argparse
import pychrono as chrono
try:
    import pychrono.fea as fea
except Exception:
    fea = None

API_TAGS = ['ChSystemSMC', 'ChMesh', 'ChBuilderCableANCF', 'ChBeamSectionCable', 'ChBodyEasyBox', 'ChLinkNodeFrame', 'ChLinkNodeSlopeFrame', 'ChSolverSparseQR', 'ChTimestepperEulerImplicitLinearized', 'ChVisualShapeFEA']
PARAMETERS = {'CHAINS': 6, 'DIAMETER': 0.015, 'LEFT_ELEMENTS_SUM': 21, 'RIGHT_ELEMENTS_SUM': 27, 'STEP': 0.01, 'YOUNG': 10000000.0}
DIAGNOSTICS = ['chains', 'nodes', 'elements', 'left_elements', 'right_elements', 'end_body_last', 'max_end_body_y', 'min_root_gap']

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
    if fea is not None:
        mesh = fea.ChMesh()
        objects["mesh"] = mesh
        system.Add(mesh)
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
