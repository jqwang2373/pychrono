import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChParticleEmitter', 'ChRandomShapeCreatorConvexHulls', 'ChRandomParticlePositionOnGeometry', 'ChRandomParticleAlignmentUniform', 'ChRandomParticleVelocityAnyDirection', 'ChRandomShapeCreator_AddBodyCallback', 'AccumulateForce', 'ChVisualSystemIrrlicht']
PARAMETERS = {'G_CONSTANT': 0.006674, 'PARTICLES_PER_SECOND': 120.0, 'PARTICLE_RESERVOIR': 12, 'SOFTENING': 0.15, 'STEP': 0.01}
DIAGNOSTICS = ['body_count', 'created_particles', 'callback_created', 'reservoir', 'pair_count', 'min_pair_distance', 'max_attraction_force', 'kinetic_energy']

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
