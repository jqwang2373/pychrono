# PyChrono SimBench-Style v1.1 Export

This export reshapes the validated PyChrono gold rewrite v1.1 corpus into the SimBench-style multi-turn format.

Files:

- `demo_data/<scenario>/input1.txt`, `input2.txt`, `input3.txt`: three turn instructions.
- `demo_data/<scenario>/truth1.py`, `truth2.py`, `truth3.py`: ground-truth scripts for each turn.
- `demo_data/<scenario>/pyinput2.py`, `pyinput3.py`: prior-turn code provided to modification turns.
- `demo_data/<scenario>/output1.json`, `output2.json`, `output3.json`: instruction/input/output records with fenced Python output.
- `output_conversion/pychrono_gold_rewrite_v1_1_<scenario>_conversation.json`: SimBench-style conversation record with `instruction`, `input`, `output`, `system`, and two-turn `history`.
- `simbench_v1_1_summary.json`: export summary.
- `simbench_v1_1_validation_summary.json`: validation summary.

Validation:

- Scenarios: 43.
- Turns per scenario: 3.
- Equivalent records: 129.
- `truth*.py` compile: 129/129.
- `output*.json` Python blocks compile: 129/129.
- `truth*.py --no-vis --duration 0.2`: 129/129 run successfully.

The source dataset remains `codex/sft_data/gold_rewrite/pychrono_sft_gold_rewrite_v1_1_all.jsonl`.
