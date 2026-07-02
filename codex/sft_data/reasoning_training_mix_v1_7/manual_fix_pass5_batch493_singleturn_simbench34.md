# Manual fix pass5: shape metadata label cleanup

- Target JSONL: `codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.jsonl`
- Backup before pass5: `codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.before_pass5.jsonl`
- Changed records: 7

| line | id | fixes |
|---:|---|---|
| 3235 | pychrono_manual_gold_v2_000483_01_api2nl_weak | replaced shape metadata best_x/best_r labels with source_optimum_x/source_optimum_r |
| 3236 | pychrono_manual_gold_v2_000483_02_api2nl_precise | replaced shape metadata best_x/best_r labels with source_optimum_x/source_optimum_r |
| 3237 | pychrono_manual_gold_v2_000483_03_nl2api_weak | replaced shape metadata best_x/best_r labels with source_optimum_x/source_optimum_r |
| 3238 | pychrono_manual_gold_v2_000483_04_nl2api_precise | replaced shape metadata best_x/best_r labels with source_optimum_x/source_optimum_r |
| 3239 | pychrono_manual_gold_v2_000483_05_nl2code_weak | replaced shape metadata best_x/best_r labels with source_optimum_x/source_optimum_r |
| 3240 | pychrono_manual_gold_v2_000483_06_nl2code_precise | replaced shape metadata best_x/best_r labels with source_optimum_x/source_optimum_r |
| 3241 | pychrono_manual_gold_v2_000483_07_repair_mixed | replaced shape metadata best_x/best_r labels with source_optimum_x/source_optimum_r |
