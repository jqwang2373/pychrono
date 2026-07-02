import argparse
import pychrono as chrono
try:
    import pychrono.fea as fea
except Exception:
    fea = None

API_TAGS = ['ChSystemSMC', 'ChMesh', 'ChNodeFEAxyzD', 'ChMaterialShellANCF', 'ChElementShellANCF_3423', 'ChSolverMINRES', 'ChTimestepperHHT', 'ChVisualShapeFEA']
PARAMETERS = {'DIV_X': 10, 'DIV_Y': 2, 'PLATE_X': 1.0, 'PLATE_Y': 0.1, 'RHO': 500.0, 'STEP': 0.005, 'THICKNESS': 0.01, 'YOUNG': 21000000.0}
DIAGNOSTICS = ['nodes', 'elements', 'fixed_nodes', 'tip', 'tip_disp', 'max_tip_disp', 'min_tip_z', 'element']

def build_model():
    system = chrono.ChSystemSMC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBody()
    body.SetName("body_from_graph")
    system.Add(body)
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
