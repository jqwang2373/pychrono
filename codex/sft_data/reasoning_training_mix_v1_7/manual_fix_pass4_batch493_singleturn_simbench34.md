# Manual fix pass4: shape labels and stale metadata filenames

- Target JSONL: `codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.jsonl`
- Backup before pass4: `codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.before_pass4.jsonl`
- Changed records: 21

| line | id | fixes |
|---:|---|---|
| 3235 | pychrono_manual_gold_v2_000483_01_api2nl_weak | renamed shape optimum labels from best_x/best_r to source_optimum_x/source_optimum_r |
| 3236 | pychrono_manual_gold_v2_000483_02_api2nl_precise | renamed shape optimum labels from best_x/best_r to source_optimum_x/source_optimum_r |
| 3237 | pychrono_manual_gold_v2_000483_03_nl2api_weak | renamed shape optimum labels from best_x/best_r to source_optimum_x/source_optimum_r |
| 3238 | pychrono_manual_gold_v2_000483_04_nl2api_precise | renamed shape optimum labels from best_x/best_r to source_optimum_x/source_optimum_r |
| 3239 | pychrono_manual_gold_v2_000483_05_nl2code_weak | renamed shape optimum labels from best_x/best_r to source_optimum_x/source_optimum_r |
| 3240 | pychrono_manual_gold_v2_000483_06_nl2code_precise | renamed shape optimum labels from best_x/best_r to source_optimum_x/source_optimum_r |
| 3241 | pychrono_manual_gold_v2_000483_07_repair_mixed | renamed shape optimum labels from best_x/best_r to source_optimum_x/source_optimum_r |
| 3375 | pychrono_manual_gold_v2_000503_01_api2nl_weak | removed stale source filename from metadata text |
| 3376 | pychrono_manual_gold_v2_000503_02_api2nl_precise | removed stale source filename from metadata text |
| 3377 | pychrono_manual_gold_v2_000503_03_nl2api_weak | removed stale source filename from metadata text |
| 3378 | pychrono_manual_gold_v2_000503_04_nl2api_precise | removed stale source filename from metadata text |
| 3379 | pychrono_manual_gold_v2_000503_05_nl2code_weak | removed stale source filename from metadata text |
| 3380 | pychrono_manual_gold_v2_000503_06_nl2code_precise | removed stale source filename from metadata text |
| 3381 | pychrono_manual_gold_v2_000503_07_repair_mixed | removed stale source filename from metadata text |
| 3424 | pychrono_manual_gold_v2_000510_01_api2nl_weak | removed stale source filename from metadata text |
| 3425 | pychrono_manual_gold_v2_000510_02_api2nl_precise | removed stale source filename from metadata text |
| 3426 | pychrono_manual_gold_v2_000510_03_nl2api_weak | removed stale source filename from metadata text |
| 3427 | pychrono_manual_gold_v2_000510_04_nl2api_precise | removed stale source filename from metadata text |
| 3428 | pychrono_manual_gold_v2_000510_05_nl2code_weak | removed stale source filename from metadata text |
| 3429 | pychrono_manual_gold_v2_000510_06_nl2code_precise | removed stale source filename from metadata text |
| 3430 | pychrono_manual_gold_v2_000510_07_repair_mixed | removed stale source filename from metadata text |
