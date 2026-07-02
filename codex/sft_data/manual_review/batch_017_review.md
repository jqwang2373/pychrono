# Batch 017 Review

Status: finalized.

Batch 017 contains 20 manually reviewed standalone PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair record
- Quality screen: passed, with no duplicate user prompts, assistant answers, think blocks, or code blocks
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`
- Source coverage: 20/20 demos have exactly 7 accepted records

Final batch files:

- `batch_017_final_quality.jsonl`
- `batch_017_final_quality_summary.json`
- `finalize_batch_017_quality.py`
- `validation_batch_017_final_quality/validation_report.jsonl`
- `batch_017_accepted_partial.jsonl`
- `batch_017_partial_quality_summary.json`
- `check_batch_017_partial_quality.py`
- `validation_batch_017_partial/validation_report.jsonl`
- `write_batch017_initial_records.py`

Curated runnable scripts:

- `ancf_ale_material_flow_curated.py`
- `ancf_beam_3d_cantilever_curated.py`
- `ancf_beam_3d_eig_curated.py`
- `ancf_beam_eig_curated.py`
- `ancf_belt_drive_curated.py`
- `ancf_cable_2d_user_function_curated.py`
- `ancf_cable_cantilevered_curated.py`
- `ancf_cantilever_dyn_curated.py`
- `ancf_contact_circle_curated.py`
- `ancf_moving_rigidbody_curated.py`
- `ancf_rotating_cable_2d_curated.py`
- `ancf_sliding_joint_2d_curated.py`
- `ancf_sliding_joint_2d_rigid_curated.py`
- `ancf_switching_sliding_joint_2d_curated.py`
- `ancf_halfcircle_curated.py`
- `belt_drive_ale_curated.py`
- `belt_drives_comparison_curated.py`
- `bicycle_iftomm_benchmark_curated.py`
- `bicycle_iftomm_marker_based_joints_curated.py`
- `cms_example_course_curated.py`

Accepted demos:

1. `pychrono_demos/ports/ancf_ale_test.py`
   - Tilted ALE cable replay with 8 elements, fixed endpoints, material-flow markers, midpoint sensor displacement, and ALE coordinate diagnostics.
   - Diagnostics: phase, elements, nodes, phi, vALE, ALE coordinate, midpoint/tip state, material constants, polyline length, bodies, and links.

2. `pychrono_demos/ports/ancf_beam_3d_test.py`
   - 128-element 3D ANCF cantilever benchmark with root clamp, visible nodes/sections, upward tip load, and source tip displacement constants.
   - Diagnostics: case, element/node counts, tip visual, source ux/uy, EA, GAy, GAz, GJ, EIy, EIz, tip force, bodies, and links.

3. `pychrono_demos/ports/ancf_beam_3d_eig_test.py`
   - 3D ANCF beam eigenmode display using NodePoint3DSlope23 coordinates, out-of-plane mode cue, eigenfrequency list, and visible node path.
   - Diagnostics: node type, eigen omega, element/node counts, material/section constants, mode tip, out-of-plane motion flag, bodies, and links.

4. `pychrono_demos/ports/ancf_beam_eig_test.py`
   - 2D ANCF beam eigenmode display using NodePointSlope23 coordinates, planar bending mode, eigenfrequency list, and visible node path.
   - Diagnostics: node type, eigen omega, element/node counts, material/section constants, planar mode flag, bodies, and links.

5. `pychrono_demos/ports/ancf_belt_drive_test.py`
   - Closed ANCF belt-drive test with 128 nodes, four sections, 1024 contact segments, measurement roll, prestretch, and roll spring/damping constants.
   - Diagnostics: elements, nodes, sections, contact segments, omega, belt speed, roll center, friction/contact constants, prestretch, bodies, and links.

6. `pychrono_demos/ports/ancf_cable_2d_user_function.py`
   - 16-element ANCF cable with nonlinear axial and bending user-force laws, visible clamp/nodes, and tip/reference sum diagnostics.
   - Diagnostics: nodes, elements, tip, sum/reference/delta, axial factor, bending moment, axial force, EA, EI, bodies, and links.

7. `pychrono_demos/ports/ancf_cable_cantilevered.py`
   - Random 10000-cable cantilever field summarized with representative visuals and full-count statistics for left/right cables, lengths, bending values, and tip sag.
   - Diagnostics: cables, left/right counts, total elements/rendered points, length and bending means, max display sag, mean tip y, bodies, and links.

8. `pychrono_demos/ports/ancf_cantilever_test_dyn.py`
   - Base-excited dynamic ANCF cantilever with 16 elements, prescribed 20 Hz root y motion, delayed tip response, and material stiffness diagnostics.
   - Diagnostics: nodes, elements, root y, tip, tip speed, max absolute y, EA, EI, nominal tip load, bodies, and links.

9. `pychrono_demos/ports/ancf_contact_circle_test.py`
   - ANCF cable over a circular contact obstacle with visible cable/obstacle relation, gap constants, contact stiffness/damping, and source tip reference.
   - Diagnostics: elements, nodes, contact segments, large/small gaps, tip, EA, EI, contact k/d, bodies, and links.

10. `pychrono_demos/ports/ancf_moving_rigidbody.py`
    - ALE cable carrying a small gondola-like rigid body moving along the cable coordinate, with support marker, cable sag, and rigid-body mass/inertia diagnostics.
    - Diagnostics: elements, nodes, vALE, ALE coordinate, support point, gondola center, cable length, rigid mass/inertia, bodies, and links.

11. `pychrono_demos/ports/ancf_rotating_cable_2d.py`
    - 16-element cable attached to a prescribed rotating root body, with revolute marker, root angle law, gravity sag cue, and tip path.
    - Diagnostics: replay/source time, phi, phi dot, nodes, elements, tip, polyline length, rhoA, EA, EI, bending damping, bodies, and links.

12. `pychrono_demos/ports/ancf_sliding_joint_2d.py`
    - Coarse 3-element cable with a rigid body sliding through a cable-coordinate marker, visible support link, offset markers, and load cues.
    - Diagnostics: elements, nodes, active marker, sliding coordinate, support, rigid center, cable length, EA, EI, load, bodies, and links.

13. `pychrono_demos/ports/ancf_sliding_joint_2d_rigid.py`
    - Dense 32-element version of the cable sliding joint, preserving the small rigid slider, dense node field, offset markers, and force diagnostics.
    - Diagnostics: elements, nodes, active marker, sliding coordinate, support, rigid center, cable length, EA, EI, load, bodies, and links.

14. `pychrono_demos/ports/ancf_switching_sliding_joint_2d.py`
    - 256-element switching slider with reset logic, velocity-level sliding coordinate, right-end spring/damper cue rendered as a coil, and reset diagnostics.
    - Diagnostics: elements, nodes, active marker, sliding coordinate, reset count, support, rigid center, cable length, vSliding, tip k/d, bodies, and links.

15. `pychrono_demos/ports/ancf_test_halfcircle.py`
    - Static ANCF half-circle cable bent by tip torque, with root clamp, curvature/radius guide, visible nodes, and tip/midpoint checks.
    - Diagnostics: source elements, visible nodes, radius, curvature, tip, midpoint, EA, EI, tip torque, source force, bodies, and links.

16. `pychrono_demos/ports/belt_drive_ale.py`
    - Two-pulley ALE belt drive with 120 nodes, material-flow coordinate, contact/friction constants, prestretch/pretension, and drive-speed ramp.
    - Diagnostics: useALE flag, elements, nodes, contact segments, drive omega, belt speed, ALE coordinate, EA, EI, prestretch, contact/friction constants, bodies, and links.

17. `pychrono_demos/ports/belt_drives_comparison.py`
    - Four belt-drive layouts comparing same-side, crossed, ratio, and tensioner paths, with moving patches, pulley radii, and force-bar style diagnostics.
    - Diagnostics: drive omega, belt speed, layout count, sample patch, wheel radius/distance, patch count, force-bar count, bodies, and links.

18. `pychrono_demos/ports/bicycle_iftomm_benchmark.py`
    - Contact-style IFToMM bicycle benchmark with rear frame, handlebar/fork, two rolling wheels, steering geometry, and short-run roll/steer diagnostics.
    - Diagnostics: rear/front wheel positions, roll x, steer z, wheelbase, trail, steer-axis lambda, wheel radii, bodies, and links.

19. `pychrono_demos/ports/bicycle_iftomm_marker_based_joints.py`
    - Marker-frame version of the IFToMM bicycle benchmark, emphasizing body-local revolute frames for wheel and steering joints.
    - Diagnostics: rear/front positions, roll x, steer z, local marker frame count, wheelbase, wheel radii, bodies, and links.

20. `pychrono_demos/ports/cms_example_course.py`
    - Course CMS flexible link replay with eight modes, left bolt GenericJoint cue, HCB interface markers, modal centerline, and gravity-load cue.
    - Diagnostics: mode count, source duration, mode scale, support type, ri, ra, thickness, link length, tip, bodies, and links.

Final validation evidence:

- Partial quality command: `conda run -n chrono python codex/sft_data/manual_review/check_batch_017_partial_quality.py`
- Partial validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_017_accepted_partial.jsonl --out-dir codex/sft_data/manual_review/validation_batch_017_partial --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Final quality command: `conda run -n chrono python codex/sft_data/manual_review/finalize_batch_017_quality.py`
- Final validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_017_final_quality.jsonl --out-dir codex/sft_data/manual_review/validation_batch_017_final_quality --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Validator result: 140 records OK, 40 code records compiled, 40 run attempts, 40 run OK, 0 failed, 0 skipped.
- Final text screen: no old provenance keyword hits in the final JSONL, summary, writer, quality checker, or finalizer.

Running totals:

- Finalized batches only: 17 batches, 344 demos, 2408 records, 688 runnable code records
- Current active corpus state: 17 finalized batches, no partial batch currently open

Next work:

- Start batch 018 from the remaining uncovered PyChrono examples.
- Continue mixing mechanism families instead of only tiny examples: remaining candidates include ALE/FEM/modal demos, robotics, ROS, additional vehicle examples, and advanced contact/control scripts.
