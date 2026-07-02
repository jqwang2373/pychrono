# Codex-Judged PyChrono Reasoning SFT v1.6

This is the Codex self-review pass requested after v1.5.

No external LLM API was used for the accepted v1.6 dataset. Codex judged the v1.5 data, identified deterministic quality defects, applied targeted fixes, sampled the repaired records, and reran validation.

## Inputs

- Broad v1.5: `codex/sft_data/reasoning_upgrade_v1_5/pychrono_sft_final_quality_reasoning_v1_5.jsonl`
- SimBench reasoning v1.3: `codex/sft_data/simbench_reasoning_v1_3/pychrono_simbench_reasoning_sft_v1_3.jsonl`

## Outputs

- Broad v1.6: `codex/sft_data/reasoning_upgrade_v1_6/pychrono_sft_final_quality_reasoning_v1_6.jsonl`
- Mix v1.6: `codex/sft_data/reasoning_training_mix_v1_6/pychrono_reasoning_training_mix_v1_6.jsonl`
- Judge report: `codex/sft_data/codex_judge_v1_6/codex_judge_report_v1_6.jsonl`
- Judge summary: `codex/sft_data/codex_judge_v1_6/codex_judge_summary_v1_6.json`

## Codex Judgement

The v1.5 deterministic issues were:

- 986 `nl2api` records lacked a PyChrono API usage sketch.
- 151 think blocks were too long for a compact simulation-construction plan.
- 11 spring/TSDA records did not explicitly state coil spring visualization.

The v1.6 fixes were:

- Add a fenced, compilable PyChrono usage sketch to every `nl2api` record.
- Compress long think blocks while preserving mechanism, APIs, physical checks, visualization, and diagnostics.
- Add explicit `ChVisualShapeSpring`/coil wording only to true TSDA or spring-domain records.

## Validation

Mix v1.6 validation:

- Records: 3580
- Assistant turns: 3666
- Think blocks OK: 3666/3666
- Python blocks compile OK: 2187/2187
- Unique scripts run with `--no-vis`: 1482/1482
- Failed issues: 0

The non-`nl2api` runnable simulation code from v1.5 was hash-preserved; v1.6 only adds usage sketches to `nl2api` and edits reasoning text.
