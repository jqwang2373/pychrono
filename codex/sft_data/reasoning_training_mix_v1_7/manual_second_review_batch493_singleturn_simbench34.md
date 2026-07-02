# Manual second review - batch493 singleturn SimBench34

- Target: `pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.jsonl`
- Review date: 2026-06-04
- Scope: second-pass review after pass1-pass8, focusing on prompt naturalness, provenance/wrapper risk, metadata consistency, and recent runtime-fix records.

## Evidence Checked

- Final validation artifact before this review showed 3621 records, 3621 assistant reasoning blocks, 2142 Python blocks compiling, 548 unique scripts, and 548/548 no-vis runtime success.
- Keyword/wrapper spot checks showed no current `exudyn`, `RECORD_VARIANT`, `pychrono_demos`, user/system `<think>`, or malformed role shapes.
- Recent pass7 records were re-read manually: lines 500-503 for highway terrain fallback and lines 612-615 for FEA TetGen path lookup. The runtime-oriented path changes are acceptable and keep diagnostics explicit.
- API2NL object-graph prompts containing `source_file` were reviewed as task input graph content, not standalone file provenance; no change made in this pass.

## Findings

- F1: 7 repair user prompts still used dataset-internal wording such as `training data`. This is too meta for human-friendly PyChrono SFT prompts and should be rewritten as engineering validation language.

## Line-Level Findings

- line 392: `pychrono_manual_gold_v2_000056_07_repair_mixed` uses meta wording `What should I repair before using it as training data?`; replace with `What should I repair so the benchmark is reliable and self-checking?`.
- line 399: `pychrono_manual_gold_v2_000057_07_repair_mixed` uses meta wording `What should I repair before using it as training data?`; replace with `What should I repair so the robot demo is reliable and self-checking?`.
- line 406: `pychrono_manual_gold_v2_000058_07_repair_mixed` uses meta wording `What should I repair before using it as training data?`; replace with `What should I repair so the rover demo is reliable and self-checking?`.
- line 413: `pychrono_manual_gold_v2_000059_07_repair_mixed` uses meta wording `What should I repair before using it as training data?`; replace with `What should I repair so the rover demo is reliable and self-checking?`.
- line 420: `pychrono_manual_gold_v2_000060_07_repair_mixed` uses meta wording `it is weak as training data because it has no headless proof`; replace with `it is weak as a validation example because it has no headless proof`.
- line 462: `pychrono_manual_gold_v2_000066_07_repair_mixed` uses meta wording `the training data still does not prove the trailer is actually hitched to the Sedan`; replace with `the headless check still does not prove the trailer is actually hitched to the Sedan`.
- line 2044: `pychrono_manual_gold_v2_000292_07_repair_mixed` uses meta wording `How should I repair it for training data?`; replace with `How should I repair it so it is reliable and fast enough for headless validation?`.

## Non-Issues Kept

- Assistant `<think>...</think>` wrappers are kept as assistant serialization delimiters; no user/system message asks for them.
- `source_path` occurs in scissor API graph diagnostic names and is not stale provenance.
- Review/fix artifact logs contain historical bad strings by design; the current target JSONL is the artifact being reviewed for training use.
