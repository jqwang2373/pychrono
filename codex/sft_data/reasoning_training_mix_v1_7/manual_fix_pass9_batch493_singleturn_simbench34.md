# Manual fix pass 9 - second-review prompt naturalness

- Target: `pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.jsonl`
- Backup: `created pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.before_pass9.jsonl`
- Trigger: `manual_second_review_batch493_singleturn_simbench34.md` finding F1.
- Scope: user message wording only; no assistant answers, code blocks, metadata, IDs, or record count changed.

## Line-Level Ledger

- line 392: `pychrono_manual_gold_v2_000056_07_repair_mixed` user prompt `What should I repair before using it as training data?` -> `What should I repair so the benchmark is reliable and self-checking?`
- line 399: `pychrono_manual_gold_v2_000057_07_repair_mixed` user prompt `What should I repair before using it as training data?` -> `What should I repair so the robot demo is reliable and self-checking?`
- line 406: `pychrono_manual_gold_v2_000058_07_repair_mixed` user prompt `What should I repair before using it as training data?` -> `What should I repair so the rover demo is reliable and self-checking?`
- line 413: `pychrono_manual_gold_v2_000059_07_repair_mixed` user prompt `What should I repair before using it as training data?` -> `What should I repair so the rover demo is reliable and self-checking?`
- line 420: `pychrono_manual_gold_v2_000060_07_repair_mixed` user prompt `it is weak as training data because it has no headless proof` -> `it is weak as a validation example because it has no headless proof`
- line 462: `pychrono_manual_gold_v2_000066_07_repair_mixed` user prompt `the training data still does not prove the trailer is actually hitched to the Sedan` -> `the headless check still does not prove the trailer is actually hitched to the Sedan`
- line 2044: `pychrono_manual_gold_v2_000292_07_repair_mixed` user prompt `How should I repair it for training data?` -> `How should I repair it so it is reliable and fast enough for headless validation?`
