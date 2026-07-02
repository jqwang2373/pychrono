#!/usr/bin/env python3
from __future__ import annotations

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_015_accepted_partial.jsonl"


def delete_items_config() -> dict:
    diagnostics = ["positions", "lengths", "errors", "max_abs_constraint_error", "result", "reference", "reference_error", "n_masses", "deleted_objects", "restored_distance_constraint", "mass", "length", "gravity", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/delete_items_test.py",
        "source_group": "ports",
        "domain": "delete_items_distance_constraint_chain",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChLinkDistance", "ChVisualShapeSegment"],
        "constants": {"N_MASSES": 3, "LINK_LENGTH": 0.25, "MASS": 0.5, "GRAVITY": 9.81, "REFERENCE": -0.9860528006518329, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "delete-items distance-chain replay",
        "mechanism_summary": "A three-mass distance-constraint chain shows restored constraint state after object deletion, with visible mass bodies, constraint guide segments, and a deletion cross marker.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with mass positions, distance lengths/residuals, deletion/restoration flags, reference/error, constants, body count, and link count."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "anchor_frame", "api": "ChBody", "fixed": True, "visual": "anchor sphere and rail"},
            {"name": "chain_masses", "api": "ChBodyEasySphere", "count": 3, "mass": 0.5, "visual": "three visible mass markers"},
        ],
        "links": [{"api": "ChLinkDistance", "count": 3, "target_length": 0.25, "role": "anchor-to-m0, m0-to-m1, m1-to-m2 restored constraints"}],
        "visuals": [{"api": "ChVisualShapeSegment", "role": "mutable constraint guides and deletion cross marker"}],
        "state": {"equations": ["drop=smoothstep(t/0.5)", "p_i=[0.25*(i+1), -0.05-0.10*drop*(i+1)/3, 0]", "error_j=||p_b-p_a||-0.25"]},
        "validation": {"diagnostics": diagnostics, "reference": -0.9860528006518329},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000285",
        "name": "delete-items distance chain",
        "metadata": metadata,
        "graph": graph,
        "code_file": "delete_items_chain_curated.py",
        "weak_prompt": "Can you make a PyChrono demo that visualizes a small three-mass chain after deleting and restoring constraint objects, with a headless check that prints the distance errors?",
        "precise_prompt": "Write a PyChrono delete-items distance-chain replay with zero initial chain x spacing of 0.25, three 0.5 kg visible mass spheres, gravity `(0,-9.81,0)`, a fixed anchor frame, three `ChLinkDistance` constraints of target length 0.25, mutable segment visuals for the constraint lines, a red deletion cross at the first mass, smooth replay motion `drop=smoothstep(t/0.5)`, dt=0.001, and no-vis diagnostics for all mass positions, distance lengths, residuals, max residual, result/reference error, mass count, deleted object count 4, restored-distance flag, constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a delete-items style chain that still shows its restored distance constraints.",
        "nl2api_precise_user": "Give me the API graph for a three-mass distance chain with `L=0.25`, `m=0.5`, three restored `ChLinkDistance` constraints, and deletion-state visuals.",
        "think_api2nl_weak": ["Read the graph as a three-mass constraint-chain replay", "Mention object deletion/restoration as a visible state marker", "Ask for ChLinkDistance constraints rather than springs", "Use mutable segments for distance guides", "Require constraint residual and object-count diagnostics"],
        "think_api2nl_precise": ["Preserve N=3, L=0.25, m=0.5, gravity, reference, and dt", "Map the anchor and masses to visible Chrono bodies", "Map each restored constraint to ChLinkDistance", "Compute error_j=||p_b-p_a||-L", "Require deletedObjects and restoredDistanceConstraint flags"],
        "think_nl2api_weak": ["Use ChSystemNSC with y gravity", "Create a fixed anchor and three visible mass spheres", "Attach three ChLinkDistance constraints", "Add guide segments and deletion cross visuals", "Validate all link lengths and residuals"],
        "think_nl2api_precise": ["Set target distance to 0.25 on all three constraints", "Drive replay positions with smoothstep(t/0.5)", "Compute current lengths from endpoint positions", "Track max_abs_constraint_error", "Expose reference_error, counts, and flags"],
        "think_code_weak": ["Build the anchor/mass chain", "Create real ChLinkDistance constraints", "Add visible guide segments and deletion cross", "Replay the chain motion deterministically", "Compute distance residuals", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact length, mass, gravity, reference, and step", "Update p_i=[L(i+1), -0.05-0.10*s*(i+1)/3, 0]", "Compute each constraint length and error", "Report deletion/restoration flags", "Print body/link counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My delete-items replay only moves three spheres; I cannot see the restored constraints or verify that the chain distances are still correct. What should I repair?",
        "think_repair": ["Keep the three-mass chain", "Add ChLinkDistance constraints for each restored connection", "Draw each distance constraint as a guide segment", "Add a deletion-state cross marker", "Print distance lengths, residuals, and restored flags"],
        "repair_answer": "Targeted repair:\n- Add one `ChLinkDistance` from anchor to mass 0 and two more between neighboring masses.\n- Keep mass bodies visible with `ChBodyEasySphere` and add a visible anchor frame.\n- Draw constraint guides with mutable `ChVisualShapeSegment` lines; these are constraints, not springs.\n- Add a deletion cross marker so the restored/delete state is inspectable.\n- In `--no-vis`, print positions, lengths, residuals, maximum residual, deleted object count, restored flag, and body/link counts.",
        "code_note": "The code separates restored distance constraints from spring visuals and makes the delete-state verification explicit.",
    }


def explicit_spring_config() -> dict:
    diagnostics = ["x", "q", "v", "load", "spring_force", "total_force", "acceleration", "max_abs_q", "max_abs_force", "reference", "reference_error", "rest_length", "mass", "stiffness", "damping", "solver", "visible_coils", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/perf_spring_damper_explicit.py",
        "source_group": "ports",
        "domain": "explicit_euler_linear_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"L": 0.5, "MASS": 1.6, "SPRING": 4000.0, "DAMPER": 8.0, "FORCE": 80.0, "U0": -0.08, "V0": 1.0, "SOLVER": "ExplicitEuler", "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "explicit Euler spring-damper performance replay",
        "mechanism_summary": "A one-dimensional linear spring-damper coordinate is integrated by explicit Euler under a constant load, with a fixed coordinate marker, visible mass, load arrow, guide, and coil spring visual.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with displacement, velocity, linear spring force, total force, acceleration, extrema, reference/error, solver label, visible coil count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "linear spring benchmark replay"},
        "state": {"variables": ["u", "v"], "initial": [-0.08, 1.0], "integrator": "Explicit Euler", "equations": ["F_s=k*u+d*v", "a=(80-F_s)/1.6", "u_{n+1}=u_n+h*v_n", "v_{n+1}=v_n+h*a_n"]},
        "bodies": [{"api": "ChBodyEasyBox", "role": "fixed coordinate marker"}, {"api": "ChBodyEasySphere", "role": "visible mass"}],
        "links": [{"api": "ChLinkTSDA", "rest_length": 0.5, "k": 4000, "c": 8, "visual": "ChVisualShapeSpring coil"}],
        "visuals": [{"api": "ChVisualShapeSegment", "role": "x guide and constant load arrow"}],
        "validation": {"diagnostics": diagnostics, "equations": ["x=L+u", "reference_error=x-0.52"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000286",
        "name": "explicit Euler spring damper",
        "metadata": metadata,
        "graph": graph,
        "code_file": "explicit_spring_damper_perf_curated.py",
        "weak_prompt": "Can you build a PyChrono spring-damper benchmark that uses explicit Euler for a loaded 1D mass and shows the spring as a real coil?",
        "precise_prompt": "Write a PyChrono explicit-Euler linear spring-damper replay with `L=0.5`, `m=1.6`, `k=4000`, `d=8`, constant load `80`, initial displacement `u0=-0.08`, initial velocity `v0=1`, dt=0.001, solver label `ExplicitEuler`, zero gravity, a fixed coordinate marker, visible mass sphere, one `ChLinkTSDA` with `ChVisualShapeSpring`, an x-guide, a constant load arrow, and no-vis diagnostics for x, u, v, load, spring force, total force, acceleration, max displacement, max force, reference/error, constants, solver label, visible coil count, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API plan for a loaded linear spring-damper coordinate that is integrated explicitly and visualized with a coil.",
        "nl2api_precise_user": "Give me the graph for a 1.6 kg 1D spring mass with `L=0.5`, `k=4000`, `d=8`, load 80, `u0=-0.08`, `v0=1`, and explicit Euler state updates.",
        "think_api2nl_weak": ["Read the graph as a 1D linear spring-damper benchmark", "Mention explicit Euler integration and constant load", "Require a visible fixed marker and mass", "Render the spring with ChVisualShapeSpring", "Ask for force and reference diagnostics"],
        "think_api2nl_precise": ["Preserve L, mass, k, d, load, initial state, step, and solver label", "Map the visual mass and anchor to Chrono bodies", "Map the spring to ChLinkTSDA plus coil shape", "Use F_s=k*u+d*v and a=(F-F_s)/m", "Require max force, visibleCoils, and counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create the anchor marker and mass sphere", "Attach one TSDA coil spring", "Integrate u/v with explicit Euler", "Validate x, forces, extrema, and reference error"],
        "think_nl2api_precise": ["Set u0=-0.08 and v0=1", "Set F_s=4000*u+8*v", "Set x=0.5+u", "Use dt=0.001 and solver label ExplicitEuler", "Expose load, total force, acceleration, and counts"],
        "think_code_weak": ["Build a zero-gravity PyChrono visual host", "Implement explicit Euler for the 1D coordinate", "Create anchor, mass, coil spring, guide, and load arrow", "Update the mass from x=L+u", "Print force and reference diagnostics"],
        "think_code_precise": ["Use exact constants and initial state", "Compute spring_force=k*u+d*v", "Update u and v with explicit Euler", "Track max_abs_q and max_abs_force", "Report solver label and visible coil count", "Keep argparse --no-vis runnable"],
        "repair_user": "My spring benchmark prints a coordinate but draws only a line, and it does not show the explicit Euler force balance. What should I fix?",
        "think_repair": ["Keep the loaded 1D spring coordinate", "Add a visible mass and fixed coordinate marker", "Use ChLinkTSDA with ChVisualShapeSpring for the spring", "Print F_s=k*u+d*v and total force", "Expose solver label and no-vis extrema"],
        "repair_answer": "Targeted repair:\n- Add a `ChLinkTSDA` between the fixed marker and mass and attach `ChVisualShapeSpring`; do not represent the spring as a plain guide line.\n- Make the explicit Euler update visible in the diagnostics: `u_{n+1}=u+h*v`, `v_{n+1}=v+h*(F-k*u-d*v)/m`.\n- Add a constant load arrow and x-coordinate guide.\n- In `--no-vis`, print x, displacement, velocity, spring force, total force, acceleration, extrema, reference error, solver label, visible coil count, and object counts.",
        "code_note": "The runnable example ties the visual coil to the explicit Euler force balance.",
    }


def rigid_pendulum_config() -> dict:
    diagnostics = ["pos", "tip", "angle_z", "omega_z", "pivot_error", "max_pivot_error", "inertia_pivot_z", "energy_delta", "result", "reference", "reference_error", "length", "width", "mass", "gravity", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/perf_rigid_pendulum.py",
        "source_group": "ports",
        "domain": "rigid_pendulum_revolute_performance",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkLockRevolute", "ChVisualShapeSegment"],
        "constants": {"A": 0.5, "B": 0.05, "LENGTH": 1.0, "WIDTH": 0.1, "MASS": 12.0, "GRAVITY": 9.81, "INITIAL_ANGLE": -0.85, "INITIAL_OMEGA": 2.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "rigid pendulum performance replay",
        "mechanism_summary": "A 12 kg rectangular rigid pendulum is constrained by a revolute pivot under gravity, with pivot marker, floor reference, gravity arrow, and energy/pivot-error diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with body pose, tip, angle/rate, pivot errors, inertia, energy delta, reference/error, constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "pendulum", "api": "ChBodyEasyBox", "mass": 12.0, "size": [1.0, 0.1, 0.1], "initial_angle_z": -0.85, "initial_omega_z": 2.0},
            {"name": "pivot_marker", "api": "ChBodyEasySphere", "fixed": True, "visual": "black pivot marker"},
            {"name": "floor_reference", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray reference line"},
        ],
        "links": [{"api": "ChLinkLockRevolute", "pivot": [-1, 1, 0], "role": "left-end revolute support"}],
        "validation": {"equations": ["pivot_error=||TransformPointLocalToParent([-L/2,0,0])-pivot||", "I_pivot=m*L^2/3", "energy_delta=E(t)-E(0)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000287",
        "name": "rigid pendulum performance replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "rigid_pendulum_perf_curated.py",
        "weak_prompt": "Can you make a PyChrono rigid pendulum benchmark with a revolute support, visible pivot/body, and a no-vis check for pivot error and energy drift?",
        "precise_prompt": "Write a PyChrono rigid pendulum performance replay with gravity `(0,-9.81,0)`, a 12 kg rectangular body of length 1.0 and width 0.1, pivot at `(-1,1,0)`, initial angle `-0.85 rad`, initial angular speed `2 rad/s`, a `ChLinkLockRevolute` at the left end, visible pendulum box, pivot marker, floor reference, gravity arrow, dt=0.001, and no-vis diagnostics for body position, tip position, angle, angular speed, pivot error, max pivot error, pivot inertia `m*L^2/3`, energy delta, result/reference error, constants, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono graph for a rectangular rigid pendulum on a revolute pivot with verification metrics.",
        "nl2api_precise_user": "Give me the graph for a 12 kg, 1 m rigid pendulum with a left-end revolute at `(-1,1,0)`, `theta0=-0.85`, `omega0=2`, and gravity -9.81 in y.",
        "think_api2nl_weak": ["Read the graph as a rigid pendulum benchmark", "Mention the revolute support and visible rectangular body", "Ask for pivot and floor reference visuals", "Use pivot error and energy drift as checks", "Require pose and object-count diagnostics"],
        "think_api2nl_precise": ["Preserve mass, length, width, pivot, initial angle/rate, gravity, and step", "Map the body to ChBodyEasyBox", "Map the support to ChLinkLockRevolute", "Compute pivot_error from the local left endpoint", "Require inertia and energy_delta diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with y gravity", "Create a visible rectangular pendulum body", "Attach it to ground with ChLinkLockRevolute", "Add pivot marker and gravity arrow", "Validate pivot closure and energy"],
        "think_nl2api_precise": ["Set center=pivot+Rz(theta0)*(L/2,0,0)", "Set angular speed about z to 2", "Set I_pivot=m*L^2/3", "Compute tip=TransformPointLocalToParent([L/2,0,0])", "Expose angle, omega, errors, and counts"],
        "think_code_weak": ["Build the rigid pendulum system", "Set body pose and inertia from the requested geometry", "Initialize the revolute pivot", "Advance dynamics under gravity", "Compute pivot and energy diagnostics", "Print no-vis output"],
        "think_code_precise": ["Use exact constants and initial conditions", "Set the revolute frame at the pivot", "Measure root error from transformed local coordinates", "Compute energy_delta from pivot inertia and COM height", "Report result/reference and counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My rigid pendulum benchmark rotates a box, but it has no real revolute joint and the headless output does not check the pivot closure. What should I repair?",
        "think_repair": ["Keep the rectangular pendulum body", "Attach the left endpoint with ChLinkLockRevolute", "Add visible pivot and floor references", "Compute transformed endpoint pivot error", "Print angle/rate, energy delta, and counts"],
        "repair_answer": "Targeted repair:\n- Create the pendulum as a visible `ChBodyEasyBox` with the requested mass and inertia.\n- Attach its left endpoint to fixed ground using `ChLinkLockRevolute`.\n- Add a visible pivot marker, floor reference, and gravity arrow.\n- In `--no-vis`, compute the transformed left-end point and print pivot error, max pivot error, angle, angular speed, energy delta, reference error, and object counts.",
        "code_note": "The program uses an actual Chrono revolute constraint and verifies that the pivot stays closed.",
    }


def pickle_copy_config() -> dict:
    diagnostics = ["base", "hinge", "tip", "angle", "arm_length", "slider_travel", "guide_error", "result", "reference", "reference_error", "pickle", "hdf5", "length", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/pickle_copy_mbs.py",
        "source_group": "ports",
        "domain": "pickle_hdf5_mbs_copy_replay",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkLockPrismatic", "ChLinkLockRevolute", "ChVisualShapeSegment"],
        "constants": {"L": 0.5, "REFERENCE": 0.2583013564103496, "STEP": 0.001, "PICKLE": "solution/mbs.pkl", "HDF5": "solution/mbs.h5 when h5py exists"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "pickle/HDF5 MainSystem copy replay",
        "mechanism_summary": "A small copied MBS state is represented by a prismatic base and revolute arm with hinge/tip markers plus a save-load flow arrow, matching the pickle/HDF5 copy workflow.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with base/hinge/tip state, arm angle/length, slider travel, guide error, file labels, reference/error, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "copied MBS replay"},
        "bodies": [
            {"name": "ground_rail", "api": "ChBody", "fixed": True, "visual": "rail showing prismatic axis"},
            {"name": "base", "api": "ChBodyEasyBox", "visual": "copied prismatic base"},
            {"name": "arm", "api": "ChBodyEasyBox", "visual": "copied revolute arm"},
            {"name": "hinge_tip_markers", "api": "ChBodyEasySphere", "count": 2},
        ],
        "links": [{"api": "ChLinkLockPrismatic", "role": "saved slider guide"}, {"api": "ChLinkLockRevolute", "role": "saved hinge joint"}],
        "state": {"equations": ["base_y=0.65+0.18*smoothstep(t/0.8)", "angle=0.7*sin(2*pi*0.55*t)", "tip=hinge+[0.33*sin(angle),0.25*cos(angle),0]"]},
        "visuals": [{"api": "ChVisualShapeSegment", "role": "save-load flow arrow"}],
        "validation": {"diagnostics": diagnostics, "reference": 0.2583013564103496},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000288",
        "name": "pickle copy MBS replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "pickle_copy_mbs_curated.py",
        "weak_prompt": "Can you make a small PyChrono replay that shows a copied multibody system, with a sliding base, hinged arm, and a no-vis summary of the copied state?",
        "precise_prompt": "Write a PyChrono pickle/HDF5 MainSystem copy replay with zero gravity, link length label `L=0.5`, a fixed rail body, a visible prismatic base box moving with `base_y=0.65+0.18*smoothstep(t/0.8)`, a visible revolute arm with `angle=0.7*sin(2*pi*0.55*t)`, hinge and tip spheres, one `ChLinkLockPrismatic`, one `ChLinkLockRevolute`, a save-load flow arrow, file labels `solution/mbs.pkl` and `solution/mbs.h5 when h5py exists`, dt=0.001, and no-vis diagnostics for base, hinge, tip, angle, arm length, slider travel, guide error, result/reference error, file labels, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a small copied-MBS replay with a prismatic slider and a revolute arm.",
        "nl2api_precise_user": "Give me the graph for a pickle/HDF5 MBS copy replay with a rail, prismatic base, hinged arm, hinge/tip markers, and save-load flow diagnostics.",
        "think_api2nl_weak": ["Read the graph as a copied-MBS visualization", "Mention the prismatic base and revolute arm", "Ask for hinge/tip markers and save-load flow arrow", "Use guide error and arm length as validation", "Require file-label diagnostics"],
        "think_api2nl_precise": ["Preserve L, reference, file names, base law, arm angle law, and step", "Map slider to ChLinkLockPrismatic", "Map hinge to ChLinkLockRevolute", "Map markers and bodies to visible shapes", "Require base/hinge/tip and reference_error diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create a rail, base, arm, hinge marker, and tip marker", "Add prismatic and revolute links to represent copied joints", "Drive replay state from smoothstep and sinusoid laws", "Validate guide error, arm length, and file labels"],
        "think_nl2api_precise": ["Set base_y=0.65+0.18*smoothstep(t/0.8)", "Set angle=0.7*sin(2*pi*0.55*t)", "Set tip=hinge+[0.33*sin(angle),0.25*cos(angle),0]", "Compute result=slider_travel+angle", "Expose pickle/HDF5 labels and counts"],
        "think_code_weak": ["Build the copied MBS visual scene", "Add a prismatic base and revolute arm representation", "Move base and arm from the replay laws", "Draw a save-load flow arrow", "Compute copied-state diagnostics", "Print no-vis output"],
        "think_code_precise": ["Use exact replay equations, reference, and file labels", "Create ChLinkLockPrismatic and ChLinkLockRevolute links", "Update base, arm, hinge, and tip positions", "Compute slider_travel, guide_error, and arm_length", "Report body/link counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My copied-MBS example only says that pickle succeeded; it does not show the copied joints or verify the replayed state. What should I repair?",
        "think_repair": ["Keep the copy workflow idea", "Represent copied joints with prismatic and revolute links", "Add visible base, arm, hinge, and tip bodies", "Draw a save-load flow arrow", "Print copied-state diagnostics and file labels"],
        "repair_answer": "Targeted repair:\n- Add a visible rail, prismatic base body, revolute arm body, hinge marker, and tip marker.\n- Represent the copied joint structure with `ChLinkLockPrismatic` and `ChLinkLockRevolute`.\n- Drive the replayed state from deterministic base and arm angle laws.\n- Add a save-load flow arrow for the pickle/HDF5 workflow.\n- In `--no-vis`, print base, hinge, tip, angle, arm length, slider travel, guide error, file labels, reference error, and object counts.",
        "code_note": "The record keeps the copy workflow visible while still exposing mechanical joint state for validation.",
    }


def main() -> int:
    configs = [delete_items_config(), explicit_spring_config(), rigid_pendulum_config(), pickle_copy_config()]
    rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        rows.extend(group)
    write_jsonl(BATCH_PATH, rows)
    print(f"wrote {len(rows)} batch015 records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
