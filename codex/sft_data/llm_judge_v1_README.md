# PyChrono SFT LLM Judge Pipeline

This pipeline adds an LLM-as-a-judge loop after static validation and no-vis validation.

## Judge

```bash
export OPENAI_API_KEY=...
export OPENAI_MODEL=gpt-5.5

python3 codex/sft_data/gold_rewrite/llm_judge_pipeline.py judge \
  --dataset codex/sft_data/reasoning_training_mix_v1_5/pychrono_reasoning_training_mix_v1_5.jsonl \
  --out-dir codex/sft_data/llm_judge_v1 \
  --pass-threshold 4 \
  --progress-every 25
```

Outputs:

- `judge_report.jsonl`: one structured judge result per record.
- `judge_summary.json`: pass/fail counts, dimensions, and issue buckets.

The judge scores:

- `mechanism_fidelity`
- `pychrono_api_correctness`
- `reasoning_think_quality`
- `visualization_quality`
- `verification_quality`
- `answer_format`
- `prompt_naturalness`
- `simbench_alignment`
- `training_value`

By default, `judge` writes reports and exits successfully even when some records need work, so the next `optimize` step can run. Add `--fail-on-needs-work` for CI-style gating.

## Optimize Failed Records

```bash
python3 codex/sft_data/gold_rewrite/llm_judge_pipeline.py optimize \
  --dataset codex/sft_data/reasoning_training_mix_v1_5/pychrono_reasoning_training_mix_v1_5.jsonl \
  --judge-report codex/sft_data/llm_judge_v1/judge_report.jsonl \
  --out-dir codex/sft_data/llm_judge_v1/optimized \
  --pass-threshold 4 \
  --progress-every 25
```

Outputs:

- `needs_optimization_queue.jsonl`: records selected for rewrite.
- `optimized_candidates.jsonl`: rewritten records plus validation notes.
- `merged_candidates.jsonl`: original dataset with valid rewritten candidates merged in.
- `optimize_summary.json`: candidate counts and merge safety result.

By default, optimizer preserves fenced Python code exactly by replacing code with placeholders during the LLM call and restoring it afterward. Use `--allow-code-changes` only for a separate code-repair pass, then rerun compile and `--no-vis` validation.

## Static Smoke Test

Without an API key, run the deterministic gate only:

```bash
python3 codex/sft_data/gold_rewrite/llm_judge_pipeline.py judge \
  --dataset codex/sft_data/reasoning_training_mix_v1_5/pychrono_reasoning_training_mix_v1_5.jsonl \
  --out-dir codex/sft_data/llm_judge_v1_static \
  --skip-llm
```

Current static-only findings on v1.5:

- 3580 records checked.
- 2483 pass the static gate.
- 1097 enter the improvement queue.
- Main issue buckets: 986 `nl2api_missing_usage_sketch`, 151 `think_long`, 13 `spring_visual_not_explicit`.

After any merged candidate is produced, rerun:

```bash
python3 codex/sft_data/gold_rewrite/validate_broad_reasoning_sft_v1_4.py \
  --dataset codex/sft_data/llm_judge_v1/optimized/merged_candidates.jsonl \
  --skip-source-hash-check \
  --out-dir codex/sft_data/llm_judge_v1/optimized/validation_static \
  --summary codex/sft_data/llm_judge_v1/optimized/validation_static.json
```

If code changes were allowed, also run the no-vis validator before promoting the merged file.
