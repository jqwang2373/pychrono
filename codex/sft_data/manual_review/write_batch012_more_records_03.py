#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_012_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000233",
    "pychrono_manual_gold_v2_000234",
    "pychrono_manual_gold_v2_000235",
    "pychrono_manual_gold_v2_000236",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def planar_config() -> dict:
    diagnostics = [
        "pos",
        "vel",
        "planar_z_error",
        "max_abs_z_error",
        "spring_length",
        "spring_rate",
        "spring_force",
        "max_spring_force",
        "max_speed",
        "k",
        "c",
        "rest",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "mbs/misc/planar.py",
        "source_group": "mbs",
        "domain": "planar_constraint_tsda_slider",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPlanar", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"SPRING_K": 100.0, "SPRING_C": 5.0, "REST_LENGTH": 1.9, "STEP": 0.005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "planar-constrained body pulled by a visible TSDA",
        "mechanism_summary": "A visible box is constrained to an xy plane with `ChLinkLockPlanar` while an out-of-plane `ChLinkTSDA` coil spring pulls from a fixed point above the ground.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with planar z error, TSDA length/rate/force, spring constants, max force/speed, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBodyEasyBox", "fixed": True, "visual": "thin gray plane marker"},
            {"name": "slider_box", "api": "ChBodyEasyBox", "mass": "density 10 box", "initial_position": [-1.25, -0.75, 0.1], "visual": "orange box"},
        ],
        "links": [
            {"api": "ChLinkLockPlanar", "between": ["ground", "slider_box"], "frame": [-1.25, -0.75, 0], "constraint": "body remains on the xy plane"},
            {"api": "ChLinkTSDA", "between": ["ground", "slider_box"], "ground_anchor": [0, 0, 2], "body_anchor": [0, 0, 0], "rest_length": 1.9, "k": 100.0, "c": 5.0, "visual": "ChVisualShapeSpring coil"},
        ],
        "equations": ["plane check: z_body ~= 0.1", "F=-k*(length-L0)-c*length_rate", "max_abs_z_error=max(|z_body-0.1|)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000233",
        "name": "planar spring slider",
        "metadata": metadata,
        "graph": graph,
        "code_file": "planar_spring_slider_curated.py",
        "weak_prompt": "Can you make a PyChrono demo where a box is constrained to slide on a plane while a visible coil spring pulls it from an anchor above the plane, with a no-vis check for the plane constraint and spring force?",
        "precise_prompt": "Write a PyChrono zero-gravity planar-constraint demo with a fixed thin ground box, one visible dynamic box initially at `(-1.25,-0.75,0.1)`, a `ChLinkLockPlanar` initialized at `(-1.25,-0.75,0)` to keep the body on the xy plane, and one `ChLinkTSDA` from ground point `(0,0,2)` to the body origin with rest length 1.9, spring coefficient 100, damping 5, rendered with `ChVisualShapeSpring(0.05,80,15)`. Use dt=0.005 and add no-vis diagnostics for position, velocity, planar z error, max z error, spring length/rate/force, max spring force, max speed, constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a planar-constrained slider pulled by a coil TSDA spring.",
        "nl2api_precise_user": "Give me the object graph for one `ChLinkLockPlanar` body and a `ChLinkTSDA` with L0=1.9, k=100, c=5 from `(0,0,2)` to the body origin.",
        "think_api2nl_weak": ["Read the graph as a planar constraint plus TSDA spring example", "Mention the visible sliding box and fixed plane", "Ask for a coil spring visual instead of a straight segment", "Use F=-k*(length-L0)-c*rate for force diagnostics", "Require no-vis planar z-error checks"],
        "think_api2nl_precise": ["Preserve zero gravity, body pose, planar frame, anchor points, L0, k, c, and step", "Map the plane constraint to ChLinkLockPlanar", "Map the spring-damper to ChLinkTSDA with ChVisualShapeSpring", "Use z_body-0.1 as the constraint violation metric", "Require spring force and max speed diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed ground and one dynamic visible box", "Attach ChLinkLockPlanar to constrain the box to the xy plane", "Attach ChLinkTSDA to a high fixed anchor", "Validate z error, spring length, rate, and force"],
        "think_nl2api_precise": ["Map the body start pose to (-1.25,-0.75,0.1)", "Map the planar frame to (-1.25,-0.75,0)", "Map TSDA anchors to ground (0,0,2) and body origin", "Map L0=1.9, k=100, c=5", "Expose max_abs_z_error and max_spring_force"],
        "think_code_weak": ["Build the zero-gravity system, fixed plane, and sliding box", "Initialize ChLinkLockPlanar at the xy-plane frame", "Initialize ChLinkTSDA between the high anchor and the body", "Render the spring with ChVisualShapeSpring", "Advance the constrained motion", "Print z-error and spring-force diagnostics"],
        "think_code_precise": ["Use exact start pose, spring constants, anchor points, and dt", "Keep the slider visible and the ground as a plane marker", "Use ChLinkLockPlanar for the constraint, not a visual guide", "Use F=-k*(length-L0)-c*rate through the TSDA force output", "Track max z error, force, and speed", "Keep argparse --no-vis runnable"],
        "repair_user": "My planar slider demo shows a box and a line to an anchor, but the body drifts off the plane and the spring is not recognizable. What should I repair?",
        "think_repair": ["Keep the one-body planar slider mechanism", "Add a real ChLinkLockPlanar constraint", "Use ChLinkTSDA for the spring-damper", "Attach ChVisualShapeSpring so the connector renders as a coil", "Print planar z error and spring force diagnostics"],
        "repair_answer": "Targeted repair:\n- Add `ChLinkLockPlanar` between the fixed ground and the moving body at the desired plane frame.\n- Replace the visual-only connector with a real `ChLinkTSDA` from the fixed anchor to the body anchor.\n- Attach `ChVisualShapeSpring` to the TSDA so the spring renders as a coil.\n- In `--no-vis`, print `z_body-0.1`, max z error, spring length/rate/force, max spring force, and object counts.",
        "code_note": "The training signal is that the plane constraint and the TSDA spring are separate physical links, and the spring should be visualized as a coil.",
    }


def auxref_config() -> dict:
    diagnostics = [
        "chbody_pos",
        "aux_com",
        "aux_ref",
        "velocities",
        "angles",
        "angle_gap",
        "max_angle_gap",
        "max_length_error",
        "max_ref_speed",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "mbs/misc/aux_ref.py",
        "source_group": "mbs",
        "domain": "auxref_pendulum_com_reference",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyAuxRef", "ChLinkLockRevolute", "ChVisualShapeCylinder"],
        "constants": {"LENGTH": 1.0, "MASS": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "ChBody and ChBodyAuxRef pendulum comparison",
        "mechanism_summary": "Two identical revolute pendulums compare a centroidal `ChBody` with a `ChBodyAuxRef` whose reference frame is at the pin and whose COM is offset by `(1,0,0)`.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with ChBody COM, AuxRef COM/reference frames, angle gap, length error, reference-frame speed, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "two pivot cylinders at z=+1 and z=-1"},
            {"name": "centroidal_pendulum", "api": "ChBody", "mass": 1.0, "initial_com": [1, 0, 1], "visual": "red cylinder centered at COM"},
            {"name": "auxref_pendulum", "api": "ChBodyAuxRef", "mass": 1.0, "reference_frame": [0, 0, -1], "com_to_ref": [1, 0, 0], "visual": "blue cylinder offset from reference frame"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["ground", "centroidal_pendulum"], "pivot": [0, 0, 1]},
            {"api": "ChLinkLockRevolute", "between": ["ground", "auxref_pendulum"], "pivot": [0, 0, -1]},
        ],
        "equations": ["len1=|COM_ChBody-pivot|", "len2=|COM_AuxRef-ref_frame|", "angle_gap=|atan2(-dy,dx)_1-atan2(-dy,dx)_2|"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000234",
        "name": "AuxRef pendulum comparison",
        "metadata": metadata,
        "graph": graph,
        "code_file": "auxref_pendulum_pair_curated.py",
        "weak_prompt": "Can you make a PyChrono comparison of a normal pendulum body and an AuxRef pendulum, so I can see how the COM frame differs from the reference frame and verify both swing the same way?",
        "precise_prompt": "Write a PyChrono gravity pendulum comparison with one `ChBody` pendulum whose COM starts at `(1,0,1)` and one `ChBodyAuxRef` pendulum whose reference frame starts at `(0,0,-1)` with `SetFrameCOMToRef((1,0,0))`. Pin each body to a fixed ground body using `ChLinkLockRevolute` at `(0,0,1)` and `(0,0,-1)`, render both pendulums with visible cylinders, use mass 1, inertia `(0.2,1,1)`, dt=0.001, and print no-vis diagnostics for `ChBody.GetPos()`, AuxRef COM position, AuxRef reference position, speeds, angles, angle gap, max angle gap, max length error, max reference speed, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for comparing `ChBody` and `ChBodyAuxRef` pendulums.",
        "nl2api_precise_user": "Give me the graph for two revolute pendulums where the AuxRef body has its reference frame at the pivot and COM offset `(1,0,0)`.",
        "think_api2nl_weak": ["Read the graph as a frame-convention comparison", "Mention one ChBody pendulum and one ChBodyAuxRef pendulum", "Ask to show both COM and reference-frame positions", "Use revolute links at the two pivots", "Require angle and length-error diagnostics"],
        "think_api2nl_precise": ["Preserve pivots, COM offset, mass, inertia, gravity, and step", "Map the ordinary pendulum to ChBody.GetPos as COM", "Map the AuxRef pendulum to reference frame plus COM offset", "Use len=1 and angle_gap as validation checks", "Require reference-frame speed output"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create a fixed ground with two pivot markers", "Create one centroidal ChBody pendulum", "Create one ChBodyAuxRef with COM-to-reference offset", "Pin both with ChLinkLockRevolute and compare diagnostics"],
        "think_nl2api_precise": ["Map ChBody initial COM to (1,0,1)", "Map AuxRef reference frame to (0,0,-1)", "Map SetFrameCOMToRef to (1,0,0)", "Map both pivots to revolute joints", "Expose max_length_error, angle_gap, and max_ref_speed"],
        "think_code_weak": ["Build the two-pivot ground body", "Create the ordinary ChBody pendulum and visual cylinder", "Create the ChBodyAuxRef pendulum with COM offset", "Add one revolute joint per pendulum", "Advance both under gravity", "Print COM, reference, angle, and length diagnostics"],
        "think_code_precise": ["Use exact masses, inertia, pivots, offset, gravity, and dt", "Render cylinders so both pendulums are visible", "Use ChBodyAuxRef.SetFrameCOMToRef for the offset model", "Compute angles from COM relative to each pivot/reference frame", "Track angle gap, length error, and reference speed", "Keep argparse --no-vis runnable"],
        "repair_user": "My AuxRef example only prints the body position, so I cannot tell whether I am looking at the COM or the reference frame. What should I repair?",
        "think_repair": ["Keep the two-pendulum comparison", "Use ChBodyAuxRef for the offset-reference pendulum", "Print both GetPos and GetFrameRefToAbs positions", "Compute pendulum length from COM to pivot/reference", "Print angle-gap diagnostics"],
        "repair_answer": "Targeted repair:\n- For the ordinary `ChBody`, treat `GetPos()` as the COM position.\n- For the `ChBodyAuxRef`, print both `GetPos()` for COM and `GetFrameRefToAbs().GetPos()` for the reference frame.\n- Set `SetFrameCOMToRef(ChFramed(ChVector3d(1,0,0), QUNIT))` so the difference is explicit.\n- Validate both pendulums with length error, angle gap, reference-frame speed, and object counts.",
        "code_note": "This record teaches the practical difference between the body COM frame and an AuxRef reference frame.",
    }


def earthquake_config() -> dict:
    diagnostics = [
        "table",
        "target_yz",
        "top_brick",
        "avg_y",
        "avg_speed",
        "min_stack_y",
        "max_abs_z",
        "contacts",
        "max_contacts",
        "bricks",
        "amp_y",
        "amp_z",
        "freq",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "mbs/misc/earthquake.py",
        "source_group": "mbs",
        "domain": "earthquake_shaker_brick_stack",
        "api_tags": ["ChSystemNSC", "ChBody", "ChCollisionShapeBox", "ChLinkLockLock", "ChFunctionSine", "ChVisualShapeBox"],
        "constants": {"BRICKS_Y": 6, "MOTION_Y_AMPLITUDE": 0.001, "MOTION_Z_AMPLITUDE": 0.12, "MOTION_FREQUENCY": 1.5, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "earthquake shaker table with brick stack",
        "mechanism_summary": "Six contact bricks rest on a collision-enabled table driven by a locked joint with imposed sine motion in Y and Z, producing a compact earthquake-style shaking demo.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with table target motion, top brick state, average stack height/speed, contact counts, sine parameters, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision": "BULLET", "solver_iterations": 70},
        "material": {"api": "ChContactMaterialNSC", "friction": 0.5, "damping": 0.2, "compliance": 1.0e-7, "tangential_compliance": 1.0e-7},
        "bodies": [
            {"name": "brick_stack", "api": "ChBody", "count": 6, "shape": "ChCollisionShapeBox plus ChVisualShapeBox", "size": [0.25, 0.12, 0.12]},
            {"name": "floor", "api": "ChBody", "fixed": True, "collision": "large box"},
            {"name": "shaking_table", "api": "ChBody", "shape": "ChCollisionShapeBox plus ChVisualShapeBox", "size": [1.0, 0.2, 1.0]},
        ],
        "links": [
            {"api": "ChLinkLockLock", "between": ["shaking_table", "floor"], "motion_y": "0.001*sin(2*pi*1.5*t)", "motion_z": "0.12*sin(2*pi*1.5*t)"}
        ],
        "equations": ["y_table=0.001*sin(2*pi*1.5*t)", "z_table=0.12*sin(2*pi*1.5*t)", "avg_y=sum(y_brick)/6"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000235",
        "name": "earthquake shaker stack",
        "metadata": metadata,
        "graph": graph,
        "code_file": "earthquake_shaker_stack_curated.py",
        "weak_prompt": "Can you build a small PyChrono earthquake-table demo with a stack of bricks on a shaking platform, and print enough headless diagnostics to know the table motion and contacts are working?",
        "precise_prompt": "Write a PyChrono NSC Bullet contact demo with six collision-enabled brick bodies of size `(0.25,0.12,0.12)` stacked in y on a table of size `(1.0,0.2,1.0)`, a fixed floor, an NSC material with friction 0.5, damping 0.2, compliance `1e-7`, and a `ChLinkLockLock` between table and floor imposing `SetMotionY(ChFunctionSine(0.001,1.5))` and `SetMotionZ(ChFunctionSine(0.12,1.5))`. Use solver iterations 70, dt=0.0005, visible box shapes for all physical bodies, and no-vis diagnostics for table position, sine target y/z, top brick position, average stack y, average brick speed, min stack y, max absolute z, current/max contacts, brick count, amplitudes, frequency, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a shaking-table brick stack with contact.",
        "nl2api_precise_user": "Give me the graph for six NSC bricks on a table driven in Y and Z by sine functions with amplitudes 0.001 and 0.12 at 1.5 Hz.",
        "think_api2nl_weak": ["Read the graph as an imposed-motion contact stack", "Mention the brick stack, shaking table, and fixed floor", "Ask for visible boxes and contact diagnostics", "Map the table driver to ChLinkLockLock motion functions", "Require no-vis target-motion checks"],
        "think_api2nl_precise": ["Preserve brick count, box sizes, material values, sine amplitudes, frequency, solver, and step", "Map contact geometry to ChCollisionShapeBox", "Map table motion to ChFunctionSine on Y and Z", "Use target_yz and contacts as validation outputs", "Require stack height and top-brick diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with Bullet collision", "Create six collision-enabled brick bodies", "Create fixed floor and movable table", "Lock the table to the floor with ChLinkLockLock", "Impose sine motion in Y and Z and validate contacts"],
        "think_nl2api_precise": ["Map brick dimensions and count", "Map NSC material friction, damping, and compliance", "Map y=0.001*sin(2*pi*1.5*t)", "Map z=0.12*sin(2*pi*1.5*t)", "Expose contacts, max_contacts, avg_y, and top_brick"],
        "think_code_weak": ["Build the NSC contact system and material", "Create the visible brick stack, floor, and table", "Attach ChLinkLockLock between table and floor", "Assign sine functions for Y and Z table motion", "Advance the contact stack", "Print target motion, brick, and contact diagnostics"],
        "think_code_precise": ["Use exact brick/table sizes, sine amplitudes, frequency, material values, solver iterations, and dt", "Give every collision body a matching box visual", "Use ChFunctionSine through SetMotionY and SetMotionZ", "Track contact count, stack height, and max z displacement", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My earthquake demo has a moving table, but the bricks do not collide reliably and the headless output does not show whether the imposed sine motion matches the requested amplitudes. What should I repair?",
        "think_repair": ["Keep the shaking table and brick stack", "Add box collision and visuals to every brick and the table", "Use a shared NSC contact material with compliance", "Drive the table with ChLinkLockLock sine functions", "Print target_yz, table pose, and contact diagnostics"],
        "repair_answer": "Targeted repair:\n- Give each brick and the table both `ChCollisionShapeBox` and `ChVisualShapeBox` geometry.\n- Use an NSC material with friction, damping, and compliance set consistently across the stack.\n- Connect the table to the fixed floor with `ChLinkLockLock` and set Y/Z motions using `ChFunctionSine`.\n- In `--no-vis`, print the actual table position, target y/z sine values, top brick position, stack statistics, contacts, amplitudes, frequency, and object counts.",
        "code_note": "The key training signal is the combination of imposed table motion and contact-enabled stacked bodies.",
    }


def trimesh_config() -> dict:
    diagnostics = [
        "easy_pos",
        "aux_com",
        "aux_ref",
        "easy_mass",
        "aux_mass",
        "min_y",
        "max_speed",
        "contacts",
        "max_contacts",
        "mesh",
        "envelope",
        "margin",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "mbs/misc/collision_trimesh.py",
        "source_group": "mbs",
        "domain": "triangle_mesh_collision_auxref",
        "api_tags": ["ChSystemNSC", "ChBodyEasyMesh", "ChBodyAuxRef", "ChTriangleMeshConnected", "ChVisualShapeTriangleMesh", "ChCollisionShapeTriangleMesh", "ChBodyEasyBox"],
        "constants": {"MESH_FILE": "models/bulldozer/shoe_view.obj", "AUX_MASS": 16.0, "ENVELOPE": 0.001, "MARGIN": 0.001, "STEP": 0.005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "triangle mesh collision with automatic and AuxRef bodies",
        "mechanism_summary": "A contact floor supports two uses of the same shoe mesh: an automatic `ChBodyEasyMesh` body and a manual `ChBodyAuxRef` with triangle-mesh visual and collision shapes.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with automatic mesh pose/mass, AuxRef COM/reference poses, mesh file, collision envelope/margin, contact count, speed, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision": "BULLET", "default_envelope": 0.001, "default_margin": 0.001},
        "bodies": [
            {"name": "floor", "api": "ChBodyEasyBox", "fixed": True, "collision": True, "visual": "blue box"},
            {"name": "automatic_mesh_body", "api": "ChBodyEasyMesh", "mesh": "models/bulldozer/shoe_view.obj", "density": 7000, "initial_position": [0.5, 0.5, 0], "visual": "green mesh"},
            {"name": "manual_auxref_mesh_body", "api": "ChBodyAuxRef", "mass": 16.0, "inertia_xx": [0.270, 0.400, 0.427], "inertia_xy": [0.057, 0.037, -0.062], "com_to_ref": [0.12, 0, 0], "visual": "ChVisualShapeTriangleMesh", "collision": "ChCollisionShapeTriangleMesh"},
        ],
        "mesh_pipeline": ["LoadWavefrontMesh(GetChronoDataFile(mesh))", "Transform by (0.01,0,0)", "Attach visual triangle mesh", "Attach collision triangle mesh"],
        "equations": ["min_y=min(y_easy,y_aux)", "max_speed=max(|v_easy|,|v_aux|)", "aux_ref=body_aux.GetFrameRefToAbs().GetPos()"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000236",
        "name": "triangle mesh collision comparison",
        "metadata": metadata,
        "graph": graph,
        "code_file": "trimesh_auxref_collision_curated.py",
        "weak_prompt": "Can you make a PyChrono triangle-mesh collision example that compares `ChBodyEasyMesh` with a manual AuxRef mesh body, and prints headless mass/frame/contact diagnostics?",
        "precise_prompt": "Write a PyChrono NSC Bullet triangle-mesh collision demo using `models/bulldozer/shoe_view.obj`, default collision envelope and margin 0.001, a fixed `ChBodyEasyBox` floor, one automatic `ChBodyEasyMesh` shoe at `(0.5,0.5,0)` with density 7000, and one manual `ChBodyAuxRef` shoe at `(0,0.5,0)` with mass 16, inertia XX `(0.270,0.400,0.427)`, inertia XY `(0.057,0.037,-0.062)`, `SetFrameCOMToRef((0.12,0,0))`, `ChVisualShapeTriangleMesh`, and `ChCollisionShapeTriangleMesh`. Use dt=0.005 and no-vis diagnostics for automatic mesh position/mass, AuxRef COM/reference positions, AuxRef mass, min y, max speed, current/max contacts, mesh file, envelope, margin, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a triangle mesh collision demo with both easy and manual body construction.",
        "nl2api_precise_user": "Give me the graph for a `ChBodyEasyMesh` shoe and a manual `ChBodyAuxRef` shoe using `ChTriangleMeshConnected` visual and collision shapes.",
        "think_api2nl_weak": ["Read the graph as a mesh-body construction comparison", "Mention the automatic ChBodyEasyMesh and manual ChBodyAuxRef paths", "Ask for triangle-mesh visual and collision geometry", "Include the contact floor and collision margin settings", "Require mass, frame, and contact diagnostics"],
        "think_api2nl_precise": ["Preserve mesh file, density, mass, inertia, COM offset, envelope, margin, and step", "Map the easy path to ChBodyEasyMesh", "Map the manual path to ChTriangleMeshConnected plus visual and collision shapes", "Use AuxRef COM/reference outputs as frame diagnostics", "Require min_y, max_speed, and contacts"],
        "think_nl2api_weak": ["Use ChSystemNSC with Bullet collision", "Set triangle-mesh collision envelope and margin", "Create a fixed contact floor", "Create one body with ChBodyEasyMesh", "Create one AuxRef body with explicit mesh visual/collision shapes"],
        "think_nl2api_precise": ["Map the mesh path to GetChronoDataFile", "Map automatic mesh density to ChBodyEasyMesh", "Map AuxRef mass, inertia, and COM-to-reference offset", "Map ChTriangleMeshConnected to both visual and collision shape creation", "Expose mass, frame, contact, and object-count diagnostics"],
        "think_code_weak": ["Build the NSC Bullet system and floor", "Set default collision envelope and margin", "Create the automatic ChBodyEasyMesh shoe", "Load the mesh manually for the AuxRef visual and collision shapes", "Advance the short contact scene", "Print mass, frame, speed, and contact diagnostics"],
        "think_code_precise": ["Use exact mesh file, envelope, margin, mass, inertia, offset, density, and dt", "Use ChBodyEasyMesh for the automatic body", "Use ChTriangleMeshConnected for manual visual and collision meshes", "Set AuxRef COM-to-reference frame explicitly", "Track min_y, max_speed, and max_contacts", "Keep argparse --no-vis runnable"],
        "repair_user": "My mesh demo loads an OBJ for visualization only, so it never participates in collision and I cannot compare the automatic mesh body with the manual AuxRef path. What should I repair?",
        "think_repair": ["Keep the floor plus two mesh bodies", "Use ChBodyEasyMesh for the automatic path", "For the manual path load ChTriangleMeshConnected", "Attach both ChVisualShapeTriangleMesh and ChCollisionShapeTriangleMesh", "Print mass, frame, and contact diagnostics"],
        "repair_answer": "Targeted repair:\n- Keep one `ChBodyEasyMesh` body to show the automatic mesh construction path.\n- For the manual body, create a `ChBodyAuxRef`, set mass, inertia, and `SetFrameCOMToRef`, then load the OBJ into `ChTriangleMeshConnected`.\n- Attach the loaded mesh once as `ChVisualShapeTriangleMesh` and again as `ChCollisionShapeTriangleMesh` so it participates in contact.\n- Set a small collision envelope and margin, then print mesh path, masses, AuxRef COM/reference frames, contact counts, speed, and object counts in `--no-vis`.",
        "code_note": "The example distinguishes visual-only mesh loading from triangle-mesh collision geometry on a dynamic body.",
    }


def main() -> int:
    configs = [planar_config(), auxref_config(), earthquake_config(), trimesh_config()]
    rows = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    write_jsonl(BATCH_PATH, rows + new_rows)
    print(f"wrote {len(new_rows)} new records; batch now has {len(rows) + len(new_rows)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
