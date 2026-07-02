import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChCollisionSystem', 'ChContactMaterialNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChSolver', 'ChVisualSystemIrrlicht']
PARAMETERS = {'COUNT': 10, 'FRICTION': 0.4, 'INITIAL_ANGSPEED': 10.0, 'INITIAL_LINSPEED': 5.0, 'RADIUS': 0.5, 'ROLLING_FRICTION_RANGE': '0..0.045', 'SPINNING_FRICTION_RANGE': '0..0.018', 'STEP': 0.005}
DIAGNOSTICS = ['rolling_count', 'spinning_count', 'rolling_vx_first_last', 'rolling_wz_first_last', 'spinning_wy_first_last', 'rolling_x_range', 'avg_speed_drops', 'friction_ranges']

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
    material = "choose ChContactMaterialNSC or ChContactMaterialSMC to match the system"
    objects["contact_material_note"] = material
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
