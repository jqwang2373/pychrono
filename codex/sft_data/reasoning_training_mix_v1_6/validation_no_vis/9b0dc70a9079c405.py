import argparse
import pychrono as chrono
try:
    import pychrono.sensor as sens
except Exception:
    sens = None

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasyCylinder', 'ChSensorManager', 'ChCameraSensor', 'ChDepthCamera', 'ChFilterRGBA8Access', 'ChFilterDepthAccess']
PARAMETERS = {'FOV': 1.408, 'IMAGE_HEIGHT': 720, 'IMAGE_WIDTH': 1280, 'MAX_DEPTH': 30.0, 'ORBIT_RADIUS': 15.0, 'ORBIT_RATE': 1.0, 'TERRAIN_SIZE': 600.0, 'TRACK_POINT': [0, 0, 1.75], 'UPDATE_RATE': 30.0}
DIAGNOSTICS = ['chassis', 'orbit_cam', 'orbit_angle', 'sensors', 'cameras', 'depth_cameras', 'update_rate', 'expected_frames']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBodyEasyBox(0.2, 0.1, 0.1, 1000.0, True, False)
    body.SetName("visible_box_from_graph")
    system.AddBody(body)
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
