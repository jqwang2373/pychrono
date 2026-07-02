import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChLinkMotionImposed', 'ChFunctionPositionXYZFunctions', 'ChFunctionRotationAxis', 'ChLineBSpline', 'ChFunctionPositionLine', 'ChFunctionPositionSetpoint', 'ChVisualShapeLine', 'ChVisualSystemIrrlicht']
PARAMETERS = {'SETPOINT_OMEGA': 12.0, 'SETPOINT_RADIUS': 0.22, 'STEP': 0.001, 'XYZ_FREQUENCY': 0.75, 'XYZ_Y_AMPLITUDE': 0.18, 'XYZ_Z_AMPLITUDE': 0.1}
DIAGNOSTICS = ['xyz_pos', 'xyz_command', 'line_pos', 'line_command', 'setpoint_pos', 'setpoint_command', 'constraint_norms', 'max_constraint_norms']

def build_model():
    system = chrono.ChSystemNSC()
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
