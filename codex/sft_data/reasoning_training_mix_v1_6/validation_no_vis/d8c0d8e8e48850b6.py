import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChBodyEasyBox', 'ChBodyEasyCylinder', 'ChContactMaterialSMC', 'ChLinkLockRevolute', 'ChVisualShapeBox']
PARAMETERS = {'BOARD_LENGTH': 0.8, 'OMEGA_Y': '8*pi', 'RADIUS': 0.1, 'STEP': 0.002, 'WIDTH': 0.01}
DIAGNOSTICS = ['board', 'board_vx', 'wheel0', 'wheel1', 'omega0_y', 'omega1_y', 'rolling_speed0', 'rolling_speed1']

def build_model():
    system = chrono.ChSystemSMC()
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
    hinge = chrono.ChLinkLockRevolute()
    hinge.SetName("revolute_joint_from_graph")
    objects["revolute_joint"] = hinge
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
