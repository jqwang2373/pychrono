import argparse
import pychrono as chrono
try:
    import pychrono.sensor as sens
except Exception:
    sens = None

API_TAGS = ['ChSystemNSC', 'ChTriangleMeshConnected', 'ChVisualShapeTriangleMesh', 'ChSensorManager', 'ChCameraSensor', 'ChFilterCameraNoiseConstNormal', 'ChFilterRGBA8Access', 'ChFilterGrayscale', 'ChFilterImageResize', 'ChFilterR8Access']
PARAMETERS = {'FOV': 1.408, 'IMAGE_HEIGHT': 720, 'IMAGE_WIDTH': 1280, 'ORBIT_RADIUS': 10.0, 'ORBIT_RATE': 0.5, 'STEP': 0.001, 'UPDATE_RATE': 30.0}
DIAGNOSTICS = ['camera_pose', 'orbit_angle', 'update_rate', 'expected_frames', 'resolution', 'resized', 'fov', 'noise']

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
