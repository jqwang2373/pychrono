import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChTriangleMeshConnected', 'ChCollisionShapeTriangleMesh', 'ChLinkMotorRotationAngle', 'ChFunctionRamp', 'SCMTerrain', 'SoilParametersCallback', 'SetPlotType']
PARAMETERS = {'RAMP_RATE': 'pi/4', 'SCM_SIZE': [2.0, 6.0], 'SCM_SPACING': 0.04, 'STEP': 0.002, 'TIRE_RADIUS': 0.8}
DIAGNOSTICS = ['variable_soil', 'wheel', 'disp', 'sinkage_proxy', 'motor_angle', 'motor_angle_dt', 'motor_torque', 'terrain']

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
