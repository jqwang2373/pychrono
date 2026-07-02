import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChCollisionSystem', 'ChContactMaterialNSC', 'ChCollisionShapeBox', 'ChVisualShapeBox', 'ChLinkLockLock', 'ChFunctionSine', 'ChSolver']
PARAMETERS = {'BRICK_COUNT': 6, 'BRICK_SIZE': [0.25, 0.12, 0.12], 'SHAKE_FREQUENCY': 1.5, 'SHAKE_Y_AMPLITUDE': 0.001, 'SHAKE_Z_AMPLITUDE': 0.12, 'SOLVER_ITERATIONS': 70, 'STEP': 0.0005, 'TABLE_SIZE': [1.0, 0.2, 1.0]}
DIAGNOSTICS = ['table_pos', 'commanded_motion', 'brick_count', 'contact_count', 'max_contacts', 'top_brick_pos', 'min_top_y', 'max_table_abs_z']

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
