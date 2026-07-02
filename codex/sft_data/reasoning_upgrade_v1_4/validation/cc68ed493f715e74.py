import argparse
import itertools
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-2
PARTICLES_PER_SECOND = 120.0
PARTICLE_RESERVOIR = 12
G_CONSTANT = 6.674e-3
SOFTENING = 0.15


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


class ParticleCreationCallback(chrono.ChRandomShapeCreator_AddBodyCallback):
    def __init__(self, collision_system, vis=None):
        chrono.ChRandomShapeCreator_AddBodyCallback.__init__(self)
        self.collision_system = collision_system
        self.vis = vis
        self.created = 0

    def OnAddBody(self, body, coords, creator):
        body.SetName(f"emitted convex particle {self.created}")
        body.SetUseGyroTorque(False)
        body.AddAccumulator()
        try:
            body.GetVisualShape(0).SetColor(color(0.18, 0.36, 0.90))
        except Exception:
            pass
        if self.vis is not None:
            self.vis.BindItem(body)
        self.collision_system.BindItem(body)
        self.created += 1


def build_emitter(callback):
    emitter = chrono.ChParticleEmitter()
    emitter.SetParticlesPerSecond(PARTICLES_PER_SECOND)
    emitter.SetUseParticleReservoir(True)
    emitter.SetParticleReservoirAmount(PARTICLE_RESERVOIR)

    positions = chrono.ChRandomParticlePositionOnGeometry()
    positions.SetGeometry(chrono.ChBox(3.0, 3.0, 3.0), chrono.ChFramed())
    emitter.SetParticlePositioner(positions)

    rotations = chrono.ChRandomParticleAlignmentUniform()
    emitter.SetParticleAligner(rotations)

    velocities = chrono.ChRandomParticleVelocityAnyDirection()
    velocities.SetModulusDistribution(chrono.ChUniformDistribution(0.0, 0.35))
    emitter.SetParticleVelocity(velocities)

    angular_velocities = chrono.ChRandomParticleVelocityAnyDirection()
    angular_velocities.SetModulusDistribution(chrono.ChUniformDistribution(0.0, 0.15))
    emitter.SetParticleAngularVelocity(angular_velocities)

    creator = chrono.ChRandomShapeCreatorConvexHulls()
    creator.SetNpoints(12)
    creator.SetChordDistribution(chrono.ChZhangDistribution(0.6, 0.18))
    creator.SetDensityDistribution(chrono.ChConstantDistribution(1200.0))
    emitter.SetParticleCreator(creator)
    emitter.RegisterAddBodyCallback(callback)
    return emitter


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    system.SetSolverType(chrono.ChSolver.Type_PSOR)
    system.GetSolver().AsIterative().SetMaxIterations(40)

    seed_mat = chrono.ChContactMaterialNSC()
    seed_mat.SetFriction(0.2)
    seed = chrono.ChBodyEasySphere(0.75, 1800.0, True, True, seed_mat)
    seed.SetName("massive seed sphere")
    seed.SetPos(vec(0.7, 0.4, 0))
    seed.AddAccumulator()
    seed.GetVisualShape(0).SetColor(color(0.55, 0.55, 0.55))
    system.Add(seed)

    callback = ParticleCreationCallback(system.GetCollisionSystem())
    emitter = build_emitter(callback)
    return system, {"seed": seed, "emitter": emitter, "callback": callback}


def apply_pairwise_attraction(system):
    bodies = list(system.GetBodies())
    for body in bodies:
        body.EmptyAccumulator(0)
    pair_count = 0
    min_distance = 1.0e9
    max_force = 0.0
    for body_a, body_b in itertools.combinations(bodies, 2):
        delta = body_b.GetPos() - body_a.GetPos()
        raw_distance = norm(delta)
        softened_distance = math.sqrt(raw_distance * raw_distance + SOFTENING * SOFTENING)
        force_mag = G_CONSTANT * body_a.GetMass() * body_b.GetMass() / (softened_distance * softened_distance)
        force = vec(0, 0, 0) if raw_distance < 1.0e-12 else (delta / softened_distance) * force_mag
        body_a.AccumulateForce(0, force, body_a.GetPos(), False)
        body_b.AccumulateForce(0, -force, body_b.GetPos(), False)
        pair_count += 1
        min_distance = min(min_distance, raw_distance)
        max_force = max(max_force, norm(force))
    if pair_count == 0:
        min_distance = 0.0
    return pair_count, min_distance, max_force


def kinetic_energy(system):
    total = 0.0
    for body in system.GetBodies():
        speed = norm(body.GetPosDt())
        total += 0.5 * body.GetMass() * speed * speed
    return total


def run_no_vis(duration, step):
    system, items = build_system()
    max_force = 0.0
    min_pair_distance = 1.0e9
    last_pair_count = 0
    while system.GetChTime() < duration - 1e-14:
        items["emitter"].EmitParticles(system, min(step, duration - system.GetChTime()))
        last_pair_count, min_dist, force = apply_pairwise_attraction(system)
        min_pair_distance = min(min_pair_distance, min_dist)
        max_force = max(max_force, force)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    bodies = list(system.GetBodies())
    avg_speed = sum(norm(body.GetPosDt()) for body in bodies) / len(bodies)
    if min_pair_distance == 1.0e9:
        min_pair_distance = 0.0
    print(
        f"t={system.GetChTime():.4f} body_count={len(bodies)} created_particles={items['emitter'].GetTotCreatedParticles()} "
        f"callback_created={items['callback'].created} reservoir={PARTICLE_RESERVOIR} pair_count={last_pair_count} "
        f"min_pair_distance={min_pair_distance:+.6e} max_attraction_force={max_force:+.6e} softening={SOFTENING:.2f} "
        f"kinetic_energy={kinetic_energy(system):+.6f} avg_speed={avg_speed:+.6f} gravity=(0,0,0)"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    items["callback"].vis = vis
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono particle emitter with pairwise attraction")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 5.5, -8.0), vec(0, 0, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        items["emitter"].EmitParticles(system, step)
        apply_pairwise_attraction(system)
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.3)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
