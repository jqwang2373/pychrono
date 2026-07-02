import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChContactMaterialNSC', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChLinkLockSpherical', 'ChLinkLockRevolute', 'SetCollisionSystemType']
PARAMETERS = {'ARM_LENGTH': 3.0, 'INERTIA_RADIUS': 1.2, 'MASS': 30.0, 'NORMAL_FORCE_REFERENCE': 400.0, 'RADIUS': 1.8, 'STEP': 0.001, 'WIDTH': 0.1}
DIAGNOSTICS = ['wheel', 'vel', 'omega', 'contacts', 'max_contacts', 'min_height', 'height_error', 'slip_proxy']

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
