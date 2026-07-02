import argparse
import pychrono as chrono
try:
    import pychrono.fea as fea
except Exception:
    fea = None

API_TAGS = ['ChSystemSMC', 'ChMesh', 'ChNodeFEAxyz', 'ChElasticityKirchhoffIsothropic', 'ChMaterialShellKirchhoff', 'ChElementShellBST', 'ChSolverMINRES', 'ChTimestepperEulerImplicitLinearized', 'ChVisualShapeFEA']
PARAMETERS = {'DENSITY': 100.0, 'GRID_X': 6, 'GRID_Z': 6, 'STEP': 0.002, 'THICKNESS': 0.01, 'TRIANGLES': 72, 'YOUNG': 60000.0}
DIAGNOSTICS = ['nodes', 'elements', 'fixed_nodes', 'tip', 'tip_disp', 'max_tip_disp', 'min_tip_y', 'element']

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
