# PyChrono Broad Reasoning Upgrade v1.4

This directory upgrades the broad 300+ demo corpus from template-like `<think>` blocks to stronger simulation-construction reasoning.

Main file:

- `pychrono_sft_final_quality_reasoning_v1_4.jsonl`

Input:

- `../pychrono_sft_final_quality.jsonl`

What changed:

- Only assistant `<think>` blocks were replaced.
- User prompts, answer artifacts, and Python code blocks were preserved.
- Python code hashes are identical to the input corpus.
- Each `<think>` now includes PyChrono API choices, a physical relation or check, visualization reasoning, and headless diagnostics.

Dataset shape:

- 3451 records.
- 986 `api2nl`.
- 986 `nl2api`.
- 986 `nl2code`.
- 493 `repair`.
- 986 unique runnable Python scripts.

Validation:

- Reasoning checks: 3451/3451.
- Python compile: 986/986.
- No-vis run: 986/986.
- Duplicate user prompts: 0.
- Duplicate assistant messages: 0.
- Failed checks: 0.

Regenerate:

```bash
python3 codex/sft_data/gold_rewrite/build_broad_reasoning_sft_v1_4.py
```

Validate:

```bash
conda run -n chrono python codex/sft_data/gold_rewrite/validate_broad_reasoning_sft_v1_4.py --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 60
```
