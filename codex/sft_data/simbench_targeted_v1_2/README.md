# PyChrono SimBench-Targeted SFT v1.2

This directory contains SFT records designed to improve SimBench-style PyChrono code generation, modification, and repair. It is not just a directory-format conversion.

Main file:

- `pychrono_simbench_targeted_sft_v1_2.jsonl`

Companion files:

- `scripts/`: extracted unique runnable assistant programs used for validation.
- `pychrono_simbench_targeted_sft_v1_2_summary.json`: generation summary.
- `pychrono_simbench_targeted_sft_v1_2_validation.json`: compile/run validation summary.

Dataset shape:

- 129 SFT records.
- 43 `simbench_multiturn_code` records.
- 43 `simbench_code_modify` records.
- 43 `simbench_code_repair` records.
- 215 assistant turns with complete Python code.
- 82 unique runnable scripts extracted from assistant answers.

Why this targets SimBench behavior:

- The multi-turn records train the model to preserve an existing working PyChrono script, then update it under new requirements, then repair a regression.
- The modification records train second-turn code editing with the previous full script in context.
- The repair records train full-script correction for common scoring failures: lost `--no-vis`, broken visualization, and spring visuals accidentally represented as non-spring shapes.
- Every assistant code answer is a complete runnable Python program, not a patch fragment.
- Assistant answers use compact `<think>` plans with 5 steps and exactly one fenced Python block for easy extraction.

Validation:

- JSONL records: 129.
- Assistant Python blocks compiled: 215/215.
- Unique extracted scripts run with `--no-vis --duration 0.2`: 82/82.
- Duplicate user prompt buckets: 0.
- Failed checks: 0.

Regenerate:

```bash
python3 codex/sft_data/gold_rewrite/build_simbench_targeted_sft_v1_2.py
```

Validate:

```bash
conda run -n chrono python codex/sft_data/gold_rewrite/validate_simbench_targeted_sft_v1_2.py --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 60
```
