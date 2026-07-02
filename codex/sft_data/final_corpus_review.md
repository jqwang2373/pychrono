# Final PyChrono SFT Corpus Review

Status: finalized.

This review covers the consolidated corpus built from `batch_001_final_quality.jsonl` through `batch_024_final_quality.jsonl`.

Coverage evidence:

- Fresh skeleton command: repo-wide skeleton builder over `mbs`, `fea`, `vehicle`, `robotics`, `ros`, `sensor`, and `codex/meaningful_demos`, written to `codex/sft_data/pychrono_sft_skeleton_fresh.jsonl`.
- Fresh skeleton result: 3024 skeleton records from 432 source files.
- Normalized coverage result: 432/432 fresh skeleton sources are covered by finalized records.
- Finalized source labels after global filtering: 475.

Batch evidence:

- Finalized batches: 24.
- Per-batch final validation reports found: 24/24.
- Per-batch final report rows: 3451.
- Per-batch final code records: 986.
- Per-batch final failures: 0 compile failures, 0 no-vis run failures.

Global quality screen:

- Input records: 3451.
- Output records: 3451.
- Removed records: 0.
- Cross-batch duplicate repair: `pychrono_manual_gold_v2_000264_03_nl2api_weak` was rewritten to ask for a 2D ANCF cable sag solve with a slope-clamped root and gravity-loaded free end, preserving the full per-demo task mix.
- Duplicate user prompts after filtering: 0.
- Duplicate assistant answers after filtering: 0.
- Duplicate think blocks after filtering: 0.
- Duplicate code blocks after filtering: 0.
- Missing think blocks: 0.
- Missing `--no-vis` in code records: 0.
- Prohibited provenance keyword hits: 0.

Final corpus counts:

- Records: 3451.
- Runnable code records: 986.
- Source labels: 475.
- Families: `api2nl=986`, `nl2api=986`, `nl2code=986`, `repair=493`.
- Prompt strengths: `weak=1479`, `precise=1479`, `mixed=493`.

Final validator:

- Command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/pychrono_sft_final_quality.jsonl --out-dir codex/sft_data/validation_final_quality --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Result: 3451/3451 records OK.
- Code extraction: 986/986 code records found.
- Compile: 986/986 compiled.
- No-vis run: 986/986 run attempts succeeded.
- Failed: 0.
- Skipped run: 0.

Final artifacts:

- `codex/sft_data/pychrono_sft_final_quality.jsonl`
- `codex/sft_data/pychrono_sft_final_quality_summary.json`
- `codex/sft_data/build_final_corpus_quality.py`
- `codex/sft_data/validation_final_quality/validation_report.jsonl`
- `codex/sft_data/pychrono_sft_skeleton_fresh.jsonl`

Quality interpretation:

- Each accepted batch was manually curated around the source mechanism rather than expanded from a single generic template.
- Code-generation records are extractable as one Python block, compile, and provide a `--no-vis` path.
- Physical bodies are given visible shapes in generated code; spring-like mechanisms use native coil visuals such as `ChVisualShapeSpring` rather than straight rods.
- Non-mechanism examples such as test runners, reference banks, HDF5 checks, ROS handler graphs, and workflow scripts are represented as standalone PyChrono replay scenes with explicit diagnostics instead of pretending they are unrelated dynamics.
