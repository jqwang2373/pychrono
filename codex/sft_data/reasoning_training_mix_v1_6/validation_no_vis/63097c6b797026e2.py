import argparse
import pychrono as chrono
try:
    import pychrono.fea as fea
except Exception:
    fea = None

API_TAGS = ['ChSystemSMC', 'ChMesh', 'ChNodeFEAxyzrot', 'ChElementBeamEuler', 'ChLinkMateGeneric', 'ChLoadContainer', 'ChLoadCustom', 'ChTimestepperEulerImplicitLinearized', 'ChSolverMINRES', 'ChVisualShapeFEA']
PARAMETERS = {'BEAM_LENGTH': 2.0, 'DENSITY': 1500.0, 'DX': 0.6, 'DY': 0.9, 'KX': 100.0, 'KY': 400.0, 'SECTION': [0.1, 0.2], 'STEP': 0.001, 'X_FORCE': 50.0, 'X_OFFSET': 2.0, 'YOUNG': 10000000.0, 'Y_OFFSET': 5.0}
DIAGNOSTICS = ['custom_force', 'force_norm', 'max_force_norm', 'load_node', 'load_vel', 'max_load_speed', 'beam_tip', 'nodes']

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
