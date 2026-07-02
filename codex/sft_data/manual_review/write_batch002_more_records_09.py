#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_002_accepted_partial.jsonl"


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


def write_jsonl(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in records:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def nsc_callback_records() -> list[dict]:
    code = (MANUAL_DIR / "contact_callback_nsc_curated.py").read_text(encoding="utf-8")
    title = "NSC contact callback friction zones"
    summary = "two sliding boxes share an NSC contact material, but an AddContactCallback rewrites the composite friction coefficient based on contact point z so the z-positive lane is low friction and the z-negative lane is high friction."
    constants = {"BASE_FRICTION": 0.6, "LOW_FRICTION_Z_POSITIVE": 0.3, "HIGH_FRICTION_Z_NONPOSITIVE": 0.8, "BOX_INITIAL_SPEED": 5.0, "STEP": 0.001}
    diagnostics = ["contacts", "max_contacts", "callback_counts", "speeds", "x_positions", "reported_contacts", "reported_force_norms", "friction_zones"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/callbackNSC.py",
        "source_group": "mbs_misc",
        "domain": "nsc_contact_callbacks",
        "api_tags": ["ChSystemNSC", "ChCollisionSystem", "ChContactMaterialNSC", "ChContactMaterialCompositeNSC", "AddContactCallback", "ReportContactCallback", "ChBodyEasyBox", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 0.5 s no-vis runs passed; both friction zones produce contacts, callback counts, different sliding speeds, and ReportAllContacts force summaries."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision_system": "BULLET", "gravity": [0, -10, 0], "solver_iterations": 100},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "floor", "api": "ChBodyEasyBox", "size": [8, 0.2, 8], "fixed": True, "collision": True, "visual": "gray two-zone floor"},
            {"name": "high_box", "api": "ChBodyEasyBox", "size": [0.8, 0.4, 0.2], "mass": 10, "position": [-1, 0.205, -1], "velocity": [5, 0, 0], "lane": "z<=0 high friction"},
            {"name": "low_box", "api": "ChBodyEasyBox", "size": [0.8, 0.4, 0.2], "mass": 10, "position": [-1, 0.205, 1], "velocity": [5, 0, 0], "lane": "z>0 low friction"},
        ],
        "callbacks": [
            {"api": "AddContactCallback", "class": "ContactMaterialSwitcher", "cast": "CastToChContactMaterialCompositeNSC", "rule": "if contactinfo.vpA.z > 0 set static/sliding friction to 0.3 else 0.8"},
            {"api": "ReportContactCallback", "class": "CountingReporter", "purpose": "count contacts and sum reported force norm for watched boxes", "signature_note": "current PyChrono callback includes constraint_offset"},
        ],
        "validation": {"equations": ["mu(z)=0.3 for z>0 else 0.8", "speed=||body.GetPosDt()||", "force_norm_sum=sum(||cforce|| over watched contacts)"], "diagnostics": diagnostics},
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
    }
    weak_prompt = "Can you make a PyChrono contact demo where a callback changes friction on two lanes and the no-vis output proves the callback ran?"
    precise_prompt = "Write a PyChrono NSC contact-callback demo with Bullet collision, gravity (0,-10,0), a fixed 8 x 0.2 x 8 floor, two 10 kg boxes starting at (-1,0.205,-1) and (-1,0.205,1) with velocity (5,0,0), base friction 0.6, callback friction 0.8 for z<=0 and 0.3 for z>0, visible boxes, dt=0.001, and no-vis diagnostics for callback counts, contacts, speeds, x positions, and ReportAllContacts force sums."
    prefix = "pychrono_manual_gold_v2_000041"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono NSC callback graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as an NSC contact material callback demo",
            "Translate the two z lanes as high-friction and low-friction sliding tests",
            "Mention AddContactCallback because friction is changed per contact",
            "Mention ReportContactCallback because the result is checked after stepping",
            "Ask for callback counts, contact counts, box speeds, x positions, and force summaries",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono NSC callback graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve NSC contact, Bullet collision, gravity, solver iterations, and box initial states",
            "Use a shared ChContactMaterialNSC with base friction 0.6",
            "Use CastToChContactMaterialCompositeNSC in AddContactCallback",
            "Set static_friction and sliding_friction from contactinfo.vpA.z",
            "Use ReportContactCallback with the current constraint_offset callback signature",
            "Validate contacts, callback counts, speed separation, x positions, and force sums",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want a PyChrono API graph for two sliding boxes where contact friction is assigned by a callback depending on which side of the floor the contact is on.", think(
            "Use ChSystemNSC with Bullet collision and downward gravity",
            "Create one fixed collision floor and two visible sliding boxes",
            "Give both boxes the same shared ChContactMaterialNSC",
            "Register AddContactCallback to alter the composite NSC material per contact",
            "Register ReportContactCallback objects to count and sum contacts for each box",
            "Validate with contact counts and speed/x-position separation",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono object graph for an NSC two-lane friction callback: low lane at z>0 with mu=0.3, high lane at z<=0 with mu=0.8, two boxes moving at 5 m/s, callback counts, contact reports, and a no-vis smoke test.", think(
            "Map the system to ChSystemNSC and Bullet collision",
            "Map the floor and boxes to collision-enabled ChBodyEasyBox bodies",
            "Map material editing to AddContactCallback and ChContactMaterialCompositeNSC",
            "Map contact reporting to ReportContactCallback using the current callback signature",
            "Expose speeds, x_positions, reported_contacts, reported_force_norms, and max_contacts",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with Bullet collision, downward gravity, and an iterative solver",
            "Create a fixed visible floor and two visible sliding boxes on opposite z lanes",
            "Register an AddContactCallback that casts to ChContactMaterialCompositeNSC",
            "Set static and sliding friction from the contact point z coordinate",
            "Register ReportContactCallback reporters with the current constraint_offset signature",
            "Step the system headlessly and track max_contacts plus the last callback counts",
            "Print contacts, callback counts, box speeds, x positions, reported contact counts, and force norms",
            "Keep the exact friction values, box initial states, and timestep" if strength == "precise" else "Choose stable defaults that make the two friction lanes easy to compare",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe useful signal is not just `GetNumContacts()`: the no-vis output also shows which callback branch ran and how the high-friction lane slows more than the low-friction lane.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "My NSC contact reporter crashes in `ReportAllContacts`, and my friction callback does not seem to change sliding behavior. What should I repair?", think(
        "Keep the intended NSC per-contact friction demo",
        "Use the current ReportContactCallback signature with constraint_offset",
        "Downcast the material to ChContactMaterialCompositeNSC inside AddContactCallback",
        "Set both static_friction and sliding_friction for NSC contacts",
        "Ensure boxes already touch the floor so short no-vis runs have contacts",
        "Validate callback counts and box speed separation",
    ) + "\n\nTargeted repair:\n- Define `OnReportContact(..., modA, modB, constraint_offset)` for the current PyChrono callback ABI.\n- In `OnAddContact`, call `CastToChContactMaterialCompositeNSC(material)`.\n- Set both `mat.static_friction` and `mat.sliding_friction`.\n- Put the boxes close enough to the floor that a 0.05 s no-vis run reports contacts.\n- Print callback branch counts, contact counts, speeds, and x positions so the friction-zone behavior is measurable.", metadata))
    return records


def smc_callback_records() -> list[dict]:
    code = (MANUAL_DIR / "contact_callback_smc_curated.py").read_text(encoding="utf-8")
    title = "SMC contact callback friction zones"
    summary = "two sliding boxes use smooth-contact physics; an AddContactCallback rewrites the SMC composite effective friction `mu_eff` from the contact point z coordinate, and a reporter compares contact force totals on the two boxes."
    constants = {"BASE_FRICTION": 0.6, "LOW_MU_EFF_Z_POSITIVE": 0.3, "HIGH_MU_EFF_Z_NONPOSITIVE": 0.8, "BOX_INITIAL_SPEED": 5.0, "STEP": 0.001}
    diagnostics = ["contacts", "max_contacts", "callback_counts", "box_forces", "box_speeds", "reported_contacts", "reported_force_sums", "mu_eff_zones"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/callbackSMC.py",
        "source_group": "mbs_misc",
        "domain": "smc_contact_callbacks",
        "api_tags": ["ChSystemSMC", "ChCollisionSystem", "ChContactMaterialSMC", "ChContactMaterialCompositeSMC", "AddContactCallback", "ReportContactCallback", "ChBodyEasyBox", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 0.5 s no-vis runs passed; SMC callback counts, direct body contact forces, and ReportAllContacts force sums are nonzero."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision_system": "BULLET", "gravity": [0, -10, 0], "solver_iterations": 100},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "floor", "api": "ChBodyEasyBox", "size": [8, 0.2, 8], "fixed": True, "collision": True},
            {"name": "high_box", "api": "ChBodyEasyBox", "size": [0.8, 0.4, 0.2], "mass": 10, "position": [-1, 0.205, -1], "velocity": [5, 0, 0], "lane": "z<=0 high mu_eff"},
            {"name": "low_box", "api": "ChBodyEasyBox", "size": [0.8, 0.4, 0.2], "mass": 10, "position": [-1, 0.205, 1], "velocity": [5, 0, 0], "lane": "z>0 low mu_eff"},
        ],
        "callbacks": [
            {"api": "AddContactCallback", "cast": "CastToChContactMaterialCompositeSMC", "rule": "if contactinfo.vpA.z > 0 set mu_eff=0.3 else mu_eff=0.8"},
            {"api": "ReportContactCallback", "purpose": "sum contact force vectors transformed by plane_coord and compare against GetContactForce"},
        ],
        "validation": {"equations": ["mu_eff(z)=0.3 for z>0 else 0.8", "frc_world=plane_coord*cforce", "force_sum=sum(||frc_world||)"], "diagnostics": diagnostics},
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
    }
    weak_prompt = "Can you build the smooth-contact version of the two-lane friction callback demo and print force checks?"
    precise_prompt = "Write a PyChrono SMC contact-callback demo with Bullet collision, gravity (0,-10,0), two 10 kg visible boxes sliding at 5 m/s on z=-1 and z=+1 lanes, base friction 0.6, callback `mu_eff` values 0.8 for z<=0 and 0.3 for z>0, dt=0.001, and no-vis output with callback counts, body contact forces, speeds, reported contacts, and reported force sums."
    prefix = "pychrono_manual_gold_v2_000042"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono SMC callback graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as the smooth-contact version of the callback friction demo",
            "Translate mu_eff editing as SMC-specific composite material logic",
            "Keep the two boxes on separate z lanes",
            "Mention body contact forces and reported contact force sums",
            "Ask for no-vis evidence that both callback branches and both reporters ran",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono SMC callback graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve ChSystemSMC, Bullet collision, gravity, box mass, and initial speed",
            "Use ChContactMaterialSMC for the shared base material",
            "Use CastToChContactMaterialCompositeSMC in AddContactCallback",
            "Modify mat.mu_eff rather than NSC static/sliding fields",
            "Report both direct GetContactForce and ReportContactCallback force sums",
            "Validate nonzero contacts and speed separation over the short run",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the SMC PyChrono API graph for a contact callback that changes effective friction on two sliding lanes and reports contact forces.", think(
            "Use ChSystemSMC and Bullet collision",
            "Create a collision floor and two visible sliding boxes",
            "Use a shared ChContactMaterialSMC",
            "Register AddContactCallback to assign mu_eff from contact point z",
            "Register ReportContactCallback to accumulate forces for each box",
            "Print body forces, reported force sums, contact counts, and speeds",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a ChSystemSMC two-lane friction callback: z>0 should use `mu_eff=0.3`, z<=0 should use `mu_eff=0.8`, with force reporters for both boxes and a no-vis validation run.", think(
            "Map smooth contact to ChSystemSMC plus ChContactMaterialSMC",
            "Map the two lanes to boxes at z=-1 and z=+1",
            "Map material editing to ChContactMaterialCompositeSMC.mu_eff",
            "Map force reporting to ReportContactCallback and GetContactForce",
            "Expose callback_counts, box_forces, box_speeds, reported_contacts, and reported_force_sums",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC with Bullet collision and downward gravity",
            "Create a fixed visible floor and two visible sliding boxes",
            "Register an AddContactCallback and cast to ChContactMaterialCompositeSMC",
            "Set mat.mu_eff according to contact point z",
            "Use ReportContactCallback with constraint_offset and transform cforce by plane_coord",
            "Track max_contacts and the last callback branch counts during stepping",
            "Print direct body contact forces, speeds, reported contact counts, and force sums",
            "Keep the exact mu_eff values, box initial states, and timestep" if strength == "precise" else "Choose stable defaults that highlight SMC callback behavior",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThis is deliberately separate from the NSC version because the callback writes `mu_eff` on the SMC composite material and the no-vis check includes force totals.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "My SMC contact callback copies the NSC material fields and the force reporter crashes. How should I fix it?", think(
        "Keep the intended SMC two-lane contact example",
        "Use ChSystemSMC and ChContactMaterialSMC consistently",
        "Downcast to ChContactMaterialCompositeSMC in the AddContactCallback",
        "Set mu_eff rather than NSC static/sliding friction fields",
        "Use the current ReportContactCallback signature with constraint_offset",
        "Validate with both GetContactForce and reported force sums",
    ) + "\n\nTargeted repair:\n- In `OnAddContact`, use `CastToChContactMaterialCompositeSMC(material)`.\n- Assign `mat.mu_eff = ...`; do not rely on NSC-only static/sliding fields.\n- Define `OnReportContact(..., modA, modB, constraint_offset)`.\n- Convert `cforce` to world coordinates with `plane_coord * cforce` before summing norms.\n- Print callback counts, direct body forces, reported force sums, and speeds in `--no-vis`.", metadata))
    return records


def custom_collision_records() -> list[dict]:
    code = (MANUAL_DIR / "custom_collision_obstacle_curated.py").read_text(encoding="utf-8")
    title = "custom collision callback for a circular obstacle"
    summary = "a ball moves in a boxed container under SMC contact while a visual cylinder acts as an obstacle through a CustomCollisionCallback that projects the ball and obstacle centers onto the XZ plane and manually inserts contacts."
    constants = {"BALL_RADIUS": 0.5, "OBSTACLE_RADIUS": 2.0, "OBSTACLE_CENTER_XZ": [2.9, 2.9], "BALL_INITIAL_POSITION": [1.0, 0.6, 1.0], "BALL_INITIAL_VELOCITY": [5, 0, 5], "STEP": 0.0001}
    diagnostics = ["ball_pos", "ball_speed", "contacts", "max_contacts", "custom_hits", "min_obstacle_gap", "obstacle"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/custom_contact.py",
        "source_group": "mbs_misc",
        "domain": "custom_collision_callbacks",
        "api_tags": ["ChSystemSMC", "CustomCollisionCallback", "ChCollisionInfo", "ChContactMaterialSMC", "ChCollisionShapeSphere", "ChCollisionShapeBox", "ChVisualShapeCylinder", "ChVisualShapeSphere", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 1.0 s no-vis runs passed; the custom collision callback records many inserted contacts and a negative obstacle gap."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision_system": "BULLET", "gravity": [0, -9.8, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "container", "api": "ChBody", "fixed": True, "collision_shapes": "floor plus four side-wall boxes", "visual": "matching box visuals plus cylinder obstacle"},
            {"name": "ball", "api": "ChBody", "mass": 10, "collision": "ChCollisionShapeSphere radius 0.5", "visual": "blue sphere", "position": [1.0, 0.6, 1.0], "velocity": [5, 0, 5]},
        ],
        "custom_collision": {
            "api": "CustomCollisionCallback",
            "geometry": "horizontal circle obstacle against sphere",
            "equations": ["b_center=(ball.x,0,ball.z)", "gap=||o_center-b_center||-(r_ball+r_obstacle)", "normal=(o_center-b_center)/||o_center-b_center||"],
            "contact_insert": "fill ChCollisionInfo and call AddContact(contact, ball_mat, obstacle_mat)",
        },
        "validation": {"diagnostics": diagnostics, "healthy_signal": "custom_hits > 0 and min_obstacle_gap < 0 during a short no-vis run"},
        "simulation": {"step": 0.0001, "short_validation_duration": 0.05},
    }
    weak_prompt = "Can you make a PyChrono demo where a ball collides with a custom circular obstacle that is handled by a collision callback?"
    precise_prompt = "Write a PyChrono SMC custom-collision demo with a 0.5 m radius ball of mass 10 in a box container, a visual circular obstacle of radius 2.0 centered at xz=(2.9,2.9), ball start (1.0,0.6,1.0), velocity (5,0,5), restitution 0.9 contact materials, a CustomCollisionCallback that computes horizontal sphere-circle penetration and inserts ChCollisionInfo contacts, dt=0.0001, visible walls/ball/obstacle, and no-vis diagnostics for custom_hits and min_obstacle_gap."
    prefix = "pychrono_manual_gold_v2_000043"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono custom-collision graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a manually inserted collision example",
            "Translate the cylinder as visual obstacle geometry backed by CustomCollisionCallback",
            "Mention the horizontal XZ projection used for the circle-sphere test",
            "Mention ChCollisionInfo and AddContact because contacts are inserted manually",
            "Ask for custom_hits and min_obstacle_gap in no-vis mode",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono custom-collision graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve the SMC system, ball radius, obstacle radius, obstacle center, and initial velocity",
            "Create a collision-enabled container with physical wall shapes",
            "Use a sphere collision shape for the ball",
            "Register CustomCollisionCallback and compute gap in the horizontal plane",
            "Populate ChCollisionInfo with contact normal, points, models, and distance",
            "Validate custom_hits, min_obstacle_gap, contacts, and ball speed",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the API graph for a PyChrono custom collision callback: a ball should bounce inside a box and also collide with a circular obstacle I define myself.", think(
            "Use ChSystemSMC with Bullet collision",
            "Create a fixed container body with box collision shapes and matching visuals",
            "Create a dynamic sphere body with a collision sphere and visible sphere",
            "Represent the obstacle as custom geometry plus a cylinder visual",
            "Register CustomCollisionCallback to insert contacts",
            "Validate with custom_hits and minimum obstacle gap",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono object graph for a ChSystemSMC ball-in-box simulation with a custom circular obstacle: include the ChCollisionInfo fields, contact materials, XZ-plane gap formula, and no-vis hit/gap diagnostics.", think(
            "Map the container to one fixed ChBody with five box collision shapes",
            "Map the ball to ChBody plus ChCollisionShapeSphere",
            "Map the obstacle to a helper object with radius, center, and cylinder visual",
            "Map collision logic to CustomCollisionCallback.OnCustomCollision",
            "Expose custom_hits, min_obstacle_gap, contact count, max contacts, and ball state",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC with gravity and Bullet collision",
            "Create a fixed container body with collision box shapes and matching visible walls",
            "Create a moving sphere body with mass, inertia, collision sphere, and visible sphere",
            "Create a visual cylinder for the circular obstacle",
            "Implement CustomCollisionCallback by projecting ball and obstacle centers onto the XZ plane",
            "When gap < 0, fill ChCollisionInfo and call AddContact with ball and obstacle materials",
            "Print ball state, contact counts, custom_hits, min_obstacle_gap, and obstacle parameters",
            "Keep exact radii, start state, obstacle center, contact materials, and timestep" if strength == "precise" else "Choose stable defaults that make the callback contact happen quickly",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe cylinder is not a normal collision primitive here; the contact exists because the custom callback inserts `ChCollisionInfo` objects during collision detection.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "My circular obstacle is visible, but the ball passes through it because I only added a cylinder visual. What should I repair?", think(
        "Keep the intended custom obstacle, not a standard cylinder collision shortcut",
        "Add or keep the obstacle visualization separately from collision detection",
        "Implement CustomCollisionCallback for the sphere-circle contact test",
        "Compute penetration gap in the horizontal plane",
        "Populate ChCollisionInfo and insert the contact into the contact container",
        "Validate with custom_hits and min_obstacle_gap",
    ) + "\n\nTargeted repair:\n- A `ChVisualShapeCylinder` only renders the obstacle; it does not create this custom collision law.\n- Register a `CustomCollisionCallback` with `system.RegisterCustomCollisionCallback(...)`.\n- In `OnCustomCollision`, compute `gap = ||o_center - b_center|| - (r_obstacle + r_ball)` in the XZ plane.\n- If `gap < 0`, fill `ChCollisionInfo` with models, normal, contact points, and distance.\n- Call `system.GetContactContainer().AddContact(contact, ball_mat, obstacle_mat)`.\n- Print `custom_hits` and `min_obstacle_gap` in no-vis mode so the repair is testable.", metadata))
    return records


def trimesh_collision_records() -> list[dict]:
    code = (MANUAL_DIR / "trimesh_collision_curated.py").read_text(encoding="utf-8")
    title = "automatic and manual triangle-mesh collision bodies"
    summary = "one falling mesh body is created with ChBodyEasyMesh, while a second is built manually as ChBodyAuxRef with explicit mass, inertia, COM-to-reference offset, visual triangle mesh, and collision triangle mesh."
    constants = {"MESH_FILE": "models/bulldozer/shoe_view.obj", "EASY_DENSITY": 7000.0, "AUX_MASS": 16.0, "AUX_COM_OFFSET": [0.12, 0, 0], "STEP": 0.002}
    diagnostics = ["easy_pos", "aux_pos", "aux_ref_com_offset", "masses", "speeds", "contacts", "max_contacts", "min_y", "mesh"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/collision_trimesh.py",
        "source_group": "mbs_misc",
        "domain": "triangle_mesh_collision",
        "api_tags": ["ChSystemNSC", "ChBodyEasyMesh", "ChBodyAuxRef", "ChTriangleMeshConnected", "ChVisualShapeTriangleMesh", "ChCollisionShapeTriangleMesh", "ChContactMaterialNSC", "ChBodyEasyBox", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 0.4 s no-vis runs passed; the longer run reports mesh-floor contact activity and stable AuxRef COM offset diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision_system": "BULLET", "gravity": [0, -9.81, 0], "collision_envelope": 0.001, "collision_margin": 0.001},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "floor", "api": "ChBodyEasyBox", "size": [3, 0.2, 3], "fixed": True, "collision": True},
            {"name": "easy_mesh", "api": "ChBodyEasyMesh", "mesh": "models/bulldozer/shoe_view.obj", "density": 7000, "automatic_mass_inertia": True, "collision": True, "visual": True, "position": [0.55, 0.55, 0]},
            {"name": "aux_mesh", "api": "ChBodyAuxRef", "mass": 16, "inertia_xx": [0.270, 0.400, 0.427], "inertia_xy": [0.057, 0.037, -0.062], "COM_to_ref": [0.12, 0, 0], "ref_position": [-0.25, 0.55, 0], "visual": "ChVisualShapeTriangleMesh", "collision": "ChCollisionShapeTriangleMesh"},
        ],
        "mesh_loading": {"api": "ChTriangleMeshConnected.LoadWavefrontMesh", "post_load_transform": "mesh.Transform((0.01,0,0), identity matrix)", "data_file": "chrono.GetChronoDataFile(MESH_FILE)"},
        "validation": {"equations": ["aux COM = ref + R*COM_to_ref", "max_contacts=max(system.GetNumContacts())", "min_y tracks falling mesh bodies"], "diagnostics": diagnostics},
        "simulation": {"step": 0.002, "short_validation_duration": 0.05, "contact_validation_duration": 0.4},
    }
    weak_prompt = "Can you make a PyChrono demo that compares the easy way and the manual AuxRef way to create a collision body from an OBJ mesh?"
    precise_prompt = "Write a PyChrono triangle-mesh collision demo using `models/bulldozer/shoe_view.obj`: create one ChBodyEasyMesh with density 7000 at (0.55,0.55,0), create one manual ChBodyAuxRef with mass 16, inertia XX (0.270,0.400,0.427), inertia XY (0.057,0.037,-0.062), COM-to-ref offset (0.12,0,0), ref position (-0.25,0.55,0), add both ChVisualShapeTriangleMesh and ChCollisionShapeTriangleMesh, include a fixed floor, use NSC Bullet collision, dt=0.002, and no-vis diagnostics for masses, speeds, contacts, max_contacts, min_y, and the AuxRef offset."
    prefix = "pychrono_manual_gold_v2_000044"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono triangle-mesh collision graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a comparison of automatic and manual mesh rigid bodies",
            "Translate ChBodyEasyMesh as the convenience path with automatic mass and inertia",
            "Translate ChBodyAuxRef as the manual path with explicit COM offset",
            "Mention both visual and collision triangle mesh shapes",
            "Ask for no-vis mass, contact, min_y, and AuxRef offset diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono triangle-mesh collision graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve the mesh file, NSC/Bullet settings, envelope, margin, floor, and timestep",
            "Use ChBodyEasyMesh for the automatic body",
            "Use ChBodyAuxRef plus explicit mass, inertia, and FrameCOMToRef for the manual body",
            "Load the OBJ into ChTriangleMeshConnected for both visual and collision shapes",
            "Use SetFrameRefToAbs for the aux reference frame to keep the COM offset meaningful",
            "Validate masses, speeds, max_contacts, min_y, mesh name, and aux_ref_com_offset",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for falling OBJ mesh bodies: one quick `ChBodyEasyMesh` version and one manually built AuxRef mesh body with explicit inertia.", think(
            "Use ChSystemNSC with Bullet collision and gravity",
            "Create a fixed floor with a box collision shape",
            "Create one ChBodyEasyMesh from the OBJ file",
            "Create one ChBodyAuxRef with explicit mass, inertia, and COM-to-ref offset",
            "Load ChTriangleMeshConnected and attach visual and collision triangle mesh shapes",
            "Validate with contact counts, min_y, mass values, and aux offset",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a PyChrono mesh collision comparison using `shoe_view.obj`, with ChBodyEasyMesh on one side and manual ChBodyAuxRef plus ChTriangleMeshConnected visual/collision meshes on the other.", think(
            "Map global settings to ChSystemNSC, Bullet collision, envelope, and margin",
            "Map the automatic body to ChBodyEasyMesh with density and collision enabled",
            "Map the manual body to ChBodyAuxRef with FrameCOMToRef and FrameRefToAbs",
            "Map mesh loading to ChTriangleMeshConnected for visual and collision shapes",
            "Expose mass, speed, position, max contact, min_y, and mesh file diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with Bullet collision, gravity, and small collision envelope/margin",
            "Create a fixed visible floor with collision enabled",
            "Create the first falling body with ChBodyEasyMesh from the OBJ file",
            "Create the second falling body as ChBodyAuxRef with explicit inertia and COM-to-reference offset",
            "Load ChTriangleMeshConnected for visual and collision shapes on the manual body",
            "Use SetFrameRefToAbs for the manual body so the reference frame and COM offset are explicit",
            "Run no-vis and print positions, masses, speeds, contacts, max_contacts, min_y, mesh name, and aux offset",
            "Keep the exact mesh file, inertia values, COM offset, and timestep" if strength == "precise" else "Choose stable defaults that make the easy/manual mesh-body comparison clear",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe demo keeps both the convenience API and the manual AuxRef path because they teach different parts of PyChrono mesh-body construction.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "My OBJ mesh body is visible, but it either has no collision or its AuxRef COM offset is confusing. What should I fix?", think(
        "Keep the intended OBJ rigid-body collision demo",
        "Decide whether the body should use ChBodyEasyMesh or manual ChBodyAuxRef",
        "For the easy path, enable visualization and collision in ChBodyEasyMesh",
        "For the manual path, load ChTriangleMeshConnected for both visual and collision shapes",
        "Set FrameCOMToRef before placing the AuxRef reference frame",
        "Validate with max_contacts, min_y, mass values, and aux_ref_com_offset",
    ) + "\n\nTargeted repair:\n- If you use `ChBodyEasyMesh`, pass `visualize=True` and `collide=True` and provide the contact material.\n- If you use `ChBodyAuxRef`, attach a `ChVisualShapeTriangleMesh` and also add a `ChCollisionShapeTriangleMesh`; visualization alone is not collision.\n- Call `SetFrameCOMToRef(ChFramed(offset, QUNIT))` before `SetFrameRefToAbs(...)` so the reference frame and COM relationship is explicit.\n- Enable collision on the manual body.\n- In no-vis mode, print `max_contacts`, `min_y`, masses, speeds, and the configured COM offset.", metadata))
    return records


def main() -> int:
    groups = [
        ("contact_callback_nsc_records.jsonl", nsc_callback_records()),
        ("contact_callback_smc_records.jsonl", smc_callback_records()),
        ("custom_collision_obstacle_records.jsonl", custom_collision_records()),
        ("trimesh_collision_records.jsonl", trimesh_collision_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)

    existing: list[dict] = []
    new_sources = {r["metadata"]["source_file"] for r in new_records}
    if BATCH_PATH.exists():
        for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"]["source_file"] not in new_sources:
                existing.append(item)
    write_jsonl(BATCH_PATH, existing + new_records)
    print(f"wrote {len(new_records)} new records, {len(existing) + len(new_records)} batch 002 records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
