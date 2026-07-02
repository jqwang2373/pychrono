import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChBodyEasySphere', 'ChContactMaterialSMC']
PARAMETERS = {'CONTACT_DAMPING': 4.0, 'CONTACT_STIFFNESS': 40000.0, 'INITIAL_VELOCITY': -20.0, 'PARTICLES': 128, 'ROW': 8, 'STEP': 0.0002}
DIAGNOSTICS = ['particles', 'tracked', 'tracked_sum', 'tracked_speed', 'max_track_speed', 'avg_y', 'min_y', 'contacts']

def build_model():
    system = chrono.ChSystemSMC()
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
