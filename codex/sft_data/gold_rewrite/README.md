# PyChrono Gold Rewrite Corpus

This directory is a higher-quality rewrite layer on top of the validated broad corpus.

Goal:

- Keep the same user prompt when possible.
- Rewrite the assistant answer in a stronger teaching/code style.
- Use the local PyChrono source and already validated constants as truth.
- Keep `<think>` as a compact simulation-construction plan, not a long reasoning trace.
- Preserve complete runnable Python code for `nl2code`.
- For `nl2api`, return both an API object graph and a fenced Python API usage sketch.
- Mark precise regenerated code records with `RECORD_VARIANT = "precise"`.
- Require every physical body to have visualization.
- Render springs with `ChVisualShapeSpring`, not rods.
- Keep `--no-vis`, `--duration`, and `--step`.
- Validate every batch by extracting Python, compiling, and running `--no-vis --duration 0.2`.
- For v1.1, diversify API/NL wrapper prompts and avoid object-graph-only `nl2api` records.
- For v1.1, make NL2API usage sketches show actual body color calls and colored spring coil objects.

Batch policy:

- Start with small mechanism-heavy batches.
- Prefer clean physical mechanisms over workflow-only records.
- First pass focuses on `nl2code`.
- Later passes can add `nl2api`, API2NL, and repair once the code style is stable.

Style target:

- Natural user-facing answer.
- Short 5-7 step `<think>` with equations/API/verification.
- Clean named functions: `build_system`, `simulate`, `print_diagnostics`, `run_visual`, `main`.
- Code comments only where they clarify a non-obvious PyChrono or physics choice.
- A short explanation after the code.
- `nl2api` answers should be useful to a PyChrono user: the object graph explains the structure, and the Python sketch shows the API call pattern. Do not ship object-graph-only `nl2api` records.

Teacher-reference quality pass:

- For each selected prompt, first draft a high-quality teacher-style answer shape for the same user request.
- Use that draft only as a style and structure reference.
- Correct the final answer against local PyChrono APIs, local source constants, and runnable validation.
- Reject or rewrite any code that does not compile, does not support `--no-vis`, or loses body/spring visualization.
- Reject or rewrite `nl2api` records if the JSON block cannot parse or the Python usage sketch does not compile.

Current export:

- `pychrono_sft_gold_rewrite_v1_1_all.jsonl`: 258 records.
- `pychrono_sft_gold_rewrite_v1_1.jsonl`: 86 runnable `nl2code` records.
- `quality_audit_v1_1_report.jsonl`: strict per-record quality audit for all 258 records.
- `validation_gold_rewrite_v1_1/validation_report.jsonl`: compile/run validation for all 86 code records.
- `nl2api`: 86 records with JSON object graphs and compiling Python API usage sketches.
- Precise `nl2code` coverage: 43/43 code sources.

v1.1 improvements:

- API2NL wrapper prompt buckets: 25, max reuse 9.
- NL2API wrapper prompt buckets: 84, max reuse 2.
- Old API/NL wrapper template hits: 0.
- Local-demo wording hits: 0.
- NL2API raw `# visual:` comment leftovers: 0.
- Strict audit: 258/258 pass.
- Code validation: 86/86 compile and run with `--no-vis --duration 0.2`.

SimBench-style export:

- `../simbench_v1_1`: 43 multi-turn scenarios, 3 turns each.
- `../simbench_v1_1/demo_data`: SimBench-like `input*.txt`, `truth*.py`, `pyinput*.py`, and `output*.json` folders.
- `../simbench_v1_1/output_conversion`: SimBench-like `instruction/input/output/system/history` conversation JSON files.
- Validation: 129/129 `truth*.py` compile, 129/129 `output*.json` Python blocks compile, and 129/129 no-vis runs pass.

SimBench-targeted SFT export:

- `../simbench_targeted_v1_2/pychrono_simbench_targeted_sft_v1_2.jsonl`: actual SFT training data for SimBench-style generation, follow-up modification, and repair.
- Families: 43 `simbench_multiturn_code`, 43 `simbench_code_modify`, and 43 `simbench_code_repair` records.
- Validation: 215/215 assistant Python blocks compile, 82/82 unique extracted scripts run with `--no-vis --duration 0.2`, duplicate user prompt buckets 0.

SimBench reasoning SFT export:

- `../simbench_reasoning_v1_3/pychrono_simbench_reasoning_sft_v1_3.jsonl`: reasoning-focused SFT data with `<think>` simulation-construction plans plus complete runnable code.
- Families: 43 `simbench_multiturn_code`, 43 `simbench_code_modify`, and 43 `simbench_code_repair` records.
- Reasoning validation requires every assistant `<think>` to contain PyChrono API choices, physical/modeling language, and a governing relation or headless verification check.
- Validation: 215/215 reasoning checks pass, 215/215 assistant Python blocks compile, 82/82 unique extracted scripts run with `--no-vis --duration 0.2`, duplicate user prompt buckets 0.

Broad reasoning upgrade:

- `../reasoning_upgrade_v1_4/pychrono_sft_final_quality_reasoning_v1_4.jsonl`: upgraded broad 300+ demo corpus with stronger simulation-construction `<think>` blocks.
- Only `<think>` blocks changed; Python code hashes are preserved from `../pychrono_sft_final_quality.jsonl`.
- Validation: 3451/3451 reasoning checks pass, 986/986 assistant Python blocks compile, 986/986 unique scripts run with `--no-vis --duration 0.2`, duplicate assistant messages 0.

Reasoning training mix:

- `../reasoning_training_mix_v1_4/pychrono_reasoning_training_mix_v1_4.jsonl`: combined broad reasoning v1.4 plus SimBench reasoning v1.3.
- Records: 3580. Assistant turns: 3666. Python code blocks: 1201. Unique Python code blocks: 989.
- Validation: 3666/3666 reasoning checks pass and 1201/1201 Python blocks compile in the combined static validation.
