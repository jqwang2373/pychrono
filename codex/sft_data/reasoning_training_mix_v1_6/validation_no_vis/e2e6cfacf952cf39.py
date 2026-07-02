import argparse
import pychrono as chrono

API_TAGS = ['ARTcar', 'ChDataDriver', 'DataDriverEntry', 'SetMaxMotorVoltageRatio', 'SetStallTorque', 'SetTireRollingResistance', 'RigidTerrain', 'ChContactMaterialNSC']
PARAMETERS = {'DRIVER_TIMES': [0.0, 0.1, 0.5], 'INIT': [0, 0, 0.5], 'MAX_MOTOR_VOLTAGE_RATIO': 0.16, 'ROLLING_RESISTANCE': 0.06, 'STALL_TORQUE': 0.3, 'STEP': 0.001}
DIAGNOSTICS = ['model', 'mass', 'pos', 'speed', 'max_speed', 'min_z', 'throttle', 'steering']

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
    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("motor_driver_from_graph")
    objects["motor"] = motor
    material = "choose ChContactMaterialNSC or ChContactMaterialSMC to match the system"
    objects["contact_material_note"] = material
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
