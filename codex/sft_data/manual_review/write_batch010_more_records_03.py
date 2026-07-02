#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_010_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000193",
    "pychrono_manual_gold_v2_000194",
    "pychrono_manual_gold_v2_000195",
    "pychrono_manual_gold_v2_000196",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def generic_offset_config() -> dict:
    diagnostics = ["ramp", "phi_x", "phi_z", "offset_magnitude", "max_offset", "last", "right_joint", "chain_span", "solution", "body_count", "joint_markers", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/generic_joint_user_function_test.py",
        "source_group": "ports",
        "domain": "generic_joint_offset_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChVisualShapeSegment", "ChVisualShapeCylinder", "ChVisualShapeSphere", "QuatFromAngleX", "QuatFromAngleZ"],
        "constants": {"N_BODIES": 5, "S": 0.1, "SX": 0.3, "BODY_LENGTH": 0.6, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "driven generic-joint offset chain",
        "mechanism_summary": "Five visible rigid links replay a time-varying offset-joint chain: the first two joints receive x/z rotation offsets, later joints show free y/z axes, and the final pose is verified numerically.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with offset angles, last body pose, right-joint position, chain span, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "kinematic pose replay with visible bodies"},
        "bodies": [
            {"name": "reference plate", "api": "ChBodyEasyBox", "fixed": True, "visual": "translucent background"},
            {"name": "chain bodies", "api": "ChBodyEasyBox", "count": 5, "fixed": True, "length": 0.6, "visual": "colored boxes with endpoint markers and body axes"},
            {"name": "joint markers", "api": "ChBodyEasySphere", "count": 5, "fixed": True, "visual": "black joint dots plus mutable axis segments"},
        ],
        "kinematics": {
            "offsets": ["ramp=1-cos(2*pi*t/4)", "phi_z=-2*pi*0.5*ramp/N", "phi_x=-0.5*pi*0.5*ramp/N"],
            "updates": ["body.SetPos(center)", "body.SetRot(rotation)", "axis_shape.SetLineGeometry(...)"],
        },
        "validation": {"equations": ["offset_mag=sqrt(phi_x^2+phi_z^2)", "chain_span=|right_joint-[-SX,0,0]|", "solution=|last.x|+|last.y|+|last.z|"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000193",
        "name": "driven generic-joint offset chain",
        "metadata": metadata,
        "graph": graph,
        "code_file": "generic_joint_offset_chain_curated.py",
        "weak_prompt": "Can you make a PyChrono demo that shows a five-link chain with time-varying joint-offset rotations and a headless check of the final link pose?",
        "precise_prompt": "Write a PyChrono kinematic offset-chain demo with five visible box links, body length 0.6, S=0.1, SX=0.3, zero gravity, endpoint markers, body axes, joint markers, mutable axis segments, offset equations ramp=1-cos(2*pi*t/4), phi_z=-2*pi*0.5*ramp/5, phi_x=-0.5*pi*0.5*ramp/5, dt=0.001, and no-vis diagnostics for ramp, phi_x, phi_z, offset magnitude, max offset, last body position, right-joint position, chain span, solution scalar, body count, joint-marker count, body total, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visual chain where joint offsets drive the link poses over time.",
        "nl2api_precise_user": "Give me the API graph for a five-body driven offset chain using the ramp, phi_x, and phi_z equations.",
        "think_api2nl_weak": ["Read the graph as a kinematic joint-offset chain", "Translate the five visible boxes and joint markers into a user request", "Mention the time-varying x/z offset rotations", "Keep mutable axis visuals for the driven and free axes", "Ask for final-pose and offset diagnostics"],
        "think_api2nl_precise": ["Preserve N=5, S, SX, body length, and step", "Map ramp, phi_x, and phi_z to explicit equations", "Map each fixed body pose update to SetPos and SetRot", "Map axis visuals to ChVisualShapeSegment", "Require chain_span and solution scalar"],
        "think_nl2api_weak": ["Use ChSystemNSC as a kinematic visualization shell", "Create visible fixed chain bodies", "Create joint markers and mutable axis segments", "Update poses from offset equations", "Validate last body pose and chain span"],
        "think_nl2api_precise": ["Map offset equations to a source_offsets function", "Map first two joints to repeated driven_rotation updates", "Map later free-axis indicators to y/z visual axes", "Compute offset_mag=sqrt(phi_x^2+phi_z^2)", "Expose object-count diagnostics"],
        "think_code_weak": ["Build a zero-gravity Chrono scene", "Create five visible chain bodies with axes and endpoint markers", "Create joint marker bodies plus mutable axis segments", "Update poses from ramp and offset equations", "Advance the Chrono clock", "Track final link and right-joint positions", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact N, S, SX, body length, and dt", "Compute ramp=1-cos(2*pi*t/4)", "Compute phi_x and phi_z from ramp/N", "Apply QuatFromAngleX(phi_x)*QuatFromAngleZ(phi_z)", "Compute chain_span and solution scalar", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My offset-chain visualization just moves boxes, and I cannot tell which offset equations were applied. What should I repair?",
        "think_repair": ["Keep the five-link offset chain", "Write the ramp, phi_x, and phi_z equations explicitly", "Show joint axes with mutable visual segments", "Track the final body and right-joint positions", "Print offset and pose diagnostics"],
        "repair_answer": "Targeted repair:\n- Put `ramp=1-cos(2*pi*t/4)`, `phi_x`, and `phi_z` in the simulation code instead of hiding them in ad hoc pose values.\n- Add visible endpoint markers and body axes to every link.\n- Use mutable `ChVisualShapeSegment` objects to show the driven and free joint axes.\n- Print `phi_x`, `phi_z`, offset magnitude, last body position, right-joint position, and chain span in `--no-vis`.",
        "code_note": "This is a kinematic joint-offset record: the training signal is the offset equations and pose verification, not contact or force dynamics.",
    }


def convex_roll_config() -> dict:
    diagnostics = ["pos", "omega", "omega_norm", "max_omega", "contacts", "max_contacts", "min_z", "mass", "collision_radius", "tilt_y", "profile_samples", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/convex_contact_test.py",
        "source_group": "ports",
        "domain": "convex_roll_smc_contact",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChTriangleMeshConnected", "ChVisualShapeTriangleMesh"],
        "constants": {"POLY": [-3.6, 0.0, 0.0165], "LENGTH": 0.1, "COLLISION_RADIUS": 0.0165, "INERTIA_RADIUS": 0.003, "TILT_Y": 0.1963495408, "ANGULAR_SPEED": -200.0, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "convex roll SMC contact",
        "mechanism_summary": "A small tilted roller uses a cylindrical SMC contact proxy while carrying a polynomial solid-of-revolution mesh visual over a checkerboard ground plane.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with roller pose, angular velocity, contact counts, min z, mass, profile, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -9.81]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.9, "restitution": 0.02, "kn": 500, "gn": 4.0},
        "bodies": [
            {"name": "checkerboard ground", "api": "ChBodyEasyBox", "fixed": True, "contact": True, "visual": "checkerboard tiles"},
            {"name": "convex roll", "api": "ChBodyEasyCylinder", "contact_proxy": "small x-axis cylinder", "visual": "ChTriangleMeshConnected polynomial revolution mesh plus stripes"},
        ],
        "equations": ["r(x)=max(0, -3.6*x^2+0.0165)", "mass=rho*pi*inertia_radius^2*length", "omega_norm=||omega||"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000194",
        "name": "convex roll SMC contact",
        "metadata": metadata,
        "graph": graph,
        "code_file": "convex_roll_contact_curated.py",
        "weak_prompt": "Can you build a PyChrono convex roller contact demo with a polynomial roll visual on a checkerboard ground and no-vis contact diagnostics?",
        "precise_prompt": "Write a PyChrono SMC convex-roll contact demo with Bullet collision, gravity [0,0,-9.81], a checkerboard contact ground, ChContactMaterialSMC friction 0.9, restitution 0.02, kn=kt=500, gn=gt=4, a small x-axis ChBodyEasyCylinder contact proxy of radius 0.0165 and length 0.1, polynomial profile visual r(x)=max(0,-3.6*x^2+0.0165) revolved with 51 profile samples and 48 azimuth tiles, initial tilt_y=pi/16, angular speed -200 rad/s, dt=0.0001, and no-vis diagnostics for roller position, omega vector, omega norm, max omega, contacts, max contacts, minimum z, mass, collision radius, tilt, profile sample count, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a small convex roller spinning on a contact ground.",
        "nl2api_precise_user": "Give me the graph for a polynomial-profile convex roll using an SMC cylindrical contact proxy and triangle-mesh visual.",
        "think_api2nl_weak": ["Read the graph as a convex-roll contact analogue", "Translate the SMC cylinder as the contact proxy", "Mention the polynomial visual mesh separately", "Keep checkerboard ground and roll stripes visible", "Ask for contact and angular-velocity diagnostics"],
        "think_api2nl_precise": ["Preserve polynomial coefficients, length, radius, tilt, speed, and step", "Map SMC material constants to friction, restitution, kn, and damping", "Map the visual roll to ChTriangleMeshConnected", "Compute omega_norm and min_z", "Require contact counts"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet collision", "Create a contact ground body", "Create a small cylinder contact proxy for the roll", "Attach a polynomial revolution mesh visual", "Validate contacts, z height, and angular velocity"],
        "think_nl2api_precise": ["Map r(x)=max(0,-3.6*x^2+0.0165)", "Map mesh samples to profile and revolution loops", "Map inertia radius to mass/inertia", "Map initial spin to SetAngVelParent", "Expose max_contacts and max_omega"],
        "think_code_weak": ["Build the SMC contact system", "Add checkerboard visual tiles to the ground", "Create the tilted rolling cylinder contact body", "Build the polynomial mesh visual", "Step the contact dynamics", "Track contacts, min z, and omega norm", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact profile, radius, length, tilt, spin, material, and dt", "Create ChTriangleMeshConnected from the revolved profile", "Use a stable short-run angular speed for validation", "Compute omega_norm=||omega||", "Track max_contacts, max_omega, and min_z", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My convex roll demo only shows a cylinder, so it loses the polynomial shape and gives no contact evidence. What should I repair?",
        "think_repair": ["Keep the rolling contact mechanism", "Use a cylinder as the robust contact proxy", "Attach a polynomial revolution mesh for the visible roll shape", "Use ChSystemSMC material settings", "Print contact and omega diagnostics"],
        "repair_answer": "Targeted repair:\n- Keep the cylinder contact proxy for robust SMC contact, but attach a `ChTriangleMeshConnected` visual generated from `r(x)=max(0,-3.6*x*x+0.0165)`.\n- Add checkerboard ground visuals so roll motion is readable.\n- Set SMC friction, restitution, stiffness, and damping explicitly.\n- Print roller position, omega vector, omega norm, contact counts, and minimum z in `--no-vis`.",
        "code_note": "The generated code separates contact geometry from visual profile so the roller remains stable and still teaches the convex shape construction.",
    }


def sphere_quad_config() -> dict:
    diagnostics = ["avg_z", "triangle_avg_z", "quad_avg_z", "avg_z_delta", "position_norm", "max_position_norm", "min_avg_z", "speed_sums", "contacts", "max_contacts", "spheres", "patches", "friction", "restitution", "kn", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/create_sphere_quad_contact.py",
        "source_group": "ports",
        "domain": "sphere_triangle_quad_patch_contact",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasySphere", "ChBodyEasyBox", "ChTriangleMeshConnected", "ChVisualShapeTriangleMesh"],
        "constants": {"RADIUS": 0.1, "MASS": 0.2, "CONTACT_STIFFNESS": 20000.0, "FRICTION": 0.2, "RESTITUTION": 0.75, "GRAVITY": 9.81, "PATCH_SIZE": 1.0, "STEP": 0.0002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "sphere contact on triangle-pair versus quad-patch visuals",
        "mechanism_summary": "Two side-by-side SMC scenes compare spheres moving on a two-triangle patch visual and an alternate quad-style patch visual, with identical sphere sets and contact material.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with left/right average heights, position norm, speed sums, contact count, material constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -9.81]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.2, "restitution": 0.75, "kn": 20000},
        "bodies": [
            {"name": "triangle_pair_patch", "api": "ChBodyEasyBox", "contact": True, "visual": "two-triangle mesh overlay", "x_offset": -1.35},
            {"name": "quad_patch", "api": "ChBodyEasyBox", "contact": True, "visual": "alternate two-triangle quad-style mesh overlay", "x_offset": 1.35},
            {"name": "spheres", "api": "ChBodyEasySphere", "count": 14, "radius": 0.1, "mass": 0.2, "initial_velocity": "radial pattern"},
        ],
        "validation": {"equations": ["avg_z=sum(z_i)/N", "avg_z_delta=triangle_avg_z-quad_avg_z", "position_norm=sqrt(sum(|p_i|^2))"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000195",
        "name": "sphere triangle-vs-quad patch contact",
        "metadata": metadata,
        "graph": graph,
        "code_file": "sphere_quad_patch_contact_curated.py",
        "weak_prompt": "Can you make a PyChrono contact demo comparing spheres on a two-triangle patch versus a quad-style patch, with a no-vis height/contact summary?",
        "precise_prompt": "Write a PyChrono SMC triangle-vs-quad patch contact demo with Bullet collision, gravity [0,0,-9.81], sphere radius 0.1, mass 0.2, friction 0.2, restitution 0.75, kn=kt=20000, gn=gt=0, two side-by-side contact supports at x=-1.35 and x=1.35, one patch visual drawn as two triangles and the other as a quad-style two-triangle overlay, seven spheres per side with radial initial velocities, dt=0.0002, and no-vis diagnostics for overall average z, triangle-side average z, quad-side average z, height delta, position norm, max position norm, min average z, left/right speed sums, contacts, max contacts, sphere count, patch count, friction, restitution, kn, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a sphere contact patch comparison: triangle pair on one side, quad-style patch on the other.",
        "nl2api_precise_user": "Give me the graph for two SMC patch contact scenes with 14 spheres total and identical material constants.",
        "think_api2nl_weak": ["Read the graph as a side-by-side contact patch comparison", "Translate two supports as triangle-pair and quad-style patch visuals", "Mention identical SMC sphere sets on both sides", "Ask for height, speed, and contact diagnostics", "Keep material constants explicit"],
        "think_api2nl_precise": ["Preserve radius, mass, material, patch offsets, gravity, and step", "Map patch visuals to ChTriangleMeshConnected overlays", "Map spheres to ChBodyEasySphere with initial velocity pattern", "Compute avg_z_delta between the two sides", "Require contact and position-norm diagnostics"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet collision", "Create two contact supports", "Add triangle/quad patch mesh visuals", "Spawn matching sphere groups", "Validate average heights and contacts"],
        "think_nl2api_precise": ["Map seven spheres per side", "Map density from mass and radius", "Map material setters for friction, restitution, and kn", "Compute left/right avg z and speed sums", "Expose max_contacts and max_position_norm"],
        "think_code_weak": ["Build the SMC comparison system", "Add the two patch supports and visual overlays", "Add matching visible sphere groups", "Step contact dynamics", "Compute average z on both sides", "Track contacts and position norm", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact radius, mass, material, patch size, offsets, and dt", "Build ChTriangleMeshConnected patch visuals", "Initialize sphere velocities with the radial pattern", "Compute avg_z_delta and position_norm", "Track max_contacts, min_avg_z, and max_position_norm", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My patch-contact example does not separate the triangle and quad cases in the output. What should I add?",
        "think_repair": ["Keep the two side-by-side contact scenes", "Give each patch its own sphere group", "Compute separate average heights", "Track speed sums and contacts", "Print material constants"],
        "repair_answer": "Targeted repair:\n- Keep separate `triangle_pair` and `quad_patch` sphere lists.\n- Compute `triangle_avg_z`, `quad_avg_z`, and `avg_z_delta` instead of only a global value.\n- Track `system.GetNumContacts()` and `max_contacts`.\n- Print position norm, speed sums, material constants, sphere count, and patch count in `--no-vis`.",
        "code_note": "The record teaches how to keep side-by-side contact cases comparable with separate group diagnostics.",
    }


def adhesive_contact_config() -> dict:
    diagnostics = ["y", "vy", "length", "gap", "target", "target_error", "max_target_error", "spring_force", "visual_length", "min_gap", "max_compression", "contacts", "max_contacts", "adhesion", "drive_k", "drive_c", "contact_k", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/contact_sphere_sphere_eapm.py",
        "source_group": "ports",
        "domain": "adhesive_sphere_sphere_contact",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChBodyEasyBox"],
        "constants": {"RADIUS": 0.1, "MASS": 1.6, "CONTACT_STIFFNESS": 100000.0, "CONTACT_DAMPING": 0.001, "ADHESION_FORCE": 0.01, "DRIVE_STIFFNESS": 100000.0, "DRIVE_DAMPING": 20.0, "D_MOVE": 0.002, "STEP": 0.0002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "adhesive sphere-sphere contact loading",
        "mechanism_summary": "A moving SMC contact sphere is driven into a fixed sphere by a real TSDA loading spring while a constant adhesive contact force and a coil-rendered visual spring are applied.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with driven target distance, gap/compression, spring force, adhesion, contact count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, 0]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0, "restitution": 0, "kn": 100000, "gn": 0.001, "adhesion": 0.01},
        "bodies": [
            {"name": "fixed sphere", "api": "ChBodyEasySphere", "radius": 0.1, "fixed": True, "contact": True},
            {"name": "moving sphere", "api": "ChBodyEasySphere", "radius": 0.1, "mass": 1.6, "initial_distance": 0.2, "contact": True},
            {"name": "travel guide", "api": "ChBodyEasyBox", "fixed": True, "visual_only": True},
        ],
        "links": [
            {"api": "ChLinkTSDA", "name": "physical loading spring", "k": 100000, "c": 20, "rest_length": "target_distance(t)"},
            {"api": "ChLinkTSDA", "name": "visual coil", "k": 0, "c": 0, "visual": "ChVisualShapeSpring"},
        ],
        "equations": ["target=2R-(D_MOVE/T_MOVE)*t during loading", "gap=length-2R", "compression=max(0,-gap)", "target_error=length-target"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000196",
        "name": "adhesive sphere-sphere contact loading",
        "metadata": metadata,
        "graph": graph,
        "code_file": "adhesive_sphere_contact_curated.py",
        "weak_prompt": "Can you make a PyChrono adhesive sphere contact demo where one sphere is slowly pulled into another, with a coil spring visual and no-vis gap diagnostics?",
        "precise_prompt": "Write a PyChrono SMC adhesive sphere-sphere contact demo with zero gravity, two radius 0.1 spheres, moving sphere mass 1.6, ChContactMaterialSMC friction 0, restitution 0, kn=kt=100000, gn=gt=0.001, adhesion 0.01, a physical ChLinkTSDA loading spring with k=100000 and c=20, target distance moving from 2R to 2R-0.002 over 0.5 s then unloading, a zero-force ChVisualShapeSpring coil offset at x=0.24, dt=0.0002, and no-vis diagnostics for y, vy, current length, gap, target distance, target error, max target error, spring force, visual spring length, min gap, max compression, contacts, max contacts, adhesion, drive stiffness/damping, contact stiffness, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for two adhesive contact spheres loaded by a spring.",
        "nl2api_precise_user": "Give me the graph for an adhesive SMC sphere contact with target-distance loading and a TSDA drive spring.",
        "think_api2nl_weak": ["Read the graph as adhesive sphere-sphere contact", "Translate the real TSDA as the loading actuator", "Keep the coil spring as visual-only offset geometry", "Mention target-distance loading and unloading", "Ask for gap, compression, spring force, and contacts"],
        "think_api2nl_precise": ["Preserve radius, mass, contact stiffness/damping, adhesion, drive k/c, and step", "Map SetAdhesion to the SMC material", "Map target_distance(t) to changing rest length", "Compute gap=length-2R and compression=max(0,-gap)", "Require target error and contact counts"],
        "think_nl2api_weak": ["Use ChSystemSMC with zero gravity", "Create fixed and moving contact spheres", "Set adhesive SMC material parameters", "Add physical TSDA loading spring plus visual-only coil", "Validate gap, target tracking, and contacts"],
        "think_nl2api_precise": ["Map target loading to rest-length updates", "Map drive spring to ChLinkTSDA with k=1e5 c=20", "Map visual spring to zero-force ChLinkTSDA", "Map adhesion to ChContactMaterialSMC.SetAdhesion", "Expose min_gap and max_compression"],
        "think_code_weak": ["Build the adhesive SMC contact system", "Create visible fixed and moving spheres", "Add the physical loading TSDA", "Add the zero-force coil visual", "Update spring rest lengths from target_distance(t)", "Track gap, compression, target error, and contacts", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact radius, mass, contact material, adhesion, drive constants, and dt", "Compute target_distance for loading/unloading", "Set both TSDA rest lengths each step", "Compute gap=length-2R and target_error=length-target", "Track min_gap, max_compression, and max_contacts", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My adhesive contact example moves the sphere but does not expose adhesion, compression, or target tracking. What should I repair?",
        "think_repair": ["Keep the adhesive two-sphere setup", "Set adhesive SMC material parameters explicitly", "Use a physical TSDA drive spring", "Update target rest length over time", "Print gap, compression, target error, and contacts"],
        "repair_answer": "Targeted repair:\n- Use `ChContactMaterialSMC.SetAdhesion(0.01)` along with explicit stiffness and damping.\n- Drive the moving sphere with a real `ChLinkTSDA`, not by teleporting the body.\n- Update the drive spring rest length with the loading/unloading target distance.\n- Keep a zero-force `ChVisualShapeSpring` coil as visualization only.\n- Print gap, compression, target error, spring force, contacts, adhesion, and object counts in `--no-vis`.",
        "code_note": "This contact record ties the adhesive material parameter to a real loading spring and numerical gap/compression checks.",
    }


def main() -> int:
    configs = [generic_offset_config(), convex_roll_config(), sphere_quad_config(), adhesive_contact_config()]
    rows = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    write_jsonl(BATCH_PATH, rows + new_rows)
    print(f"wrote {len(new_rows)} new records; batch010 now has {len(rows) + len(new_rows)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
