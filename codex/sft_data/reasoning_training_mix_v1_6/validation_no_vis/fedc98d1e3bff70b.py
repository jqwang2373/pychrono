import argparse
import pychrono as chrono
try:
    import pychrono.sensor as sens
except Exception:
    sens = None

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChVisualShapeTriangleMesh', 'ChSensorManager', 'ChCameraSensor', 'ChLidarSensor', 'ChGPSSensor']
PARAMETERS = {'camera': [1280, 720, 30], 'gps_reference': [-89.4, 433.07, 260.0], 'imu_rate': 100, 'lidar': [90, 300, 5], 'sensors': ['camera', 'lidar', 'gps', 'accelerometer', 'gyroscope', 'magnetometer', 'imu']}
DIAGNOSTICS = ['mode', 'sensors', 'camera', 'lidar', 'gps_reference', 'imu_rate', 'bodies', 'links']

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
    objects["sensor_module_note"] = "attach camera/IMU/lidar sensors to physical bodies and add filters"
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
