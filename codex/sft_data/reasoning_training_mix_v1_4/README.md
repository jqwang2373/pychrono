# PyChrono Reasoning Training Mix v1.4

This is the combined reasoning SFT mix: broad PyChrono coverage plus SimBench-style multi-turn/edit/repair behavior.

Main file:

- `pychrono_reasoning_training_mix_v1_4.jsonl`

Inputs:

- `../reasoning_upgrade_v1_4/pychrono_sft_final_quality_reasoning_v1_4.jsonl`
- `../simbench_reasoning_v1_3/pychrono_simbench_reasoning_sft_v1_3.jsonl`

Dataset shape:

- 3580 records.
- 3666 assistant turns.
- 3666 `<think>` blocks.
- 1201 Python code blocks.
- 989 unique Python code blocks.

Families:

- 986 `api2nl`.
- 986 `nl2api`.
- 986 `nl2code`.
- 493 `repair`.
- 43 `simbench_multiturn_code`.
- 43 `simbench_code_modify`.
- 43 `simbench_code_repair`.

Quality notes:

- All assistant `<think>` blocks pass the strict reasoning check.
- All Python code blocks compile in the combined static validation.
- Broad corpus code was separately run no-vis: 986/986.
- SimBench reasoning code was separately run no-vis: 82/82.
- Duplicate assistant message buckets: 0.
- Duplicate user prompt buckets: 43, expected from shared first-turn prompts between broad and SimBench multi-turn records.
- Shared code blocks between groups: 79.
- Shared think blocks between groups: 0.

Regenerate:

```bash
python3 codex/sft_data/gold_rewrite/build_reasoning_training_mix_v1_4.py
```

Validate statically:

```bash
python3 codex/sft_data/gold_rewrite/validate_broad_reasoning_sft_v1_4.py --dataset codex/sft_data/reasoning_training_mix_v1_4/pychrono_reasoning_training_mix_v1_4.jsonl --skip-source-hash-check
```
