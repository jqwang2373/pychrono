import argparse
import pychrono as chrono
try:
    import pychrono.fea as fea
except Exception:
    fea = None

API_TAGS = ['ChSystemSMC', 'ChMesh', 'ChBuilderBeamIGA', 'ChBeamSectionCosserat', 'ChBodyEasyCylinder', 'ChLinkMateFix', 'ChLinkMateGeneric', 'ChLinkMotorRotationSpeed', 'ChVisualShapeFEA']
PARAMETERS = {'DENSITY': 7800.0, 'L': 6.0, 'ORDER': 1, 'RI': 0.045, 'RO': 0.05, 'SPANS': 20, 'SPEED_BASE': 60.0, 'STEP': 0.002, 'YOUNG': 210000000000.0}
DIAGNOSTICS = ['motor_speed', 'command_speed', 'max_mid_displacement', 'max_flywheel_gap', 'max_bearing_violation', 'shaft_length', 'nodes', 'elements']

def build_model():
    system = chrono.ChSystemSMC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.08, 0.2, 1000.0, True, False)
    body.SetName("visible_cylinder_from_graph")
    system.AddBody(body)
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
