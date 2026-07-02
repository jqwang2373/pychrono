# Manual fix pass3: source path corrections

- Target JSONL: `codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.jsonl`
- Backup before pass3: `codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.before_pass3.jsonl`
- Changed records: 19

| line | id | old source_file | new source_file |
|---:|---|---|---|
| 3375 | pychrono_manual_gold_v2_000503_01_api2nl_weak | `codex/exudyn_ports/ports/tcpip_pychrono_matlab.py` | `codex/exudyn_ports/ports/tcpip_exudyn_matlab.py` |
| 3376 | pychrono_manual_gold_v2_000503_02_api2nl_precise | `codex/exudyn_ports/ports/tcpip_pychrono_matlab.py` | `codex/exudyn_ports/ports/tcpip_exudyn_matlab.py` |
| 3377 | pychrono_manual_gold_v2_000503_03_nl2api_weak | `codex/exudyn_ports/ports/tcpip_pychrono_matlab.py` | `codex/exudyn_ports/ports/tcpip_exudyn_matlab.py` |
| 3378 | pychrono_manual_gold_v2_000503_04_nl2api_precise | `codex/exudyn_ports/ports/tcpip_pychrono_matlab.py` | `codex/exudyn_ports/ports/tcpip_exudyn_matlab.py` |
| 3379 | pychrono_manual_gold_v2_000503_05_nl2code_weak | `codex/exudyn_ports/ports/tcpip_pychrono_matlab.py` | `codex/exudyn_ports/ports/tcpip_exudyn_matlab.py` |
| 3380 | pychrono_manual_gold_v2_000503_06_nl2code_precise | `codex/exudyn_ports/ports/tcpip_pychrono_matlab.py` | `codex/exudyn_ports/ports/tcpip_exudyn_matlab.py` |
| 3381 | pychrono_manual_gold_v2_000503_07_repair_mixed | `codex/exudyn_ports/ports/tcpip_pychrono_matlab.py` | `codex/exudyn_ports/ports/tcpip_exudyn_matlab.py` |
| 3424 | pychrono_manual_gold_v2_000510_01_api2nl_weak | `codex/exudyn_ports/ports/x_pychrono_config_special.py` | `codex/exudyn_ports/ports/x_exudyn_config_special.py` |
| 3425 | pychrono_manual_gold_v2_000510_02_api2nl_precise | `codex/exudyn_ports/ports/x_pychrono_config_special.py` | `codex/exudyn_ports/ports/x_exudyn_config_special.py` |
| 3426 | pychrono_manual_gold_v2_000510_03_nl2api_weak | `codex/exudyn_ports/ports/x_pychrono_config_special.py` | `codex/exudyn_ports/ports/x_exudyn_config_special.py` |
| 3427 | pychrono_manual_gold_v2_000510_04_nl2api_precise | `codex/exudyn_ports/ports/x_pychrono_config_special.py` | `codex/exudyn_ports/ports/x_exudyn_config_special.py` |
| 3428 | pychrono_manual_gold_v2_000510_05_nl2code_weak | `codex/exudyn_ports/ports/x_pychrono_config_special.py` | `codex/exudyn_ports/ports/x_exudyn_config_special.py` |
| 3429 | pychrono_manual_gold_v2_000510_06_nl2code_precise | `codex/exudyn_ports/ports/x_pychrono_config_special.py` | `codex/exudyn_ports/ports/x_exudyn_config_special.py` |
| 3430 | pychrono_manual_gold_v2_000510_07_repair_mixed | `codex/exudyn_ports/ports/x_pychrono_config_special.py` | `codex/exudyn_ports/ports/x_exudyn_config_special.py` |
| 3467 | pychrono_simbench_reasoning_v1_3_000010_multiturn_multi_link_pendulum_turn01 | `mbs/double_pendulum/double_pendulum.py` | `mbs/double_pendulum/double-pendulum.py` |
| 3468 | pychrono_simbench_reasoning_v1_3_000010_multiturn_multi_link_pendulum_turn02 | `mbs/double_pendulum/double_pendulum.py` | `mbs/double_pendulum/double-pendulum.py` |
| 3469 | pychrono_simbench_reasoning_v1_3_000010_multiturn_multi_link_pendulum_turn03 | `mbs/double_pendulum/double_pendulum.py` | `mbs/double_pendulum/double-pendulum.py` |
| 3470 | pychrono_simbench_reasoning_v1_3_000011_modify_multi_link_pendulum | `mbs/double_pendulum/double_pendulum.py` | `mbs/double_pendulum/double-pendulum.py` |
| 3471 | pychrono_simbench_reasoning_v1_3_000012_repair_multi_link_pendulum | `mbs/double_pendulum/double_pendulum.py` | `mbs/double_pendulum/double-pendulum.py` |
