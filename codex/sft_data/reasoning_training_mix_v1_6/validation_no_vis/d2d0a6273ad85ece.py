import argparse
import pychrono as chrono
try:
    import pychrono.fea as fea
except Exception:
    fea = None

API_TAGS = ['ChSystemSMC', 'ChMesh', 'ChBuilderCableANCF', 'ChBeamSectionCable', 'ChSolverSparseQR', 'ChVisualShapeFEA', 'ChVisualShapeSegment', 'ChBodyEasySphere']
PARAMETERS = {'AREA': 0.01, 'DENSITY': 7800.0, 'ELEMENTS': 32, 'HEIGHT': 0.1, 'INERTIA': 8.333333333333335e-06, 'LENGTH': 2.0, 'REFERENCE_UX_32': -0.508537277761696, 'REFERENCE_UY_32': -1.2072398264650905, 'TIP_LOAD': 1293750.0000000002, 'WIDTH': 0.1, 'YOUNG_MODULUS': 207000000000.0}
DIAGNOSTICS = ['nodes', 'elements', 'tip_load', 'tip', 'displacement', 'reference32', 'error', 'EA']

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
