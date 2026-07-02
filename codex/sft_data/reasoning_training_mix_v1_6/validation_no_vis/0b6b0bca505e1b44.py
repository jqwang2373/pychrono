import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChCollisionShapeBox', 'ChLinkLockLock', 'ChFunctionSine', 'ChVisualShapeBox']
PARAMETERS = {'BRICKS_Y': 6, 'MOTION_FREQUENCY': 1.5, 'MOTION_Y_AMPLITUDE': 0.001, 'MOTION_Z_AMPLITUDE': 0.12, 'STEP': 0.0005}
DIAGNOSTICS = ['table', 'target_yz', 'top_brick', 'avg_y', 'avg_speed', 'min_stack_y', 'max_abs_z', 'contacts']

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
