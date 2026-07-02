#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_007_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
    if "RECORD_VARIANT =" in code:
        return code
    return re.sub(r"(import pychrono(?:\.core)? as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def code_answer(code_file: str, variant: str) -> str:
    code = (MANUAL_DIR / code_file).read_text(encoding="utf-8")
    return f"```python\n{variant_code(code, variant)}```"


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {"id": f"{prefix}_{idx:02d}_{family}_{strength}", "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}], "metadata": meta}


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in rows:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def append_to_batch(new_records: list[dict]) -> None:
    new_sources = {row["metadata"]["source_file"] for row in new_records}
    existing: list[dict] = []
    if BATCH_PATH.exists():
        for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"]["source_file"] not in new_sources:
                existing.append(item)
    write_jsonl(BATCH_PATH, existing + new_records)


def tiny_force_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000133"
    diagnostics = ["x", "vx", "exact_x", "exact_vx", "x_error", "vx_error", "max_x_error", "max_vx_error", "force_x", "mass", "acceleration", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mass_point_force.py",
        "source_group": "ports",
        "domain": "tiny_constant_force_mass_point",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChForce", "ChFunctionConst", "ChBodyEasyBox"],
        "constants": {"FORCE_X": 0.001, "MASS": 10.0, "X0": -0.8, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "tiny constant force mass point",
        "mechanism_summary": "A 10 kg visible sphere moves in zero gravity under a 0.001 N x force, checked against x=x0+0.5*(F/m)*t^2 and vx=(F/m)*t.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with exact constant-acceleration diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "mass", "api": "ChBodyEasySphere", "mass": 10, "initial_position": [-0.8, 0, 0], "visual": "blue sphere"}, {"name": "axis", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray x rail"}], "loads": [{"api": "ChForce", "body": "mass", "F_x": 0.001}], "validation": {"equations": ["a=F/m", "x=x0+0.5*a*t^2", "vx=a*t"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a tiny-force PyChrono mass-point demo and print a no-vis check against the exact constant-acceleration solution?"
    precise_prompt = "Write a PyChrono zero-gravity demo with a visible 10 kg sphere initially at x=-0.8, a constant ChForce of +0.001 N in x, a fixed gray x-axis rail, dt=0.001, and no-vis diagnostics for x, vx, exact_x=x0+0.5*(F/m)*t^2, exact_vx=(F/m)*t, x/vx errors, max errors, force, mass, acceleration, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this constant-force graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a free mass under constant force", "Use ChForce and ChFunctionConst for the load", "Keep zero gravity and a visible rail", "Use a=F/m for exact validation", "Ask for x, vx, and error diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this constant-force graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve mass 10 kg, force 0.001 N, x0=-0.8, and dt=0.001", "Map the sphere to ChBodyEasySphere", "Map the force to ChForce.SetF_x(ChFunctionConst)", "Use exact_x and exact_vx as no-vis checks", "Require max error and object-count diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a free mass point under a tiny constant force.", think("Use ChSystemNSC with zero gravity", "Use ChBodyEasySphere for the mass", "Use ChForce for the horizontal load", "Use a fixed rail only as a visual reference", "Validate with constant acceleration formulas") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 10 kg mass at x=-0.8 under Fx=0.001 N in zero gravity.", think("Map force and mass to a=F/m", "Map x0 to the body initial position", "Map the rail to a fixed ChBodyEasyBox", "Map no-vis checks to x0+0.5*a*t^2 and a*t", "Map diagnostics to max position and velocity errors") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Create a visible 10 kg sphere at x=-0.8", "Attach a ChForce with constant x load 0.001 N", "Add a fixed rail visual", "Advance the physical system with the same step in no-vis and visual modes", "Compute a=F/m, exact_x, and exact_vx", "Print current state, errors, max errors, force, mass, acceleration, and counts") + "\n\n" + code_answer("tiny_force_mass_point_curated.py", "weak") + "\n\nThe exact-solution diagnostics make this a clean baseline for force-to-acceleration behavior.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact force, mass, initial x, and step constants", "Use a real Chrono force instead of prescribing the body state", "Keep the rail fixed and visual-only", "Calculate exact state from constant acceleration", "Track maximum x and vx errors during the run", "Print all requested diagnostics in one no-vis line", "Keep argparse with --no-vis, --duration, and --step") + "\n\n" + code_answer("tiny_force_mass_point_curated.py", "precise") + "\n\nThis is deliberately simple but still physical: Chrono integrates the force, and the analytic solution checks the result.", metadata),
        record(prefix, 7, "repair", "mixed", "My mass-point force demo manually sets x(t) every frame instead of applying a force. What should I repair?", think("Keep the mechanism as a free forced mass", "Apply the load with ChForce", "Let Chrono integrate position and velocity", "Keep the analytic formula only for validation", "Print x_error and vx_error in no-vis") + "\n\nTargeted repair:\n- Add `ChForce` to the mass and set `F_x` with `ChFunctionConst(0.001)`.\n- Do not overwrite `SetPos()` every step in the physical simulation.\n- Keep `x=x0+0.5*(F/m)*t^2` and `vx=(F/m)*t` as diagnostics only.\n- Add `--no-vis` output for position, velocity, and max errors.", metadata),
    ]


def cradle_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000134"
    diagnostics = ["contacts", "max_contacts", "rows", "spheres", "first_vx", "projectile_vx", "row_ke", "restitution_values"]
    metadata = {
        "source_file": "pychrono_demos/ports/newtons_cradle_restitution.py",
        "source_group": "ports",
        "domain": "newton_cradle_restitution_rows",
        "api_tags": ["ChSystemNSC", "ChContactMaterialNSC", "ChBodyEasySphere", "ChBodyEasyBox", "SetCollisionSystemType", "SetRestitution"],
        "constants": {"RADIUS": 0.14, "SPACING": 0.287, "PROJECTILE_OFFSET": 0.26, "PROJECTILE_SPEED": -1.55, "RESTITUTION": [1.0, 0.95, 0.8, 0.1], "STEP": 0.00075},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "Newton cradle restitution comparison rows",
        "mechanism_summary": "Four rows of five contact-enabled spheres compare restitution values by launching the rightmost sphere into a short Newton-cradle row.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with contact count and per-row velocity/energy diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "collision": "BULLET", "solver": "PSOR"}, "rows": [{"label": "e100", "restitution": 1.0}, {"label": "e095", "restitution": 0.95}, {"label": "e080", "restitution": 0.8}, {"label": "e010", "restitution": 0.1}], "bodies": [{"api": "ChBodyEasySphere", "count_per_row": 5, "radius": 0.14, "collision": True}, {"api": "ChBodyEasyBox", "role": "fixed row support"}], "validation": {"equations": ["KE_row=sum(0.5*m*|v|^2)", "outgoing velocity depends on restitution"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono Newton-cradle comparison with several restitution values and a no-vis contact/velocity report?"
    precise_prompt = "Write a PyChrono Newton-cradle restitution demo with four rows of five contact-enabled spheres, radius 0.14, spacing 2.05*radius, restitution values 1.00, 0.95, 0.80, and 0.10, zero gravity, Bullet collision, PSOR solver with 80 iterations, a rightmost projectile initialized 0.26 m beyond its row and moving at -1.55 m/s, fixed support bars, dt=0.00075, and no-vis diagnostics for current/max contacts, row count, sphere count, first-sphere velocity, projectile velocity, per-row kinetic energy, and restitution values."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this cradle graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a restitution comparison using contact spheres", "Map each row to ChContactMaterialNSC with different restitution", "Use Bullet collision and PSOR solver settings", "Launch the rightmost sphere into each row", "Ask for contact count, velocities, and row kinetic energy") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this cradle graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve radius, spacing, restitution list, projectile offset, and speed", "Create five collision spheres per row", "Use frictionless contact materials with row-specific restitution", "Track current and maximum contacts", "Report first-sphere velocity, projectile velocity, and kinetic energy per row") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a Newton-cradle restitution comparison.", think("Use ChSystemNSC with zero gravity", "Use ChContactMaterialNSC for restitution", "Use ChBodyEasySphere with collision enabled", "Use Bullet collision and PSOR solver iterations", "Report contact counts and per-row velocities") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for four Newton-cradle rows with restitution 1, 0.95, 0.8, and 0.1.", think("Map each restitution value to its own contact material", "Map each row to five spheres at 2.05R spacing", "Map the projectile to the last sphere with initial vx=-1.55", "Map supports to fixed visual boxes", "Map validation to contact count, velocities, and row kinetic energy") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Enable Bullet collision and configure PSOR iterations", "Create four rows with separate restitution materials", "Create five collision spheres per row and launch the rightmost one", "Add visible support bars", "Step with dt=0.00075", "Print contacts, max contacts, row velocities, kinetic energy, and restitution values") + "\n\n" + code_answer("newton_cradle_restitution_rows_curated.py", "weak") + "\n\nThe rows share the same geometry and launch speed, so the restitution setting is the controlled variable.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact radius, spacing, restitution list, projectile offset, speed, solver, and timestep", "Give every row its own ChContactMaterialNSC", "Enable collision for all spheres", "Initialize the rightmost sphere as the projectile", "Compute row kinetic energy from current velocities", "Track max contacts during the run", "Print compact per-row reports") + "\n\n" + code_answer("newton_cradle_restitution_rows_curated.py", "precise") + "\n\nThis version is validation-friendly because the contact event happens within the short no-vis run.", metadata),
        record(prefix, 7, "repair", "mixed", "My cradle comparison has different colored spheres, but all rows use the same contact material and I never print contact counts. What should I repair?", think("Keep the intended comparison as restitution rows", "Create a separate ChContactMaterialNSC per restitution value", "Enable collision on every sphere", "Configure the collision system and solver", "Validate contacts, projectile velocity, outgoing velocity, and row kinetic energy") + "\n\nTargeted repair:\n- Make one `ChContactMaterialNSC` per row and set its restitution explicitly.\n- Enable collision on the spheres and use Bullet collision for robust contacts.\n- Keep the launch geometry and speed identical across rows.\n- Add `--no-vis` diagnostics for `contacts`, `max_contacts`, row velocities, and per-row kinetic energy.", metadata),
    ]


def rolling_contact_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000135"
    diagnostics = ["pos", "vel", "omega", "contacts", "max_contacts", "min_height", "slip_proxy", "max_abs_slip_proxy", "radius", "width", "friction", "rolling_friction", "bodies"]
    metadata = {
        "source_file": "pychrono_demos/ports/rolling_coin_penalty.py",
        "source_group": "ports",
        "domain": "thin_rolling_coin_contact",
        "api_tags": ["ChSystemNSC", "ChContactMaterialNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "SetRollingFriction", "SetSpinningFriction", "SetCollisionSystemType"],
        "constants": {"PHI0": "5*pi/180", "RADIUS": 0.01, "WIDTH": 0.001, "MASS": 1.0, "OMEGA0": 40.0, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "thin rolling coin with frictional contact",
        "mechanism_summary": "A thin tilted coin uses NSC contact with friction, rolling friction, and spinning friction on a ground plane, with slip and contact diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with contact count, height, angular velocity, and slip-proxy diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, -9.81], "collision": "BULLET"}, "material": {"api": "ChContactMaterialNSC", "friction": 0.8, "rolling_friction": 0.2, "spinning_friction": 0.02, "restitution": 0.01}, "bodies": [{"name": "ground", "api": "ChBodyEasyBox", "collision": True}, {"name": "coin", "api": "ChBodyEasyCylinder", "axis": "x", "radius": 0.01, "width": 0.001, "mass": 1.0, "tilt": "5 deg", "omega_x": 40.0, "visual": "blue coin with orange spokes"}], "validation": {"equations": ["slip_proxy=v_y+omega_x*R*cos(phi0)", "min_height=min(z)", "max_contacts=max(system.GetNumContacts())"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono contact demo of a very thin tilted coin rolling on a plane, with friction and headless slip/contact diagnostics?"
    precise_prompt = "Write a PyChrono thin rolling-coin contact demo with gravity (0,0,-9.81), Bullet collision, NSC contact material friction 0.8, rolling friction 0.2, spinning friction 0.02, restitution 0.01, a fixed 0.30 by 0.30 ground plane, a collision-enabled ChBodyEasyCylinder coin along x with radius 0.01, width 0.001, mass 1 kg, tilt phi0=5*pi/180, initial omega_x=40 rad/s, initial vy=-omega_x*R*cos(phi0), orange spoke visuals, dt=0.0001, and no-vis diagnostics for position, velocity, angular velocity, contacts, max contacts, min height, slip proxy, max slip proxy, radius, width, friction values, and body count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this rolling-contact graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a thin coin with physical contact", "Map material settings to ChContactMaterialNSC", "Use a collision-enabled cylinder and ground plane", "Initialize rolling velocity from omega_x*R*cos(phi0)", "Ask for contacts, min height, and slip proxy") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this rolling-contact graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve tilt, radius, width, mass, omega, gravity, and contact coefficients", "Enable Bullet collision", "Use ChBodyEasyCylinder along the x axis", "Add spoke visuals to show spin", "Validate contacts and slip_proxy=v_y+omega_x*R*cos(phi0)") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a tilted rolling coin with frictional contact.", think("Use ChSystemNSC with z gravity", "Use ChContactMaterialNSC with friction and rolling friction", "Use ChBodyEasyBox for ground", "Use ChBodyEasyCylinder for the thin coin", "Report contact count, height, omega, and slip proxy") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 1 mm wide, 1 cm radius coin tilted 5 degrees and rolling with omega_x=40 on a frictional plane.", think("Map the coin to a collision-enabled x-axis cylinder", "Map contact properties to ChContactMaterialNSC", "Map initial velocity to -omega_x*R*cos(phi0)", "Map visual spin to orange spokes", "Map verification to max contacts, min height, and slip proxy") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity in -z and Bullet collision", "Create an NSC material with friction, rolling friction, and spinning friction", "Create a fixed collision ground plane", "Create a thin collision cylinder coin tilted by phi0", "Set initial angular and translational velocity from rolling kinematics", "Add visible spokes to expose spin", "Print contact count, min height, slip proxy, angular velocity, and constants") + "\n\n" + code_answer("rolling_coin_contact_curated.py", "weak") + "\n\nThe `slip_proxy` is a compact no-vis check for whether the initial rolling relation is being preserved or damped by contact.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact contact coefficients, coin geometry, mass, tilt, omega, and step", "Enable collision on ground and coin", "Initialize pose at R*sin(phi0), 0, R*cos(phi0)+clearance", "Use initial vy=-omega_x*R*cos(phi0)", "Track system.GetNumContacts during the run", "Track min coin height and max slip proxy", "Print all requested contact and kinematic diagnostics") + "\n\n" + code_answer("rolling_coin_contact_curated.py", "precise") + "\n\nThis is the contact counterpart to an ideal rolling path: Chrono contact determines how the thin coin settles and dissipates.", metadata),
        record(prefix, 7, "repair", "mixed", "My rolling-coin contact example has a pretty cylinder but no collision material or contact diagnostics. What should I repair?", think("Keep the intended model as a thin coin on a frictional plane", "Enable collision on both the coin and ground", "Use ChContactMaterialNSC with friction coefficients", "Initialize rolling-compatible velocity and omega", "Report contacts, min_height, and slip_proxy in no-vis") + "\n\nTargeted repair:\n- Use a collision-enabled `ChBodyEasyCylinder` for the coin and `ChBodyEasyBox` for the ground.\n- Give both bodies a `ChContactMaterialNSC` with friction, rolling friction, and restitution set.\n- Set initial `omega_x` and `v_y` from the rolling relation.\n- Add `--no-vis` diagnostics for `contacts`, `max_contacts`, `min_height`, and `slip_proxy`.", metadata),
    ]


def constrained_spring_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000136"
    diagnostics = ["x", "vx", "displacement", "static_ref", "spring_length", "spring_velocity", "spring_force", "analytic_force", "force_delta", "max_force_delta", "yz_drift", "max_yz_drift", "load", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/spring_with_constraints.py",
        "source_group": "ports",
        "domain": "constrained_tsda_slider",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce"],
        "constants": {"LENGTH": 1.0, "MASS": 1.0, "STIFFNESS": 1000.0, "DAMPING": 80.0, "FORCE": 10.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "constrained TSDA slider",
        "mechanism_summary": "A 1 kg visible sphere is constrained to x motion by ChLinkLockPrismatic, pulled by a 10 N x load, and resisted by a coil-rendered ChLinkTSDA spring-damper.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with displacement, static reference, force residual, and lateral drift diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "mass", "api": "ChBodyEasySphere", "mass": 1, "initial_position": [1, 0, 0], "visual": "orange sphere"}, {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray rail"}], "links": [{"api": "ChLinkLockPrismatic", "axis": "x"}, {"api": "ChLinkTSDA", "rest_length": 1.0, "k": 1000, "c": 80, "visual": "coil"}], "loads": [{"api": "ChForce", "F_x": 10}], "validation": {"equations": ["static_ref=F/k", "F_s=-k(L-L0)-c*dL/dt", "yz_drift=sqrt(y^2+z^2)"], "diagnostics": diagnostics}}
    weak_prompt = "Can you build a constrained PyChrono spring slider: one mass moves only along x, with a visible coil spring and a constant pull?"
    precise_prompt = "Write a PyChrono constrained spring slider with zero gravity, a 1 kg visible sphere initially at (1,0,0), a ChLinkLockPrismatic guide along x, a ChLinkTSDA from mass to ground with rest length 1.0, k=1000 N/m, c=80 Ns/m, a ChVisualShapeSpring coil, a +10 N x ChForce load, anchor and rail visuals, dt=0.001, and no-vis diagnostics for x, vx, displacement, static_ref=F/k, spring length, spring velocity, spring force, analytic force, force_delta, max_force_delta, yz drift, max yz drift, load, k, c, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this constrained-spring graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as an x-guided spring slider", "Use ChLinkLockPrismatic for the x constraint", "Use ChLinkTSDA for the physical spring-damper", "Render the spring as a coil", "Ask for static_ref, force_delta, and yz drift") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this constrained-spring graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve mass 1, length 1, k=1000, c=80, force=10, and dt=0.001", "Map the guide to ChLinkLockPrismatic", "Map the load to ChForce", "Map spring visualization to ChVisualShapeSpring", "Validate F/k, spring force residual, and yz drift") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a spring-damper slider constrained to the x axis.", think("Use ChSystemNSC with zero gravity", "Use a visible sphere for the mass", "Use ChLinkLockPrismatic to constrain y and z", "Use ChLinkTSDA with coil visual for the spring", "Use ChForce and report static reference and force residual") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a mass at x=1, a prismatic x guide, a TSDA with L0=1 k=1000 c=80, and Fx=10.", think("Map the mass to ChBodyEasySphere", "Map the guide frame to Q_ROTATE_Z_TO_X", "Map TSDA coefficients to rest length, stiffness, and damping setters", "Map the load to ChForce.SetF_x", "Map validation to displacement, static_ref, yz_drift, and force_delta") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Create fixed ground, a visible 1 kg sphere, anchor marker, and rail", "Initialize ChLinkLockPrismatic so motion is along x", "Connect mass to ground with ChLinkTSDA", "Attach ChVisualShapeSpring to the TSDA", "Apply +10 N in x with ChForce", "Print displacement, static_ref, spring force residual, yz drift, and counts") + "\n\n" + code_answer("constrained_tsda_slider_curated.py", "weak") + "\n\nThe prismatic joint and TSDA are both active: the slider constrains lateral motion while the spring provides the restoring force.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact mass, rest length, stiffness, damping, force, and timestep", "Initialize the prismatic frame for x-axis sliding", "Use a real ChForce rather than prescribed displacement", "Compute static_ref=F/k", "Compute analytic spring force from length and velocity", "Measure yz_drift to verify the constraint", "Print all requested diagnostics in no-vis mode") + "\n\n" + code_answer("constrained_tsda_slider_curated.py", "precise") + "\n\nThis code is a constrained oscillator baseline with a visible, physical coil spring.", metadata),
        record(prefix, 7, "repair", "mixed", "My constrained spring example lets the mass drift in y and z and draws the spring as a plain line. What should I repair?", think("Keep the intended model as an x-axis spring slider", "Add ChLinkLockPrismatic to constrain lateral motion", "Use ChLinkTSDA for the spring-damper", "Attach ChVisualShapeSpring for coil rendering", "Validate yz_drift and force_delta") + "\n\nTargeted repair:\n- Add `ChLinkLockPrismatic` between the mass and fixed ground with the joint axis along x.\n- Use `ChLinkTSDA` for the spring and set rest length, stiffness, and damping.\n- Attach `ChVisualShapeSpring` to the TSDA; do not draw the spring as a rod.\n- Add `--no-vis` diagnostics for `yz_drift`, `static_ref`, `spring_force`, `analytic_force`, and `force_delta`.", metadata),
    ]


def main() -> int:
    groups = [
        ("tiny_force_mass_point_records.jsonl", tiny_force_records()),
        ("newton_cradle_restitution_rows_records.jsonl", cradle_records()),
        ("rolling_coin_contact_records.jsonl", rolling_contact_records()),
        ("constrained_tsda_slider_records.jsonl", constrained_spring_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)
    append_to_batch(new_records)
    print(f"wrote {len(new_records)} new records, batch now updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
