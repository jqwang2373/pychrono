import argparse
import pychrono as chrono
try:
    import pychrono.fea as fea
except Exception:
    fea = None

API_TAGS = ['ChSystemSMC', 'ChMesh', 'ChBuilderCableANCF', 'ChBeamSectionCable', 'ChLinkNodeFrame', 'ChLinkNodeSlopeFrame', 'ChSolverSparseQR', 'ChVisualShapeFEA']
PARAMETERS = {'EA': 1000000.0, 'EI': 833.3333333333333, 'ELEMENTS': 32, 'GRAVITY': 9.81, 'LENGTH': 2.0, 'REFERENCE_UX': -0.5013058140308901, 'RHO_A': 78.0, 'SECTION_AREA': 0.01}
DIAGNOSTICS = ['nodes', 'elements', 'end_pos', 'ux', 'uy', 'tip_deflection', 'reference_ux', 'reference_error']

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
