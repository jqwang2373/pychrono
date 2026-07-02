# Manual second review code follow-up - batch493 singleturn SimBench34

- Target: `pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.jsonl`
- Scope: follow-up to read-only code review for validation/fallback overclaims.

## Findings Fixed

- F2: JSON-built HMMWV tire fallback could print a requested Pac02 JSON name while active tires were fallback TMEASY.
- F3: Highway terrain fallback could print `terrain=Highway_mesh` even when the fallback was a flat patch.
- F4: UAZBUS and FEDA PAC02 fallback diagnostics could print `tire=PAC02` even when active tires were TMEASY fallback.
- F5: FEA TetGen contact code could continue after zero TetGen blocks and still describe boundary contact as active.
- F6: Sensor no-vis code reported actual sensor/filter counts even though the no-vis path intentionally skips sensor renderer creation.

## Line Groups

- line 472: `pychrono_manual_gold_v2_000068_03_nl2api_weak` (`vehicle/misc/wheeled_json.py`) -> json tire count label, json tire reasoning fallback, requested tire json label
- line 473: `pychrono_manual_gold_v2_000068_04_nl2api_precise` (`vehicle/misc/wheeled_json.py`) -> json tire count label, json tire reasoning fallback, requested tire json label
- line 474: `pychrono_manual_gold_v2_000068_05_nl2code_weak` (`vehicle/misc/wheeled_json.py`) -> json tire count label, json tire reasoning fallback, requested tire json label
- line 475: `pychrono_manual_gold_v2_000068_06_nl2code_precise` (`vehicle/misc/wheeled_json.py`) -> json tire count label, json tire reasoning fallback, requested tire json label
- line 500: `pychrono_manual_gold_v2_000072_03_nl2api_weak` (`vehicle/terrains/rigid_highway.py`) -> highway terrain label reflects fallback
- line 501: `pychrono_manual_gold_v2_000072_04_nl2api_precise` (`vehicle/terrains/rigid_highway.py`) -> highway terrain label reflects fallback
- line 502: `pychrono_manual_gold_v2_000072_05_nl2code_weak` (`vehicle/terrains/rigid_highway.py`) -> highway terrain label reflects fallback
- line 503: `pychrono_manual_gold_v2_000072_06_nl2code_precise` (`vehicle/terrains/rigid_highway.py`) -> highway terrain label reflects fallback
- line 507: `pychrono_manual_gold_v2_000073_03_nl2api_weak` (`vehicle/uazbus/uazbus.py`) -> uaz active tire diagnostic, uaz requested/fallback tire reasoning, uaz tire visual fallback wording
- line 508: `pychrono_manual_gold_v2_000073_04_nl2api_precise` (`vehicle/uazbus/uazbus.py`) -> uaz active tire diagnostic, uaz requested/fallback tire reasoning, uaz tire visual fallback wording
- line 509: `pychrono_manual_gold_v2_000073_05_nl2code_weak` (`vehicle/uazbus/uazbus.py`) -> uaz active tire diagnostic, uaz requested/fallback tire reasoning, uaz tire visual fallback wording
- line 510: `pychrono_manual_gold_v2_000073_06_nl2code_precise` (`vehicle/uazbus/uazbus.py`) -> uaz active tire diagnostic, uaz requested/fallback tire reasoning, uaz tire visual fallback wording
- line 542: `pychrono_manual_gold_v2_000078_03_nl2api_weak` (`vehicle/feda/demo_VEH_FEDA.py`) -> feda active tire diagnostic, feda requested/fallback tire reasoning, feda tire visual fallback wording
- line 543: `pychrono_manual_gold_v2_000078_04_nl2api_precise` (`vehicle/feda/demo_VEH_FEDA.py`) -> feda active tire diagnostic, feda requested/fallback tire reasoning, feda tire visual fallback wording
- line 544: `pychrono_manual_gold_v2_000078_05_nl2code_weak` (`vehicle/feda/demo_VEH_FEDA.py`) -> feda active tire diagnostic, feda requested/fallback tire reasoning, feda tire visual fallback wording
- line 545: `pychrono_manual_gold_v2_000078_06_nl2code_precise` (`vehicle/feda/demo_VEH_FEDA.py`) -> feda active tire diagnostic, feda requested/fallback tire reasoning, feda tire visual fallback wording
- line 612: `pychrono_manual_gold_v2_000088_03_nl2api_weak` (`fea/misc/contacts.py`) -> tetgen contact active diagnostic, tetgen load failure cannot silently pass, tetgen reasoning requires loaded blocks
- line 613: `pychrono_manual_gold_v2_000088_04_nl2api_precise` (`fea/misc/contacts.py`) -> tetgen contact active diagnostic, tetgen load failure cannot silently pass, tetgen reasoning requires loaded blocks
- line 614: `pychrono_manual_gold_v2_000088_05_nl2code_weak` (`fea/misc/contacts.py`) -> tetgen contact active diagnostic, tetgen load failure cannot silently pass, tetgen reasoning requires loaded blocks
- line 615: `pychrono_manual_gold_v2_000088_06_nl2code_precise` (`fea/misc/contacts.py`) -> tetgen contact active diagnostic, tetgen load failure cannot silently pass, tetgen reasoning requires loaded blocks
- line 2131: `pychrono_manual_gold_v2_000305_03_nl2api_weak` (`sensor/models/camera.py`) -> camera no-vis expected sensor counts
- line 2132: `pychrono_manual_gold_v2_000305_04_nl2api_precise` (`sensor/models/camera.py`) -> camera no-vis expected sensor counts
- line 2133: `pychrono_manual_gold_v2_000305_05_nl2code_weak` (`sensor/models/camera.py`) -> camera no-vis expected sensor counts
- line 2134: `pychrono_manual_gold_v2_000305_06_nl2code_precise` (`sensor/models/camera.py`) -> camera no-vis expected sensor counts
- line 2138: `pychrono_manual_gold_v2_000306_03_nl2api_weak` (`sensor/models/lidar.py`) -> lidar no-vis expected sensor counts
- line 2139: `pychrono_manual_gold_v2_000306_04_nl2api_precise` (`sensor/models/lidar.py`) -> lidar no-vis expected sensor counts
- line 2140: `pychrono_manual_gold_v2_000306_05_nl2code_weak` (`sensor/models/lidar.py`) -> lidar no-vis expected sensor counts
- line 2141: `pychrono_manual_gold_v2_000306_06_nl2code_precise` (`sensor/models/lidar.py`) -> lidar no-vis expected sensor counts
- line 2145: `pychrono_manual_gold_v2_000307_03_nl2api_weak` (`sensor/misc/vehicle_sens.py`) -> vehicle sensor no-vis expected sensor counts
- line 2146: `pychrono_manual_gold_v2_000307_04_nl2api_precise` (`sensor/misc/vehicle_sens.py`) -> vehicle sensor no-vis expected sensor counts
- line 2147: `pychrono_manual_gold_v2_000307_05_nl2code_weak` (`sensor/misc/vehicle_sens.py`) -> vehicle sensor no-vis expected sensor counts
- line 2148: `pychrono_manual_gold_v2_000307_06_nl2code_precise` (`sensor/misc/vehicle_sens.py`) -> vehicle sensor no-vis expected sensor counts
