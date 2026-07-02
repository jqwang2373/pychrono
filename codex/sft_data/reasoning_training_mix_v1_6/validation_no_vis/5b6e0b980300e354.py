import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'CustomCollisionCallback', 'ChCollisionInfo', 'ChContactMaterialSMC', 'ChCollisionShapeSphere', 'ChCollisionShapeBox', 'ChVisualShapeCylinder', 'ChVisualShapeSphere', 'ChVisualSystemIrrlicht']
PARAMETERS = {'BALL_INITIAL_POSITION': [1.0, 0.6, 1.0], 'BALL_INITIAL_VELOCITY': [5, 0, 5], 'BALL_RADIUS': 0.5, 'OBSTACLE_CENTER_XZ': [2.9, 2.9], 'OBSTACLE_RADIUS': 2.0, 'STEP': 0.0001}
DIAGNOSTICS = ['ball_pos', 'ball_speed', 'contacts', 'max_contacts', 'custom_hits', 'min_obstacle_gap', 'obstacle']

def build_model():
    system = chrono.ChSystemSMC()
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
