import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChVisualShapeSegment', 'ChLineSegment']
PARAMETERS = {'CRITICAL_LOAD_REF': 1.088, 'FINAL_LOAD_X': 1.2, 'FINAL_LOAD_Z': 0.0012, 'LENGTH': 0.24, 'N_ELEMENTS': 16, 'REF_Z_AT_CRITICAL': 0.035, 'STEP': 0.001}
DIAGNOSTICS = ['load', 'load_ratio', 'elbow_disp', 'tip_disp', 'max_elbow_z', 'max_tip_z', 'critical_load_ref', 'ref_z_at_critical']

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
