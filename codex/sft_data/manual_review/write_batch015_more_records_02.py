#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_015_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000289",
    "pychrono_manual_gold_v2_000290",
    "pychrono_manual_gold_v2_000291",
    "pychrono_manual_gold_v2_000292",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def rigid_chain_config() -> dict:
    diagnostics = ["tip", "span", "avg_segment", "min_segment", "max_segment", "bend_proxy", "result", "reference", "reference_error", "n_bodies", "sampled_bodies", "threads", "link_length", "diameter", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/perf_3d_rigid_bodies.py",
        "source_group": "ports",
        "domain": "sampled_400_body_rigid_chain_performance",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChVisualShapeSegment"],
        "constants": {"N_BODIES": 400, "SAMPLED_BODIES": 80, "LINK_LENGTH": 0.4, "DIAMETER": 0.1, "THREADS": 4, "REFERENCE": 5.307943301446709, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "sampled rigid-chain performance replay",
        "mechanism_summary": "A 400-body rigid-chain benchmark is represented by 80 sampled visible segments, revolute joint markers, and a deterministic curved chain replay with span/bend diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with tip, span, segment statistics, bend proxy, reference/error, n-body/thread constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "sampled performance replay of a long rigid-body chain"},
        "state": {"equations": ["s=i/80", "p_i=[0.03+0.92*s, 0.16*sin(4*pi*s+0.7*t), 0.05+0.18*s+0.05*sin(6*pi*s+t)]", "bend_proxy=sum(||p_{i+1}-p_i||)"]},
        "bodies": [{"api": "ChBody", "count": 80, "role": "mutable visual segments"}, {"api": "ChBodyEasySphere", "count": 21, "role": "sampled revolute joint markers"}],
        "visuals": [{"api": "ChVisualShapeSegment", "role": "80 sampled rigid body segments"}],
        "validation": {"diagnostics": diagnostics, "equations": ["span=||p_80-p_0||", "result=span+bend_proxy"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000289",
        "name": "sampled 400-body rigid chain",
        "metadata": metadata,
        "graph": graph,
        "code_file": "rigid_chain_perf_replay_curated.py",
        "weak_prompt": "Can you make a PyChrono visualization of a long rigid-body chain benchmark without instantiating all 400 moving bodies, but still show sampled links and joint markers with a no-vis shape summary?",
        "precise_prompt": "Write a PyChrono sampled 400-body rigid-chain performance replay with zero gravity, source chain size 400, 80 sampled visible body segments, sampled revolute joint markers every four segments, link length label 0.4, diameter label 0.1, thread count label 4, deterministic curve `p_i=[0.03+0.92*s,0.16*sin(4*pi*s+0.7*t),0.05+0.18*s+0.05*sin(6*pi*s+t)]`, mutable `ChVisualShapeSegment` visuals, dt=0.001, and no-vis diagnostics for tip, span, average/min/max segment length, bend proxy, result/reference error, n-body/thread constants, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for a sampled long-chain performance replay with visible links and joint markers.",
        "nl2api_precise_user": "Give me the graph for a 400-body chain replay sampled down to 80 visible segments, with joint markers every four samples and span/bend diagnostics.",
        "think_api2nl_weak": ["Read the graph as a sampled performance replay of a long rigid chain", "Mention sampled links and revolute joint markers", "Do not request all 400 dynamic constraints for the quick demo", "Use ChVisualShapeSegment for the link samples", "Require span, segment statistics, and bend diagnostics"],
        "think_api2nl_precise": ["Preserve N=400, sampled=80, L=0.4, diameter=0.1, threads=4, reference, and dt", "Map each sample to a mutable segment body", "Map every fourth node to a visible joint marker", "Compute span and bend_proxy from replay points", "Require body/link counts and reference_error"],
        "think_nl2api_weak": ["Use ChSystemNSC as a zero-gravity replay host", "Generate 81 curve points over the chain", "Draw 80 sampled rigid-body segments", "Add visible markers at sampled revolute joints", "Validate geometry with span and bend metrics"],
        "think_nl2api_precise": ["Use s=i/80 to place sample points", "Use the sine curve equations for y and z", "Compute segment lengths from adjacent points", "Set result=span+bend_proxy", "Expose benchmark constants and object counts"],
        "think_code_weak": ["Build a zero-gravity visual replay system", "Create mutable segment visuals for sampled links", "Create joint marker spheres", "Update the chain curve each step", "Compute span and bend diagnostics", "Print no-vis output"],
        "think_code_precise": ["Use exact sample count and curve equations", "Update all segments and markers at target time", "Compute avg/min/max segment length", "Compute bend_proxy and reference_error", "Report nBodies, sampledBodies, and threads", "Keep argparse --no-vis runnable"],
        "repair_user": "My rigid-chain benchmark either creates a huge slow scene or shows only one line. How can I repair it into a useful PyChrono training example?",
        "think_repair": ["Keep the 400-body benchmark constants", "Use a sampled replay rather than all dynamic bodies", "Draw each sampled link as its own mutable segment", "Add revolute joint markers along the chain", "Print span, bend, segment statistics, and counts"],
        "repair_answer": "Targeted repair:\n- Preserve the benchmark labels: 400 bodies, 80 sampled bodies, thread count 4, link length 0.4, and diameter 0.1.\n- Represent the chain with 80 mutable `ChVisualShapeSegment` bodies plus joint marker spheres.\n- Drive the sample points from a deterministic curved-chain replay law.\n- In `--no-vis`, print tip, span, average/min/max segment lengths, bend proxy, reference error, n-body/thread constants, and object counts.",
        "code_note": "This keeps the performance benchmark inspectable and validation-friendly without pretending a single line is the full mechanism.",
    }


def ffrf_config() -> dict:
    diagnostics = ["twist", "disc_pos", "avg_node_radius", "max_node_radius", "regression", "reference", "reference_error", "n_modes", "spin_hz", "support_k", "support_d", "visible_coils", "nodes", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/perf_object_ffrf_reduced_order.py",
        "source_group": "ports",
        "domain": "ffrf_reduced_order_rotor_performance",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"N_MODES": 8, "SPIN_HZ": 50.0, "SUPPORT_K": 200000000.0, "SUPPORT_D": 2000000.0, "REFERENCE": 21.00863102425483, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "FFRF reduced-order rotor performance replay",
        "mechanism_summary": "An 8-mode reduced rotor benchmark is shown as a twisted shaft centerline, spinning unbalance disc, 36 modal node markers, and two visible support coils.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with twist, disc pose, modal node radii, reference/error, mode/spin/support constants, visible coil count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "reduced rotor visual replay"},
        "state": {"equations": ["twist=0.035*sin(2*pi*1.1*t)", "disc_angle=2*pi*50*t", "node_i=[r*cos(phi+4t), r*sin(phi+4t)+twist*z, z]"]},
        "bodies": [{"api": "ChBodyEasyCylinder", "role": "spinning unbalance disc"}, {"api": "ChBodyEasySphere", "count": 38, "role": "36 mode nodes plus two supports"}],
        "links": [{"api": "ChLinkTSDA", "count": 2, "visual": "support coils with ChVisualShapeSpring"}],
        "visuals": [{"api": "ChVisualShapeSegment", "role": "mutable shaft centerline"}],
        "validation": {"diagnostics": diagnostics, "equations": ["regression=100*abs(twist)+avg_node_radius"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000290",
        "name": "FFRF reduced-order rotor performance replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "ffrf_reduced_rotor_perf_curated.py",
        "weak_prompt": "Can you build a PyChrono reduced-order rotor performance visualizer with a spinning disc, mode-node markers, support coils, and a no-vis twist summary?",
        "precise_prompt": "Write a PyChrono FFRF reduced-order rotor performance replay with zero gravity, 8 mode label, spin 50 Hz, support stiffness `2e8`, support damping `2e6`, twist law `0.035*sin(2*pi*1.1*t)`, a mutable shaft centerline, a spinning unbalance disc at z=0.25, 36 visible modal node spheres, two support anchor spheres, two zero-force `ChLinkTSDA` support coils with `ChVisualShapeSpring`, dt=0.001, and no-vis diagnostics for twist, disc position, average/max node radius, regression/reference error, mode/spin/support constants, visible coil count, node count, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono object graph for a reduced-order rotor replay with support springs and modal node visuals.",
        "nl2api_precise_user": "Give me the graph for an 8-mode FFRF rotor benchmark with 50 Hz spin, support K=2e8, D=2e6, two support coils, a spinning disc, and 36 modal nodes.",
        "think_api2nl_weak": ["Read the graph as a reduced-order rotor replay", "Mention modal nodes, twist, and spinning unbalance disc", "Require support springs as visible coils", "Use twist and node radii for validation", "Ask for mode/spin/support constants"],
        "think_api2nl_precise": ["Preserve nModes, spinHz, supportK, supportD, reference, and dt", "Map the disc to ChBodyEasyCylinder", "Map modal nodes and supports to ChBodyEasySphere", "Map support visuals to ChLinkTSDA plus ChVisualShapeSpring", "Require visibleCoils and reference_error diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create shaft centerline, disc, modal nodes, and supports", "Add two visual support coils", "Drive twist and node motion from replay equations", "Validate twist, node radii, and counts"],
        "think_nl2api_precise": ["Set twist=0.035*sin(2*pi*1.1*t)", "Set disc rotation angle=2*pi*50*t", "Place 36 nodes in three rings along z", "Compute avg_node_radius and max_node_radius", "Expose regression and support constants"],
        "think_code_weak": ["Build the reduced rotor scene", "Add the mutable shaft, spinning disc, and node markers", "Add two coil spring support visuals", "Update twist and node positions over time", "Compute node-radius diagnostics", "Print no-vis output"],
        "think_code_precise": ["Use exact mode/spin/support constants", "Update disc position and rotation", "Update all 36 node markers from phase equations", "Compute regression=100*abs(twist)+avg_radius", "Report visibleCoils and object counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My reduced-order rotor demo only shows a cylinder and does not display support springs or modal deformation. What should I repair?",
        "think_repair": ["Keep the reduced rotor benchmark constants", "Add modal node markers along the shaft", "Add a mutable shaft centerline with twist", "Render both support springs as coils", "Print twist, node radii, support constants, and counts"],
        "repair_answer": "Targeted repair:\n- Add a mutable shaft centerline and update it with the reduced twist coordinate.\n- Add visible modal node spheres so the mode shape can be inspected.\n- Render both support springs using `ChLinkTSDA` plus `ChVisualShapeSpring`; do not use bare lines for springs.\n- Spin the unbalance disc at the 50 Hz label.\n- In `--no-vis`, print twist, disc pose, modal node radius statistics, support K/D, visible coil count, and object counts.",
        "code_note": "The program turns the reduced-order benchmark into visible modal geometry with explicit support coils.",
    }


def cylinder_contact_config() -> dict:
    diagnostics = ["pos", "vel", "omega", "speed", "roll_speed", "slip", "max_abs_slip", "qnorm", "contacts", "max_contacts", "radius", "width", "friction", "kn", "gn", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/general_contact_cylinder.py",
        "source_group": "ports",
        "domain": "smc_rolling_cylinder_contact",
        "api_tags": ["ChSystemSMC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChContactMaterialSMC"],
        "constants": {"RADIUS": 0.25, "WIDTH": 0.10, "OMEGA_Y": 12.0, "FRICTION": 0.2, "KN": 10000.0, "GN": 5.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "SMC rolling cylinder contact",
        "mechanism_summary": "A short SMC contact cylinder rolls over a ground patch with friction/stiffness/damping material settings, spoke visuals, and slip/contact diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with cylinder pose, velocity, angular velocity, speed, rolling speed, slip, qnorm, contact counts, material constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -9.81]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.2, "kn": 10000, "gn": 5, "restitution": 0.02},
        "bodies": [{"api": "ChBodyEasyBox", "name": "ground_patch", "fixed": True, "contact": True}, {"api": "ChBodyEasyCylinder", "name": "rolling_cylinder", "radius": 0.25, "width": 0.1, "initial_velocity": [3.0, 0, 0], "initial_omega": [0, 6, 0], "visual": "blue cylinder with white spokes"}],
        "validation": {"diagnostics": diagnostics, "equations": ["roll_speed=abs(omega_y)*R", "slip=||v||-roll_speed", "qnorm=norm(pos,vel,omega,rot)"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000291",
        "name": "SMC rolling cylinder contact",
        "metadata": metadata,
        "graph": graph,
        "code_file": "rolling_cylinder_smc_contact_curated.py",
        "weak_prompt": "Can you make a PyChrono soft-contact demo of a short cylinder rolling on a ground patch, with visible spokes and a no-vis slip/contact summary?",
        "precise_prompt": "Write a PyChrono SMC rolling cylinder contact demo with Bullet collision, gravity `(0,0,-9.81)`, `ChContactMaterialSMC` friction 0.2, `kn=10000`, `gn=5`, restitution 0.02, a fixed ground box, a blue `ChBodyEasyCylinder` of radius 0.25 and width 0.10, initial position `(0,0,0.25)`, initial x velocity `12*0.25`, initial angular velocity `(0,6,0)`, white spoke visuals, dt=0.001, and no-vis diagnostics for position, velocity, angular velocity, speed, rolling speed, slip, max slip, qnorm, contacts/max contacts, material constants, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono graph for a rolling cylinder soft-contact test with slip diagnostics.",
        "nl2api_precise_user": "Give me the graph for an SMC rolling cylinder with radius 0.25, width 0.10, friction 0.2, kn 10000, gn 5, and initial x speed 3.0.",
        "think_api2nl_weak": ["Read the graph as an SMC rolling cylinder contact scene", "Mention the contact material and ground patch", "Ask for visible cylinder spokes", "Use slip and contact count for validation", "Require pose, velocity, and material diagnostics"],
        "think_api2nl_precise": ["Preserve radius, width, omega, friction, kn, gn, restitution, gravity, and dt", "Map ground and cylinder to collision-enabled easy bodies", "Map material to ChContactMaterialSMC", "Compute roll_speed=abs(omega_y)*R", "Require qnorm, contacts, and max_abs_slip"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet collision", "Create a fixed contact ground patch", "Create a collision-enabled cylinder with spoke visuals", "Set initial translational and angular velocities", "Validate speed, slip, qnorm, and contacts"],
        "think_nl2api_precise": ["Set cylinder pos=(0,0,R)", "Set v=(omega_y*R,0,0)", "Set angular velocity=(0,0.5*omega_y,0)", "Set material stiffness/damping", "Expose material constants and object counts"],
        "think_code_weak": ["Build the SMC system and contact material", "Add ground and rolling cylinder bodies", "Add spoke visuals to make rotation visible", "Run contact dynamics", "Compute slip and contact diagnostics", "Print no-vis output"],
        "think_code_precise": ["Use exact radius, width, material, velocity, and step constants", "Track max_contacts and max_abs_slip during the run", "Compute qnorm from pose, velocity, omega, and rotation angles", "Report speed and rolling speed", "Print body/link counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My rolling cylinder demo moves, but I cannot see the spin and the headless output does not say whether it is slipping or contacting the floor. What should I fix?",
        "think_repair": ["Keep the SMC rolling cylinder setup", "Add spoke visuals to the cylinder", "Use ChContactMaterialSMC with explicit friction/stiffness/damping", "Compute roll speed and slip", "Print contact and material diagnostics"],
        "repair_answer": "Targeted repair:\n- Use `ChSystemSMC` with Bullet collision and an explicit `ChContactMaterialSMC`.\n- Add white spoke visuals to the cylinder so rotation is inspectable.\n- Keep the ground contact-enabled and fixed.\n- Compute `roll_speed=abs(omega_y)*radius` and `slip=||v||-roll_speed`.\n- In `--no-vis`, print position, velocity, angular velocity, slip, qnorm, contacts, material constants, and object counts.",
        "code_note": "The code teaches contact setup and rolling validation together.",
    }


def dense_particles_config() -> dict:
    diagnostics = ["particles", "avg_y", "min_y", "max_y", "spread_x", "spread_z", "avg_speed", "max_speed", "contacts", "max_contacts", "radius", "mass", "initial_velocity_y", "source_particles", "wall_count", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/particles_3d_dense.py",
        "source_group": "ports",
        "domain": "dense_3d_particle_contact_pack",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChContactMaterialNSC"],
        "constants": {"VALIDATION_PARTICLES": 240, "SOURCE_PARTICLES": 768, "RADIUS": 0.060, "MASS": 0.05, "INITIAL_VELOCITY_Y": -8.0, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "dense 3D particle contact pack",
        "mechanism_summary": "A dense layered pack of NSC contact spheres falls into a five-wall container, with seeded radii, colored layers, and height/spread/speed/contact diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed at validation count 240 with average/min/max height, x/z spreads, speed statistics, contact counts, particle constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision": "BULLET", "gravity": [0, -9.81, 0]},
        "material": {"particle": {"api": "ChContactMaterialNSC", "friction": 0.35, "restitution": 0.04}, "wall": {"api": "ChContactMaterialNSC", "friction": 0.45, "restitution": 0.02}},
        "bodies": [{"api": "ChBodyEasyBox", "count": 5, "fixed": True, "role": "container walls"}, {"api": "ChBodyEasySphere", "count": 240, "mass": 0.05, "radius": "0.060 jittered by seed", "initial_velocity": [0, -8, 0], "role": "dense contact particles"}],
        "validation": {"diagnostics": diagnostics, "equations": ["avg_y=sum(y_i)/N", "spread_x=max(x_i)-min(x_i)", "spread_z=max(z_i)-min(z_i)", "contacts=system.GetNumContacts()"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000292",
        "name": "dense 3D particle contact pack",
        "metadata": metadata,
        "graph": graph,
        "code_file": "dense_particle_contact_curated.py",
        "weak_prompt": "Can you create a PyChrono dense 3D particle-contact pack that runs quickly headless but still reports height, spread, speed, and contacts?",
        "precise_prompt": "Write a PyChrono NSC dense 3D particle contact demo with Bullet collision, gravity `(0,-9.81,0)`, validation default 240 particles while preserving a source-size label 768, nominal radius 0.060 with seeded jitter, particle mass 0.05, initial velocity `(0,-8,0)`, five fixed contact-enabled box walls, particle material friction 0.35/restitution 0.04, wall material friction 0.45/restitution 0.02, layered 10-by-10 packing with staggered odd layers, dt=0.0005, optional `--count`, and no-vis diagnostics for particle count, avg/min/max y, x/z spread, average/max speed, contacts/max contacts, constants, wall count, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for a dense 3D sphere pack falling into a contact container.",
        "nl2api_precise_user": "Give me the graph for a 240-particle NSC validation pack with radius 0.060, mass 0.05, initial y velocity -8, five walls, and x/z spread diagnostics.",
        "think_api2nl_weak": ["Read the graph as a dense 3D particle contact pack", "Mention the five-wall container and seeded layered sphere layout", "Ask for NSC contact materials", "Use height, spread, speed, and contacts for validation", "Require optional count for validation speed"],
        "think_api2nl_precise": ["Preserve validation count, source count label, radius, mass, velocity, materials, and step", "Map walls to fixed ChBodyEasyBox bodies", "Map particles to ChBodyEasySphere with contact enabled", "Compute avg_y and x/z spreads", "Require contacts, max_contacts, and object counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with Bullet collision", "Create a five-wall contact container", "Generate a seeded layered sphere pack", "Set each particle's initial y velocity", "Validate height, spread, speed, and contacts"],
        "think_nl2api_precise": ["Use row=10 and stagger odd layers by 0.5 cell", "Set radius jitter from a fixed seed", "Set particle density from mass and radius", "Compute spread_x and spread_z from particle positions", "Expose validation/source particle counts"],
        "think_code_weak": ["Build the NSC contact system", "Add five fixed container walls", "Spawn visible contact spheres in layers", "Advance the contact simulation", "Compute height/spread/speed/contact metrics", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact material, count, radius, mass, velocity, and dt constants", "Seed the random layout for repeatability", "Track max_contacts and max_speed during the run", "Report sourceParticles and validation particles", "Print wall/body/link counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My dense particle demo is too slow at full size and the no-vis output only prints particle count. How should I repair it for training data?",
        "think_repair": ["Keep the dense 3D contact mechanism", "Use a validation count with an optional --count", "Keep the source-size label in diagnostics", "Add height, spread, speed, and contact metrics", "Use seeded layout and contact-enabled walls"],
        "repair_answer": "Targeted repair:\n- Keep the layered dense packing pattern but use a validation default such as 240 particles and expose `--count` for scaling.\n- Preserve the larger source-size label in diagnostics so the benchmark intent is clear.\n- Use five contact-enabled `ChBodyEasyBox` walls and contact-enabled `ChBodyEasySphere` particles.\n- Seed the particle radii/layout for repeatable validation.\n- In `--no-vis`, print avg/min/max y, x/z spread, speed statistics, contacts/max contacts, constants, wall count, and object counts.",
        "code_note": "The code keeps the dense contact mechanism while making validation fast and informative.",
    }


def main() -> int:
    configs = [rigid_chain_config(), ffrf_config(), cylinder_contact_config(), dense_particles_config()]
    rows = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    rows.extend(new_rows)
    write_jsonl(BATCH_PATH, rows)
    print(f"wrote {len(new_rows)} new records; batch now has {len(rows)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
