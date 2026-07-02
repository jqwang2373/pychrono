import argparse
import pychrono as chrono
try:
    import pychrono.fea as fea
except Exception:
    fea = None

API_TAGS = ['ChSystemSMC', 'ChMesh', 'ChMaterialBeamANCF', 'ChNodeFEAxyzDDD', 'ChNodeFEAxyzDD', 'ChElementBeamANCF_3243', 'ChElementBeamANCF_3333', 'ChSolverMINRES', 'ChTimestepperHHT', 'ChVisualShapeFEA']
PARAMETERS = {'FMAX_Z': -500.0, 'LENGTH': 5.0, 'RAMP_TIME': 2.0, 'RHO': 8000.0, 'STEP': 0.002, 'THICKNESS': 0.1, 'WIDTH': 0.1, 'YOUNG': 400000000.0}
DIAGNOSTICS = ['element', 'nodes', 'elements', 'tip', 'tip_disp', 'max_tip_disp', 'tip_force_z', 'ramp_formula']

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
