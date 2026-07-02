import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasyCylinder', 'ChVisualShapeSegment']
PARAMETERS = {'avg_lidar_source': 26.778961, 'car_x': 0.0, 'car_y': 0.0, 'heading': 0.0, 'lidar_max': 30.0, 'lidar_rays': 36, 'lidar_span': 3.141592654, 'vx': 0.1559, 'vy': -0.0022, 'yaw_rate': 0.0}
DIAGNOSTICS = ['mode', 'pose', 'hits', 'lidar_min', 'lidar_mean', 'lidar_max', 'avg_lidar_source', 'bodies']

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
