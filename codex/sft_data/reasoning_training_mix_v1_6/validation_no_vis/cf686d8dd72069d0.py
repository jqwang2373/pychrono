import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChCollisionSystem', 'ChSolver', 'ChContactMaterialNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChBodyEasyCylinder', 'ChLinkMotorRotationSpeed', 'ChVisualSystemIrrlicht']
PARAMETERS = {'GRAVITY': [0, -9.81, 0], 'ITEM_COUNT': 9, 'MIXER_SPEED': 'pi/4', 'SOLVER': 'PSOR', 'SOLVER_ITERATIONS': 20, 'STEP': 0.01}
DIAGNOSTICS = ['item_count', 'contact_count', 'max_contacts', 'mixer_angle', 'mixer_speed', 'mixer_contact_force', 'min_item_y', 'avg_item_speed']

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
    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("motor_driver_from_graph")
    objects["motor"] = motor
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
