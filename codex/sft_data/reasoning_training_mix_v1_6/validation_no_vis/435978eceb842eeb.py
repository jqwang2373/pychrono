import argparse
import pychrono as chrono

API_TAGS = ['ARTcar', 'SetMaxMotorVoltageRatio', 'SetStallTorque', 'SetTireRollingResistance', 'RigidTerrain', 'DriverInputs']
PARAMETERS = {'INIT': [0, 0, 0.5], 'ROLLING_RESISTANCE': 0.06, 'STALL_TORQUE': 0.3, 'STEP': 0.001, 'VOLTAGE_RATIO': 0.16}
DIAGNOSTICS = ['model', 'mass', 'pos', 'speed', 'max_speed', 'motor_voltage_ratio', 'stall_torque', 'rolling_resistance']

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
