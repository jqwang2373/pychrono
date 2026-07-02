import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChBodyEasyBox', 'ChBodyEasyCylinder', 'ChBodyEasySphere', 'ChContactMaterialSMC']
PARAMETERS = {'M_CAR': 5000.0, 'OMEGA_DRIVE_SET': -25.0, 'R_WHEEL': 0.4, 'V0_CAR': 10.0, 'W_WHEEL': 0.2, 'avg_particle_z_source': 0.11, 'near_shield_source': 58, 'particles': 80}
DIAGNOSTICS = ['mode', 'car', 'drive_omega', 'particles', 'near_shield', 'avg_particle_z', 'bodies', 'links']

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
