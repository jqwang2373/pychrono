#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_003_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
    if "RECORD_VARIANT =" in code:
        return code
    return re.sub(r"(import pychrono\.core as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {
        "id": f"{prefix}_{idx:02d}_{family}_{strength}",
        "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}],
        "metadata": meta,
    }


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in rows:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def smc_mixer_records() -> list[dict]:
    code = (MANUAL_DIR / "collision_smc_mixer_curated.py").read_text(encoding="utf-8")
    title = "SMC collision mixer with speed-driven paddle"
    summary = "a Bullet SMC contact system drops visible spheres and boxes into a five-wall container while a ChLinkMotorRotationSpeed spins a central mixer paddle and contact forces are tracked."
    constants = {"MIXER_SPEED": "pi/2", "STEP": 0.001, "ITEM_COUNT": 6, "SOLVER_ITERATIONS": 80}
    diagnostics = ["item_count", "contacts", "max_contacts", "mixer_angle", "mixer_speed", "mixer_force_norm", "max_mixer_force", "min_item_y", "avg_item_speed"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/collisionSMC.py",
        "source_group": "mbs_misc",
        "domain": "smc_contact_mixer",
        "api_tags": ["ChSystemSMC", "ChCollisionSystem", "ChContactMaterialSMC", "ChCollisionShapeBox", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkMotorRotationSpeed", "ChFunctionConst", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 0.3 s no-vis runs passed; longer run reports SMC contacts and nonzero mixer contact force."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision_system": "BULLET", "gravity": [0, -9.81, 0], "solver_iterations": 80},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "container", "api": "ChBody", "fixed": True, "collision_shapes": "five ChCollisionShapeBox walls", "visual": "matching visible walls"},
            {"name": "mixer", "api": "ChBodyEasyBox", "size": [5.5, 1.0, 0.55], "density": 4000, "collision": True, "visual": "orange paddle"},
            {"name": "falling spheres and boxes", "api": ["ChBodyEasySphere", "ChBodyEasyBox"], "count": 6, "collision": True, "visual": "colored contact bodies"},
        ],
        "links": [{"api": "ChLinkMotorRotationSpeed", "between": ["mixer", "container"], "axis": "about motor frame z after X rotation", "speed": "pi/2 rad/s"}],
        "validation": {"equations": ["theta_motor_dot = pi/2", "max_contacts=max(system.GetNumContacts())", "mixer_force_norm=||mixer.GetContactForce()||"], "diagnostics": diagnostics},
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
    }
    weak_prompt = "Can you make a PyChrono SMC contact demo with a rotating mixer paddle and a few falling objects, plus a no-vis contact check?"
    precise_prompt = "Write a PyChrono SMC collision mixer: Bullet collision, gravity (0,-9.81,0), a fixed five-wall container, a visible box paddle driven by ChLinkMotorRotationSpeed at pi/2 rad/s, three spheres and three boxes with SMC contact materials near the paddle, dt=0.001, and no-vis diagnostics for contacts, max contacts, mixer angle/speed, mixer contact force, min item y, and average item speed."
    prefix = "pychrono_manual_gold_v2_000045"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono SMC mixer graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as an SMC contact scene, not a kinematic-only animation",
            "Translate the five-wall body as collision geometry and visible container walls",
            "Translate ChLinkMotorRotationSpeed as a physical paddle driver",
            "Mention visible SMC spheres and boxes near the paddle",
            "Ask for contact counts and mixer contact force in no-vis mode",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono SMC mixer graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve ChSystemSMC, Bullet collision, gravity, and solver iterations",
            "Create the container from five collision box shapes on a fixed body",
            "Drive the mixer with ChLinkMotorRotationSpeed and ChFunctionConst(pi/2)",
            "Use SMC contact materials on the paddle and falling bodies",
            "Validate max_contacts, mixer speed, mixer contact force, min_item_y, and average item speed",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono API graph for a smooth-contact mixer where objects fall into a container and a motorized paddle stirs them.", think(
            "Use ChSystemSMC with Bullet collision",
            "Build one fixed container body with wall collision shapes",
            "Add a collision-enabled paddle body",
            "Drive the paddle using ChLinkMotorRotationSpeed",
            "Add visible spheres and boxes with SMC contact materials",
            "Track contact counts and paddle force",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono object graph for an SMC collision mixer with six objects, a five-wall container, a box paddle motorized at pi/2 rad/s, and diagnostics for max contacts and mixer force.", think(
            "Map the contact system to ChSystemSMC and Bullet collision",
            "Map the walls to ChCollisionShapeBox objects on one fixed ChBody",
            "Map the paddle to ChBodyEasyBox plus ChLinkMotorRotationSpeed",
            "Map falling items to visible collision spheres and boxes",
            "Expose motor angle, motor speed, contact counts, force norm, min y, and average speed",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC with Bullet collision and gravity",
            "Create a fixed five-wall container with collision and visualization",
            "Create a collision-enabled mixer paddle and attach a ChLinkMotorRotationSpeed",
            "Create visible SMC spheres and boxes close enough to contact the paddle quickly",
            "Step headlessly while tracking max_contacts and max mixer force",
            "Print contact counts, mixer angle/speed, force norm, min item height, and average item speed",
            "Keep exact motor speed, item count, solver iterations, and timestep" if strength == "precise" else "Choose stable defaults that make smooth-contact mixing visible and measurable",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe key validation is `max_contacts` plus mixer contact force; without those, this would only be a rendered rotating box.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My SMC mixer scene renders a paddle and falling bodies, but the no-vis run never shows contacts or force on the mixer. What should I repair?", think(
        "Keep the intended SMC container and paddle mechanism",
        "Make the paddle and particles collision-enabled bodies with SMC materials",
        "Place initial bodies near the paddle or run long enough for contact",
        "Drive the paddle through ChLinkMotorRotationSpeed instead of rotating only the visual",
        "Track max_contacts and mixer.GetContactForce during stepping",
    ) + "\n\nTargeted repair:\n- Use `ChSystemSMC` and `ChContactMaterialSMC` consistently.\n- Give the container, paddle, spheres, and boxes real collision shapes, not only visual shapes.\n- Initialize a few bodies close enough to the paddle that a short `--no-vis` smoke test can see contact.\n- Drive the paddle with `ChLinkMotorRotationSpeed` and `ChFunctionConst`.\n- Print `max_contacts` and `||mixer.GetContactForce()||` so the physics interaction is measurable.", metadata))
    return rows


def associative_records() -> list[dict]:
    code = (MANUAL_DIR / "associative_friction_wedge_curated.py").read_text(encoding="utf-8")
    title = "associative friction convex-hull wedge test"
    summary = "three convex-hull AuxRef bodies reproduce the associative friction setup: a tiny moving wedge is trapped between a frictionless left support and a frictional right support with mu=tan(40 deg)."
    constants = {"PHI_DEG": 40.0, "ALPHA_DEG": 45.0, "FRICTION": "tan(phi)", "THICKNESS": 0.2, "STEP": 0.0005, "SOLVER_ITERATIONS": 500}
    diagnostics = ["contacts", "max_contacts", "slider_pos", "slider_speed", "max_speed", "min_slider_y", "friction", "slope_angle", "solver"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/associated.py",
        "source_group": "mbs_misc",
        "domain": "associative_friction_convex_hull",
        "api_tags": ["ChSystemNSC", "ChCollisionSystem", "ChContactMaterialNSC", "ChBodyEasyConvexHullAuxRef", "vector_ChVector3d", "ChSolverBB", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 0.3 s no-vis runs passed; contact count remains 2 and the convex slider stays nearly locked between supports."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision_system": "BULLET", "solver": "ChSolverBB", "solver_iterations": 500, "collision_envelope": 0.01, "collision_margin": 0.005},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "slider", "api": "ChBodyEasyConvexHullAuxRef", "fixed": False, "material_mu": "tan(40deg)", "shape": "8-point convex hull"},
            {"name": "left_support", "api": "ChBodyEasyConvexHullAuxRef", "fixed": True, "material_mu": 0.0, "shape": "inclined 8-point convex hull"},
            {"name": "right_support", "api": "ChBodyEasyConvexHullAuxRef", "fixed": True, "material_mu": "tan(40deg)", "shape": "inclined 8-point convex hull"},
        ],
        "validation": {"equations": ["mu=tan(phi)", "phi=40deg", "support slope alpha=45deg", "max_contacts=max(system.GetNumContacts())"], "diagnostics": diagnostics},
        "simulation": {"step": 0.0005, "short_validation_duration": 0.05},
    }
    weak_prompt = "Can you make a small PyChrono convex-hull contact demo that shows the associative friction wedge setup and prints whether the wedge stays locked?"
    precise_prompt = "Write a PyChrono NSC convex-hull wedge test with Bullet collision: use phi=40 deg so friction is tan(phi), alpha=45 deg support geometry, one moving ChBodyEasyConvexHullAuxRef slider, one fixed frictionless left hull, one fixed frictional right hull, ChSolverBB with 500 iterations and warm start, dt=0.0005, visible hulls, and no-vis contact/slider-speed diagnostics."
    prefix = "pychrono_manual_gold_v2_000046"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono associative-friction graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a convex-hull friction test",
            "Translate tan(phi) as the friction coefficient on the moving and right hull",
            "Translate the left support as frictionless",
            "Mention ChSolverBB and high iteration count because this is a contact/friction equilibrium test",
            "Ask for contact count, slider speed, and min slider height diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono associative-friction graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve phi=40deg, alpha=45deg, thickness, and convex-hull point construction",
            "Use ChBodyEasyConvexHullAuxRef for all three contact bodies",
            "Set left support friction to zero and right/slider friction to tan(phi)",
            "Use ChSolverBB with warm start and 500 iterations",
            "Validate contacts, slider position, slider speed, max speed, min y, and friction value",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a tiny wedge trapped between two convex supports, with one side frictionless and the other side using tan(40 degrees) friction.", think(
            "Use ChSystemNSC with Bullet collision",
            "Build the three bodies as ChBodyEasyConvexHullAuxRef",
            "Use vector_ChVector3d to define each 8-point hull",
            "Assign separate NSC materials for zero-friction and tan(phi) friction",
            "Use ChSolverBB with warm start for the contact solve",
            "Report contacts and slider motion",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for the associative friction wedge: phi=40 deg, alpha=45 deg, ChBodyEasyConvexHullAuxRef bodies, left mu=0, right and slider mu=tan(phi), ChSolverBB, and no-vis contact/slider diagnostics.", think(
            "Map the geometry constants to convex-hull point sets",
            "Map the moving wedge to a non-fixed AuxRef convex hull",
            "Map the supports to fixed AuxRef convex hulls with different materials",
            "Map the solver to ChSolverBB with 500 iterations",
            "Expose friction, slope angle, contact count, max contact count, slider position, and speed",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with Bullet collision margins matching the convex-hull contact test",
            "Compute mu=tan(phi) and the alpha/beta wedge directions",
            "Create the moving slider, frictionless left support, and frictional right support as ChBodyEasyConvexHullAuxRef",
            "Assign fixed state only to the two support hulls",
            "Use ChSolverBB with warm start and high iteration count",
            "Print contacts, max_contacts, slider position, speed, friction, slope angle, and solver settings",
            "Keep exact phi, alpha, thickness, friction assignment, and timestep" if strength == "precise" else "Choose stable defaults that preserve the contact-locking wedge behavior",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe training signal is the friction/contact equilibrium: the small slider should stay nearly locked while contacts remain active.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My associative friction wedge runs, but I used boxes and a generic solver, so it no longer matches the convex-hull friction test. What should I fix?", think(
        "Keep the wedge/contact-equilibrium intent",
        "Use ChBodyEasyConvexHullAuxRef so the inclined contact faces match the geometry",
        "Set mu=tan(phi) on the moving and right hull and mu=0 on the left hull",
        "Use ChSolverBB with warm start and enough iterations",
        "Validate the repair with contact count and near-zero slider speed",
    ) + "\n\nTargeted repair:\n- Replace box approximations with `ChBodyEasyConvexHullAuxRef` built from the eight source-style points.\n- Use `friction = math.tan(40 * CH_DEG_TO_RAD)` for the slider and right support.\n- Keep the left support frictionless.\n- Use `ChSolverBB`, `SetMaxIterations(500)`, and warm start.\n- Print `contacts`, `max_contacts`, `slider_speed`, and `friction` in `--no-vis`.", metadata))
    return rows


def emitter_records() -> list[dict]:
    code = (MANUAL_DIR / "particle_emitter_gravity_curated.py").read_text(encoding="utf-8")
    title = "particle emitter with pairwise attraction force field"
    summary = "a ChParticleEmitter creates random convex-hull particles from a finite reservoir, an AddBody callback prepares each new body, and a softened pairwise attraction force is accumulated between all bodies in zero gravity."
    constants = {"PARTICLES_PER_SECOND": 120.0, "PARTICLE_RESERVOIR": 12, "G_CONSTANT": 0.006674, "SOFTENING": 0.15, "STEP": 0.01}
    diagnostics = ["body_count", "created_particles", "callback_created", "reservoir", "pair_count", "min_pair_distance", "max_attraction_force", "kinetic_energy", "avg_speed"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/emit_cluster.py",
        "source_group": "mbs_misc",
        "domain": "particle_emitter_force_field",
        "api_tags": ["ChSystemNSC", "ChParticleEmitter", "ChRandomShapeCreatorConvexHulls", "ChRandomParticlePositionOnGeometry", "ChRandomParticleAlignmentUniform", "ChRandomParticleVelocityAnyDirection", "ChRandomShapeCreator_AddBodyCallback", "AccumulateForce", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 0.2 s no-vis runs passed; callback count matches emitted particle count and pairwise force diagnostics are printed."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision_system": "BULLET", "gravity": [0, 0, 0], "solver": "PSOR", "solver_iterations": 40},
        "mechanism": {"title": title, "summary": summary},
        "emitter": {
            "api": "ChParticleEmitter",
            "rate": 120.0,
            "reservoir": 12,
            "positioner": "ChRandomParticlePositionOnGeometry over ChBox",
            "aligner": "ChRandomParticleAlignmentUniform",
            "velocity": "ChRandomParticleVelocityAnyDirection with uniform modulus",
            "creator": "ChRandomShapeCreatorConvexHulls",
            "callback": "ChRandomShapeCreator_AddBodyCallback",
        },
        "force_field": {"equation": "F_ij = G m_i m_j r_ij / (|r_ij|^2 + eps^2)^(3/2)", "G": 0.006674, "softening": 0.15, "api": "body.AccumulateForce(accumulator_index, force, body.GetPos(), False)"},
        "validation": {"diagnostics": diagnostics},
        "simulation": {"step": 0.01, "short_validation_duration": 0.05},
    }
    weak_prompt = "Can you make a PyChrono particle-emitter demo that creates random convex particles and applies a simple mutual attraction force?"
    precise_prompt = "Write a PyChrono particle-emitter demo with zero gravity, Bullet NSC collision, a ChParticleEmitter at 120 particles/s with a 12-particle reservoir, ChRandomShapeCreatorConvexHulls using 12 points, an AddBody callback that disables gyro torque and prepares accumulators, a softened pairwise attraction force with G=6.674e-3 and softening=0.15, dt=0.01, and no-vis diagnostics for emitted particles, callback count, pair count, attraction force, kinetic energy, and average speed."
    prefix = "pychrono_manual_gold_v2_000047"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono particle-emitter graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a particle creation and custom force-field example",
            "Translate ChParticleEmitter as the source of random convex bodies",
            "Mention the AddBody callback because generated bodies need setup",
            "Translate AccumulateForce as the pairwise attraction implementation",
            "Ask for emitted count, callback count, pair count, kinetic energy, and average speed",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono particle-emitter graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve zero gravity, particle rate, reservoir count, G constant, softening, and timestep",
            "Use the convex-hull random shape creator with random position, alignment, velocity, and angular velocity",
            "Use an AddBody callback to disable gyro torque and add force accumulators",
            "Compute softened pairwise forces over combinations(system.GetBodies(),2)",
            "Validate created_particles, callback_created, pair_count, max_attraction_force, kinetic energy, and average speed",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for a small particle cloud: create particles with ChParticleEmitter and add a custom all-pairs attraction force.", think(
            "Use ChSystemNSC with zero gravity",
            "Configure ChParticleEmitter with reservoir mode",
            "Use random position, alignment, linear velocity, angular velocity, and convex-hull shape creators",
            "Register an AddBody callback for generated-body setup",
            "Loop over body pairs and apply AccumulateForce with softened inverse-square attraction",
            "Validate particle counts, pair count, force magnitude, and energy proxy",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a ChParticleEmitter convex-hull particle cluster with reservoir=12, pps=120, zero gravity, AddBody callback, and a softened pairwise attraction force using AccumulateForce.", think(
            "Map the system to ChSystemNSC and Bullet collision",
            "Map emitter position, alignment, velocity, angular velocity, and shape creation randomizers",
            "Map generated-body setup to ChRandomShapeCreator_AddBodyCallback",
            "Map the custom force to accumulator reset plus AccumulateForce for each body pair",
            "Expose body_count, created_particles, callback_created, pair_count, force, kinetic energy, and average speed",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with zero gravity and Bullet collision",
            "Create a ChParticleEmitter with finite reservoir, random positioner, aligner, velocity, angular velocity, and convex-hull creator",
            "Register an AddBody callback that names particles, disables gyro torque, and creates a force accumulator",
            "At each step, emit particles, clear accumulators, and loop over all body pairs",
            "Apply softened attraction with F_ij = G m_i m_j r_ij/(|r|^2+eps^2)^(3/2)",
            "Print emitted counts, callback counts, pair count, min distance, max force, kinetic energy, and average speed",
            "Keep exact particle rate, reservoir, G, softening, and timestep" if strength == "precise" else "Choose stable defaults that keep the particle cloud small and fast to validate",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe important PyChrono pattern is that generated bodies are configured in the callback, then custom forces are accumulated before each dynamics step.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My emitter creates particles, but they do not get my custom forces and the visual callback setup is unreliable. What should I repair?", think(
        "Keep the emitter-driven particle cloud",
        "Use an AddBody callback to prepare each generated body",
        "Create force accumulators before calling AccumulateForce",
        "Reset accumulators before applying the pairwise force field",
        "Use softening so close particles do not create singular forces",
        "Validate created count, callback count, pair count, and kinetic energy",
    ) + "\n\nTargeted repair:\n- Register a `ChRandomShapeCreator_AddBodyCallback` with the emitter.\n- In the callback, disable gyro torque and add a force accumulator for the new body.\n- Before each step, call `EmptyAccumulator(index)` for every body you will force.\n- Apply pairwise forces with `AccumulateForce(index, force, body.GetPos(), False)`.\n- Use a softening length in the inverse-square law.\n- Print `created_particles`, `callback_created`, `pair_count`, and an energy or speed diagnostic in `--no-vis`.", metadata))
    return rows


def revolute_records() -> list[dict]:
    code = (MANUAL_DIR / "simple_revolute_joint_curated.py").read_text(encoding="utf-8")
    title = "simple revolute joint hinge"
    summary = "a fixed support body and a swinging rigid body are connected by ChLinkRevolute at a specified absolute frame, with diagnostics checking coincident hinge points and constraint residuals."
    constants = {"HINGE": [0.1, 0.5, 0.0], "GROUND_POS": [0.0, 0.0, -0.2], "STEP": 0.005, "CONSTRAINTS": 5}
    diagnostics = ["hinge", "swing_pos", "swing_speed", "hinge_error", "max_hinge_error", "constraint_norm", "max_constraint_norm", "constraints"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/revolute.py",
        "source_group": "mbs_misc",
        "domain": "simple_revolute_joint",
        "api_tags": ["ChSystemNSC", "ChBody", "ChVisualShapeBox", "ChVisualShapeSphere", "ChLinkRevolute", "ChFramed", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 0.3 s no-vis runs passed; hinge error and revolute constraint norm stay small while the body swings under gravity."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "position": [0, 0, -0.2], "visual": "support box plus hinge marker"},
            {"name": "swing", "api": "ChBody", "fixed": False, "mass": 1.0, "inertia": [0.08, 0.08, 0.02], "visual": "orange box plus tip marker"},
        ],
        "links": [{"api": "ChLinkRevolute", "between": ["ground", "swing"], "frame_abs": [0.1, 0.5, 0], "bilateral_constraints": 5}],
        "validation": {"equations": ["hinge_error=||ground.TransformPointLocalToParent(p1)-swing.TransformPointLocalToParent(p2)||", "constraint_norm=||link.GetConstraintViolation()||"], "diagnostics": diagnostics},
        "simulation": {"step": 0.005, "short_validation_duration": 0.05},
    }
    weak_prompt = "Can you make a minimal PyChrono revolute-joint demo with a visible hinge and a no-vis check that the hinge stays closed?"
    precise_prompt = "Write a PyChrono ChLinkRevolute demo: a fixed support body at (0,0,-0.2), a 1 kg swinging body with a visible box shape, gravity (0,-9.81,0), a revolute frame at absolute point (0.1,0.5,0), dt=0.005, hinge markers, and no-vis diagnostics for hinge-point error, constraint norm, swing position/speed, and the five bilateral constraints."
    prefix = "pychrono_manual_gold_v2_000048"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono revolute graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a simple hinge constraint example",
            "Translate ChLinkRevolute as a joint that keeps two body points coincident and leaves one rotation free",
            "Mention visible support, moving body, and hinge marker",
            "Ask for hinge error and constraint norm rather than only body position",
            "Keep the no-vis check short and direct",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono revolute graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve the absolute hinge point, support offset, gravity, and timestep",
            "Use ChBody plus explicit visual shapes rather than visual-only boxes",
            "Initialize ChLinkRevolute with a ChFramed at the hinge",
            "Compute local hinge points from the initial frame relationship",
            "Validate hinge_error, max_hinge_error, constraint_norm, and constraint count",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono API graph for a single rigid body swinging on a revolute hinge attached to a fixed support.", think(
            "Use ChSystemNSC with gravity",
            "Create one fixed support body and one dynamic swinging body",
            "Attach visual boxes and hinge markers",
            "Initialize ChLinkRevolute at the absolute hinge frame",
            "Validate coincident hinge points and the constraint violation norm",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a fixed body and a swinging body connected by ChLinkRevolute at (0.1,0.5,0), including how to validate the hinge-point coincidence in no-vis mode.", think(
            "Map the fixed support and swinging body to ChBody objects",
            "Map the hinge to ChLinkRevolute initialized with ChFramed(HINGE)",
            "Store local hinge coordinates on each body",
            "Map validation to world-space hinge point distance and GetConstraintViolation",
            "Expose swing position, speed, hinge error, max error, and constraint count",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity",
            "Create a fixed support ChBody with a visible box and hinge marker",
            "Create a dynamic swinging ChBody with mass, inertia, visible box, and tip marker",
            "Initialize ChLinkRevolute at the requested absolute hinge frame",
            "Compute hinge error from each body's local hinge point transformed back to world coordinates",
            "Print swing state, hinge_error, max_hinge_error, constraint_norm, and constraint count",
            "Keep exact hinge point, support position, gravity, and timestep" if strength == "precise" else "Choose readable defaults that isolate the revolute constraint behavior",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nA healthy no-vis run keeps the hinge-point distance and `GetConstraintViolation()` norm near zero while the body swings.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My revolute joint demo has two boxes that look connected, but the hinge drifts because I only aligned the visuals. What should I repair?", think(
        "Keep the intended one-DOF hinge mechanism",
        "Use ChLinkRevolute rather than visual alignment",
        "Initialize the link with the absolute hinge frame shared by both bodies",
        "Store local hinge points for validation",
        "Report hinge error and constraint residual in no-vis mode",
    ) + "\n\nTargeted repair:\n- Add a real `ChLinkRevolute` between the fixed support and the moving body.\n- Initialize it with `ChFramed(hinge_abs)` at the intended hinge point.\n- Do not rely on visual boxes touching as a constraint.\n- Add small hinge markers so the visual frame is readable.\n- In `--no-vis`, compute the distance between the two transformed local hinge points and print `link.GetConstraintViolation()`.", metadata))
    return rows


def main() -> int:
    groups = [
        ("collision_smc_mixer_records.jsonl", smc_mixer_records()),
        ("associative_friction_wedge_records.jsonl", associative_records()),
        ("particle_emitter_gravity_records.jsonl", emitter_records()),
        ("simple_revolute_joint_records.jsonl", revolute_records()),
    ]
    all_records: list[dict] = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        all_records.extend(rows)
    write_jsonl(BATCH_PATH, all_records)
    print(f"wrote {len(all_records)} records across {len(groups)} batch 003 sources")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
