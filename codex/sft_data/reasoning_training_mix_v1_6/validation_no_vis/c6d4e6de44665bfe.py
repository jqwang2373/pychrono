import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChContactMaterialNSC', 'ChBodyEasyBox', 'ChVisualSystemIrrlicht']
PARAMETERS = {'INCOMING_X': -0.95, 'INITIAL_SPEED': 4.0, 'RADIUS': 0.35, 'RESTITUTION': 0.92, 'SPACING': '2.02*RADIUS', 'STEP': 0.0008}
DIAGNOSTICS = ['vx', 'x', 'momentum_x', 'momentum_error', 'kinetic_energy', 'energy_ratio', 'last_sphere_speed', 'max_last_sphere_speed']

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
