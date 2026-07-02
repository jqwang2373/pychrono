import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasyCylinder', 'ChVisualShapeSegment']
PARAMETERS = {'car_x': 0.0, 'car_y': -4.0, 'heading': 0.0, 'lCar': 2.0, 'lidar_max': 8.0, 'lidar_rays': 50, 'lidar_span': 6.283185307, 'rWheel': 0.4, 'vx': 0.0, 'vy': 0.0, 'wCar': 1.5, 'wWheel': 0.2, 'wheel_omega': [7.193574, -7.193574, 7.193574, -7.193574], 'yaw_rate': 1.644246}
DIAGNOSTICS = ['mode', 'pose', 'hits', 'lidar_min', 'lidar_mean', 'lidar_max', 'wheel_omega', 'rWheel']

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
