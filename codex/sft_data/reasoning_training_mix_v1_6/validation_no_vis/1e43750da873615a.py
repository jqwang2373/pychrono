import argparse
import pychrono as chrono
try:
    import pychrono.fea as fea
except Exception:
    fea = None

API_TAGS = ['ChSystemSMC', 'ChMesh', 'ChBuilderBeamIGA', 'ChBeamSectionCosserat', 'ChBuilderBeamEuler', 'ChLinkMateGeneric', 'ChLinkMotorRotationAngle', 'ChTimestepperHHT', 'ChVisualShapeFEA']
PARAMETERS = {'DENSITY': 2700.0, 'E': 73000000000.0, 'H': 0.25, 'IGA_ORDER': 3, 'IGA_SPANS': 32, 'K': 0.05, 'L': 1.0, 'STEP': 0.001}
DIAGNOSTICS = ['motor_angle', 'command_angle', 'tip_top_gap', 'down_crank_gap', 'max_tip_deflection', 'max_constraint_norm', 'nodes', 'elements']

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
    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("motor_driver_from_graph")
    objects["motor"] = motor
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
