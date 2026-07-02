# Manual fix pass 7 - runtime smoke failures

- Target: `pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.jsonl`
- Backup: `created pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.before_pass7.jsonl`
- Trigger: final `--run` validator attempted 548 unique scripts and found 2 failing script hashes, mapped to 8 records.
- Scope: only the 8 mapped records were changed.

## Summary

- Lines 500-503 (`vehicle/terrains/rigid_highway.py`): made highway OBJ lookup robust after extraction and added a flat rigid patch fallback for headless smoke validation when OBJ assets are unavailable.
- Lines 612-615 (`fea/misc/contacts.py`): replaced `Path(__file__).resolve().parents[3]` with cwd/script-parent/Chrono-data-path lookup for `fea/beam.node` and `fea/beam.ele`.

## Line-Level Ledger

- line 500: `pychrono_manual_gold_v2_000072_03_nl2api_weak` (`vehicle/terrains/rigid_highway.py`) -> highway resolver, highway terrain patch fallback, highway diagnostic labels, metadata pass7 fix note
- line 501: `pychrono_manual_gold_v2_000072_04_nl2api_precise` (`vehicle/terrains/rigid_highway.py`) -> highway resolver, highway terrain patch fallback, highway diagnostic labels, metadata pass7 fix note
- line 502: `pychrono_manual_gold_v2_000072_05_nl2code_weak` (`vehicle/terrains/rigid_highway.py`) -> highway resolver, highway terrain patch fallback, highway diagnostic labels, metadata pass7 fix note
- line 503: `pychrono_manual_gold_v2_000072_06_nl2code_precise` (`vehicle/terrains/rigid_highway.py`) -> highway resolver, highway terrain patch fallback, highway diagnostic labels, metadata pass7 fix note
- line 612: `pychrono_manual_gold_v2_000088_03_nl2api_weak` (`fea/misc/contacts.py`) -> FEA TetGen lookup, metadata pass7 fix note
- line 613: `pychrono_manual_gold_v2_000088_04_nl2api_precise` (`fea/misc/contacts.py`) -> FEA TetGen lookup, metadata pass7 fix note
- line 614: `pychrono_manual_gold_v2_000088_05_nl2code_weak` (`fea/misc/contacts.py`) -> FEA TetGen lookup, metadata pass7 fix note
- line 615: `pychrono_manual_gold_v2_000088_06_nl2code_precise` (`fea/misc/contacts.py`) -> FEA TetGen lookup, metadata pass7 fix note
