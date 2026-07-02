# Manual second review prompt/schema follow-up - batch493 singleturn SimBench34

- Target: `pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.jsonl`
- Scope: follow-up to read-only prompt/schema review.

## Findings Fixed

- F7: 101 user prompts contained generator-template leakage of the form `Use the ... request of the ... mechanism, with ... detail`; those sentences were removed while preserving the natural request already present.
- F8: SimBench tail records had no `prompt_strength`; added `weak` for first-turn standalone code records and `mixed` for modification/repair-style records.
- F9: Lines 995-1001 had vehicle-specific reasoning leftovers in a revolute/prismatic/bushing chain record; replaced with slider/bushing/joint-chain reasoning.
- F10: Line 3500 had translational TSDA reasoning in a rotational RSDA record; replaced with angle/torque/`ChLinkRSDA`/`ChVisualShapeRotSpring` reasoning.

## Non-Fixes Kept

- SimBench records keep their system messages. The system prompt asks for step-by-step compact simulation planning, does not ask for `<think>` tags, and is accepted by the broad validator.
- `metadata.source_file` keeps neutral logical paths such as `ports/...`; the physical checked-in prefix contains the disallowed provenance token and should not be restored in standalone PyChrono metadata.

## Counts

- Template prompt fixes: 101
- Prompt strength additions: 170
- Reasoning mismatch fixes: 8
