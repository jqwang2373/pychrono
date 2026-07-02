import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'HEIGHT': 1.0, 'LENGTH': 4.0, 'REFERENCE_NORM': 0.3876719712975609, 'RIGHT_PLANE_LOAD_Y': -20000.0, 'STEP': 0.001, 'TARGET_TIP': [-0.07561723475265847, -0.42046930823607603, 0.0001934540937925318], 'WIDTH': 1.0}
DIAGNOSTICS = ['factor', 'tip', 'source_tip', 'current_norm', 'source_norm', 'reference', 'reference_error', 'load_y']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBodyEasySphere(0.08, 1000.0, True, False)
    body.SetName("visible_sphere_from_graph")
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
