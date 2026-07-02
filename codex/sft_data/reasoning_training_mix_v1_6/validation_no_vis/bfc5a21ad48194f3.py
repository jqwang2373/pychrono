import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChVisualShapeSphere', 'ChVisualShapeBox']
PARAMETERS = {'CAGE_RADIUS': 0.5, 'CAGE_SPEED_RATIO': 0.4, 'INNER_RADIUS': 0.4, 'N_ROLLERS': 8, 'OMEGA_INNER': 12.5663706144, 'OUTER_RADIUS': 0.6, 'ROLLER_RADIUS': 0.1, 'STEP': 0.001, 'WIDTH': 0.12}
DIAGNOSTICS = ['inner_angle', 'cage_angle', 'inner_wz', 'roller_spin', 'sample_roller', 'sample_speed', 'max_sample_speed', 'radial_error']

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
