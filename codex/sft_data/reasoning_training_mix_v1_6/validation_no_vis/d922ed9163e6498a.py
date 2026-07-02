import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChTriangleMeshConnected', 'ChVisualShapeTriangleMesh', 'ChSensorManager', 'ChLidarSensor', 'ChFilterDIAccess', 'ChFilterPCfromDepth', 'ChFilterXYZIAccess']
PARAMETERS = {'DIVERGENCE_ANGLE': 0.003, 'HORIZONTAL_SAMPLES': 800, 'MAX_RANGE': 100.0, 'ORBIT_RADIUS': 10.0, 'ORBIT_RATE': 0.1, 'SAMPLE_RADIUS': 2, 'UPDATE_RATE': 5.0, 'VERTICAL_SAMPLES': 300}
DIAGNOSTICS = ['lidar_pose', 'orbit_angle', 'update_rate', 'expected_scans', 'samples', 'points_per_scan', 'horizontal_fov', 'vertical_fov']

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
