# Batch 018 Review

Status: finalized.

Batch 018 contains 20 manually reviewed standalone PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair record
- Quality screen: passed, with no duplicate user prompts, assistant answers, think blocks, or code blocks
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`
- Source coverage: 20/20 demos have exactly 7 accepted records

Final batch files:

- `batch_018_final_quality.jsonl`
- `batch_018_final_quality_summary.json`
- `finalize_batch_018_quality.py`
- `validation_batch_018_final_quality/validation_report.jsonl`
- `batch_018_accepted_partial.jsonl`
- `batch_018_partial_quality_summary.json`
- `check_batch_018_partial_quality.py`
- `validation_batch_018_partial/validation_report.jsonl`
- `write_batch018_initial_records.py`

Curated runnable scripts:

- `linear_fem_generic_block_curated.py`
- `ffrf_rotor_marker_support_curated.py`
- `ffrf_interface_rotor_spring_support_curated.py`
- `hcb_reduced_order_rotor_curated.py`
- `hcb_rotor_mode_display_curated.py`
- `hcb_cantilever_convergence_curated.py`
- `hcb_hinge_convergence_curated.py`
- `ngsolve_cms_load_save_beam_curated.py`
- `ngsolve_hinge_cms_tutorial_curated.py`
- `ngsolve_craig_bampton_beam_curated.py`
- `ngsolve_crankshaft_modes_curated.py`
- `ngsolve_ffrf_occ_frame_curated.py`
- `ngsolve_linear_fem_block_curated.py`
- `ngsolve_modal_crane_curated.py`
- `ngsolve_six_piston_engine_curated.py`
- `ngsolve_stress_postprocessing_beam_curated.py`
- `marker_super_element_position_load_curated.py`
- `super_element_rigid_joint_pair_curated.py`
- `netgen_stl_gyro_cms_curated.py`
- `generated_stl_import_pendulum_curated.py`

Accepted demos:

1. `pychrono_demos/ports/linear_fem_generic_ode2.py`
   - Generic ODE2 linear FEM block with C3D8-style geometry, left GenericJoint support, right-plane load, and tip displacement diagnostics.
   - Diagnostics: block length, load vector, support type, tip vector, displacement norm, bodies, and links.

2. `pychrono_demos/ports/object_ffrf_test.py`
   - Flexible rotor marker-super-element replay with eight modes, unbalance cue, high initial spin, and visible left/right spring supports.
   - Diagnostics: mode count, shaft length, disc location, unbalance, spin rate, reference scalar, support springs, bodies, and links.

3. `pychrono_demos/ports/object_ffrf_test2.py`
   - Interface-supported flexible rotor with spring-damper support, eight modes, short source duration, and rotor tip/reference diagnostics.
   - Diagnostics: mode count, support type, spring-damper constants, duration, reference scalar, bodies, and links.

4. `pychrono_demos/ports/object_ffrf_reduced_order_test.py`
   - HCB reduced-order rotor with support spring-damper, interface marker cue, eight retained modes, and source result normalization.
   - Diagnostics: mode count, support type, mode scale, source result, normalized result, bodies, and links.

5. `pychrono_demos/ports/object_ffrf_reduced_order_show_modes.py`
   - Free-free HCB rotor mode display with eight modes, modal scale, ring markers, and support-location visuals.
   - Diagnostics: mode count, display duration, mode scale, rotor rings, support locations, bodies, and links.

6. `pychrono_demos/ports/object_ffrf_convergence_test_beam.py`
   - Cantilever HCB beam convergence replay with left-plane RBE2 support, ten modes, self-weight target, and static-tip comparison.
   - Diagnostics: beam dimensions, material constants, modes, analytical tip value, static comments, bodies, and links.

7. `pychrono_demos/ports/object_ffrf_convergence_test_hinge.py`
   - Hinge-shaped HCB convergence example with bolt boundary, thirty-two modes, hinge dimensions, and source position reference.
   - Diagnostics: hinge dimensions, bolt and bushing diameters, material constants, mode count, reference position, bodies, and links.

8. `pychrono_demos/ports/ngsolve_cms_test.py`
   - CMS beam load-save check with generated mesh statistics, four modes, target tip displacement, and stress proxy output.
   - Diagnostics: mesh size, material constants, beam dimensions, mode count, node count, tip vector, stress proxy, bodies, and links.

9. `pychrono_demos/ports/ngsolve_cms_tutorial.py`
   - CMS hinge tutorial with fine mesh, eight free-free modes, gravity in z, bolt/bushing geometry, and stress proxy.
   - Diagnostics: mesh size, material constants, hinge dimensions, node count, tip vector, stress proxy, bodies, and links.

10. `pychrono_demos/ports/ngsolve_craig_bampton.py`
    - Craig-Bampton beam with left-plane RBE2 GenericJoint, eight modes, target tip displacement, and mesh stress proxy.
    - Diagnostics: mesh size, material constants, mode count, node count, target tip value, tip vector, stress proxy, bodies, and links.

11. `pychrono_demos/ports/ngsolve_crankshaft_test.py`
    - Six-throw crankshaft modal test with crank phase layout, eight modes, start speed, and visible pin-radius statistics.
    - Diagnostics: mesh size, piston count, total length, phase tuple, mode count, visible nodes, pin radius, bodies, and links.

12. `pychrono_demos/ports/ngsolve_ffrf.py`
    - OCC FFRF frame replay with sixteen modes, four boundary sets, torque ramp cue, gravity direction, and material regions.
    - Diagnostics: mesh size, material constants, mode count, boundary count, visible nodes, torque ramp, twist proxy, bodies, and links.

13. `pychrono_demos/ports/ngsolve_linear_fem.py`
    - Linear FEM block with left-face rigid marker support, small transverse load, node count, and maximum displacement diagnostic.
    - Diagnostics: block dimensions, mesh size, material constants, force vector, node count, tip vector, max displacement, bodies, and links.

14. `pychrono_demos/ports/ngsolve_modal_analysis.py`
    - Modal crane structure with four foot boundaries, eight modes, angled arm geometry, and combined tip load cue.
    - Diagnostics: mesh size, material constants, crane dimensions, arm angle, mode count, tip load, tip vector, bodies, and links.

15. `pychrono_demos/ports/ngsolve_piston_engine.py`
    - Six-piston flexible engine replay with crank and part modes, joint springs, many visible coil supports, and crank angle state.
    - Diagnostics: mesh size, piston count, mode counts, rotor start speed, joint stiffness/damping, coil count, piston positions, bodies, and links.

16. `pychrono_demos/ports/ngsolve_postprocessing_stresses.py`
    - Stress-postprocessing beam with two point spring-damper supports, ten modes, stress contour proxy, and tip displacement target.
    - Diagnostics: mesh size, material constants, mode count, target tip value, visible coils, tip vector, stress proxy, bodies, and links.

17. `pychrono_demos/ports/marker_super_element_position.py`
    - Marker-super-element load-position example with node weighting, nodal displacement references, and marker x-position check.
    - Diagnostics: node displacements, marker mesh node, weighting, load vector, dynamic/static marker position, bodies, and links.

18. `pychrono_demos/ports/super_element_rigid_joint_test.py`
    - Pair of reduced-order rotors coupled through MarkerSuperElementRigid and GenericJoint constraints, with source result scalar.
    - Diagnostics: mode count, lower ground support, inter-rotor joint, source result, bodies, and links.

19. `pychrono_demos/ports/netgen_stl_test.py`
    - STL gyro CMS substitute with boundary cylinder, sixteen modes, gravity, deformation scale, stress proxy, and rim-height diagnostic.
    - Diagnostics: mesh size, material constants, mode count, boundary cylinder radius, visible nodes, stress proxy, rim z, bodies, and links.

20. `pychrono_demos/ports/stl_file_import.py`
    - Generated STL pendulum import with local temporary STL file, mesh visualization, hinge motion, body position, and angular velocity output.
    - Diagnostics: generated STL path, body position, angular velocity, hinge cue, mesh visual, bodies, and links.

Final validation evidence:

- Partial quality command: `conda run -n chrono python codex/sft_data/manual_review/check_batch_018_partial_quality.py`
- Partial validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_018_accepted_partial.jsonl --out-dir codex/sft_data/manual_review/validation_batch_018_partial --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Final quality command: `conda run -n chrono python codex/sft_data/manual_review/finalize_batch_018_quality.py`
- Final validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_018_final_quality.jsonl --out-dir codex/sft_data/manual_review/validation_batch_018_final_quality --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Validator result: 140 records OK, 40 code records compiled, 40 run attempts, 40 run OK, 0 failed, 0 skipped.
- Final text screen: no old provenance keyword hits in the final JSONL, summary, writer, quality checker, finalizer, or review.

Running totals:

- Finalized batches only: 18 batches, 364 demos, 2548 records, 728 runnable code records
- Current active corpus state: 18 finalized batches, no partial batch currently open

Next work:

- Start batch 019 from the remaining uncovered PyChrono examples.
- Continue prioritizing demos that broaden the mechanism/API mix, especially robotics, vehicle, contact/control, sensor, and advanced visualization scripts.
