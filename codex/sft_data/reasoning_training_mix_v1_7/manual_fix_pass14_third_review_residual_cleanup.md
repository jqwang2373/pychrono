# Pass14 third-review residual cleanup

- Target: `codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.jsonl`
- Lines changed: 29
- message_updated: 35
- metadata_name_sync: 7

## Fixes
- Removed residual `Return complete runnable code...` variants.
- Replaced remaining `Repair the record` wording.
- Renamed bare `SOURCE_REFERENCE`, JSON diagnostics `source_status`, and `implemented_in_source`.
- Replaced remaining generated STL hardcoded `/tmp` path in `write_box_stl(...)`.

## Changed lines
- line 285: `pychrono_manual_gold_v2_000041_05_nl2code_weak` `nl2code` `nsc_contact_callbacks` - message residual cleanup
- line 286: `pychrono_manual_gold_v2_000041_06_nl2code_precise` `nl2code` `nsc_contact_callbacks` - message residual cleanup
- line 292: `pychrono_manual_gold_v2_000042_05_nl2code_weak` `nl2code` `smc_contact_callbacks` - message residual cleanup
- line 293: `pychrono_manual_gold_v2_000042_06_nl2code_precise` `nl2code` `smc_contact_callbacks` - message residual cleanup
- line 299: `pychrono_manual_gold_v2_000043_05_nl2code_weak` `nl2code` `custom_collision_callbacks` - message residual cleanup
- line 300: `pychrono_manual_gold_v2_000043_06_nl2code_precise` `nl2code` `custom_collision_callbacks` - message residual cleanup
- line 306: `pychrono_manual_gold_v2_000044_05_nl2code_weak` `nl2code` `triangle_mesh_collision` - message residual cleanup
- line 307: `pychrono_manual_gold_v2_000044_06_nl2code_precise` `nl2code` `triangle_mesh_collision` - message residual cleanup
- line 994: `pychrono_manual_gold_v2_000142_07_repair_mixed` `repair` `articulated_rolling_disc_tangential` - message residual cleanup
- line 1001: `pychrono_manual_gold_v2_000143_07_repair_mixed` `repair` `revolute_prismatic_bushing_chain` - message residual cleanup
- line 1008: `pychrono_manual_gold_v2_000144_07_repair_mixed` `repair` `right_angle_frame_static_load` - message residual cleanup
- line 2544: `pychrono_manual_gold_v2_000384_03_nl2api_weak` `nl2api` `generated_stl_import_pendulum` - message residual cleanup
- line 2545: `pychrono_manual_gold_v2_000384_04_nl2api_precise` `nl2api` `generated_stl_import_pendulum` - message residual cleanup
- line 2546: `pychrono_manual_gold_v2_000384_05_nl2code_weak` `nl2code` `generated_stl_import_pendulum` - message residual cleanup
- line 2547: `pychrono_manual_gold_v2_000384_06_nl2code_precise` `nl2code` `generated_stl_import_pendulum` - message residual cleanup
- line 2906: `pychrono_manual_gold_v2_000436_01_api2nl_weak` `api2nl` `lie_group_solver_comparison` - message residual cleanup; metadata residual sync
- line 2907: `pychrono_manual_gold_v2_000436_02_api2nl_precise` `api2nl` `lie_group_solver_comparison` - message residual cleanup; metadata residual sync
- line 2908: `pychrono_manual_gold_v2_000436_03_nl2api_weak` `nl2api` `lie_group_solver_comparison` - message residual cleanup; metadata residual sync
- line 2909: `pychrono_manual_gold_v2_000436_04_nl2api_precise` `nl2api` `lie_group_solver_comparison` - message residual cleanup; metadata residual sync
- line 2910: `pychrono_manual_gold_v2_000436_05_nl2code_weak` `nl2code` `lie_group_solver_comparison` - message residual cleanup; metadata residual sync
- line 2911: `pychrono_manual_gold_v2_000436_06_nl2code_precise` `nl2code` `lie_group_solver_comparison` - message residual cleanup; metadata residual sync
- line 2912: `pychrono_manual_gold_v2_000436_07_repair_mixed` `repair` `lie_group_solver_comparison` - message residual cleanup; metadata residual sync
- line 3256: `pychrono_manual_gold_v2_000486_01_api2nl_weak` `api2nl` `mini_ancf_plate_placeholder` - message residual cleanup
- line 3257: `pychrono_manual_gold_v2_000486_02_api2nl_precise` `api2nl` `mini_ancf_plate_placeholder` - message residual cleanup
- line 3258: `pychrono_manual_gold_v2_000486_03_nl2api_weak` `nl2api` `mini_ancf_plate_placeholder` - message residual cleanup
- line 3259: `pychrono_manual_gold_v2_000486_04_nl2api_precise` `nl2api` `mini_ancf_plate_placeholder` - message residual cleanup
- line 3260: `pychrono_manual_gold_v2_000486_05_nl2code_weak` `nl2code` `mini_ancf_plate_placeholder` - message residual cleanup
- line 3261: `pychrono_manual_gold_v2_000486_06_nl2code_precise` `nl2code` `mini_ancf_plate_placeholder` - message residual cleanup
- line 3262: `pychrono_manual_gold_v2_000486_07_repair_mixed` `repair` `mini_ancf_plate_placeholder` - message residual cleanup
