# Manual fix pass 1: batch493 singleturn simbench34

- Target: `codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.jsonl`
- Backup: `codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch493_singleturn_simbench34.before_pass1.jsonl`
- Changed records: 3330

| line | id | changes |
|---:|---|---|
| 1 | pychrono_manual_gold_v2_000001_01_api2nl_weak | expanded ports source_file |
| 2 | pychrono_manual_gold_v2_000001_02_api2nl_precise | expanded ports source_file |
| 3 | pychrono_manual_gold_v2_000001_03_nl2api_weak | expanded ports source_file |
| 4 | pychrono_manual_gold_v2_000001_04_nl2api_precise | expanded ports source_file |
| 5 | pychrono_manual_gold_v2_000001_05_nl2code_weak | expanded ports source_file |
| 6 | pychrono_manual_gold_v2_000001_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 7 | pychrono_manual_gold_v2_000001_07_repair_mixed | expanded ports source_file; user: replaced 'training example' |
| 8 | pychrono_manual_gold_v2_000002_01_api2nl_weak | expanded ports source_file |
| 9 | pychrono_manual_gold_v2_000002_02_api2nl_precise | expanded ports source_file |
| 10 | pychrono_manual_gold_v2_000002_03_nl2api_weak | expanded ports source_file |
| 11 | pychrono_manual_gold_v2_000002_04_nl2api_precise | expanded ports source_file |
| 12 | pychrono_manual_gold_v2_000002_05_nl2code_weak | expanded ports source_file |
| 13 | pychrono_manual_gold_v2_000002_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 14 | pychrono_manual_gold_v2_000002_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 15 | pychrono_manual_gold_v2_000003_01_api2nl_weak | expanded ports source_file |
| 16 | pychrono_manual_gold_v2_000003_02_api2nl_precise | expanded ports source_file |
| 17 | pychrono_manual_gold_v2_000003_03_nl2api_weak | expanded ports source_file |
| 18 | pychrono_manual_gold_v2_000003_04_nl2api_precise | expanded ports source_file |
| 19 | pychrono_manual_gold_v2_000003_05_nl2code_weak | expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 20 | pychrono_manual_gold_v2_000003_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 21 | pychrono_manual_gold_v2_000003_07_repair_mixed | expanded ports source_file; user: replaced 'training example' |
| 22 | pychrono_manual_gold_v2_000004_01_api2nl_weak | expanded ports source_file |
| 23 | pychrono_manual_gold_v2_000004_02_api2nl_precise | expanded ports source_file |
| 24 | pychrono_manual_gold_v2_000004_03_nl2api_weak | expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 25 | pychrono_manual_gold_v2_000004_04_nl2api_precise | expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 26 | pychrono_manual_gold_v2_000004_05_nl2code_weak | expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 27 | pychrono_manual_gold_v2_000004_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 28 | pychrono_manual_gold_v2_000004_07_repair_mixed | expanded ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant'; user: replaced 'training example' |
| 29 | pychrono_manual_gold_v2_000005_01_api2nl_weak | expanded ports source_file |
| 30 | pychrono_manual_gold_v2_000005_02_api2nl_precise | expanded ports source_file |
| 31 | pychrono_manual_gold_v2_000005_03_nl2api_weak | expanded ports source_file |
| 32 | pychrono_manual_gold_v2_000005_04_nl2api_precise | expanded ports source_file |
| 33 | pychrono_manual_gold_v2_000005_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 34 | pychrono_manual_gold_v2_000005_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 35 | pychrono_manual_gold_v2_000005_07_repair_mixed | expanded ports source_file; user: replaced 'training example' |
| 36 | pychrono_manual_gold_v2_000006_01_api2nl_weak | expanded ports source_file |
| 37 | pychrono_manual_gold_v2_000006_02_api2nl_precise | expanded ports source_file |
| 38 | pychrono_manual_gold_v2_000006_03_nl2api_weak | expanded ports source_file |
| 39 | pychrono_manual_gold_v2_000006_04_nl2api_precise | expanded ports source_file |
| 40 | pychrono_manual_gold_v2_000006_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 41 | pychrono_manual_gold_v2_000006_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 42 | pychrono_manual_gold_v2_000006_07_repair_mixed | expanded ports source_file; user: replaced 'training example' |
| 43 | pychrono_manual_gold_v2_000007_01_api2nl_weak | expanded ports source_file |
| 44 | pychrono_manual_gold_v2_000007_02_api2nl_precise | expanded ports source_file |
| 45 | pychrono_manual_gold_v2_000007_03_nl2api_weak | expanded ports source_file |
| 46 | pychrono_manual_gold_v2_000007_04_nl2api_precise | expanded ports source_file |
| 47 | pychrono_manual_gold_v2_000007_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 48 | pychrono_manual_gold_v2_000007_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 49 | pychrono_manual_gold_v2_000007_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 50 | pychrono_manual_gold_v2_000008_01_api2nl_weak | expanded ports source_file |
| 51 | pychrono_manual_gold_v2_000008_02_api2nl_precise | expanded ports source_file |
| 52 | pychrono_manual_gold_v2_000008_03_nl2api_weak | expanded ports source_file |
| 53 | pychrono_manual_gold_v2_000008_04_nl2api_precise | expanded ports source_file |
| 54 | pychrono_manual_gold_v2_000008_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 55 | pychrono_manual_gold_v2_000008_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 56 | pychrono_manual_gold_v2_000008_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 57 | pychrono_manual_gold_v2_000009_01_api2nl_weak | expanded ports source_file |
| 58 | pychrono_manual_gold_v2_000009_02_api2nl_precise | expanded ports source_file |
| 59 | pychrono_manual_gold_v2_000009_03_nl2api_weak | expanded ports source_file |
| 60 | pychrono_manual_gold_v2_000009_04_nl2api_precise | expanded ports source_file |
| 61 | pychrono_manual_gold_v2_000009_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 62 | pychrono_manual_gold_v2_000009_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 63 | pychrono_manual_gold_v2_000009_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 64 | pychrono_manual_gold_v2_000010_01_api2nl_weak | expanded ports source_file |
| 65 | pychrono_manual_gold_v2_000010_02_api2nl_precise | expanded ports source_file |
| 66 | pychrono_manual_gold_v2_000010_03_nl2api_weak | expanded ports source_file |
| 67 | pychrono_manual_gold_v2_000010_04_nl2api_precise | expanded ports source_file |
| 68 | pychrono_manual_gold_v2_000010_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 69 | pychrono_manual_gold_v2_000010_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 70 | pychrono_manual_gold_v2_000010_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 71 | pychrono_manual_gold_v2_000011_01_api2nl_weak | expanded ports source_file |
| 72 | pychrono_manual_gold_v2_000011_02_api2nl_precise | expanded ports source_file |
| 73 | pychrono_manual_gold_v2_000011_03_nl2api_weak | expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 74 | pychrono_manual_gold_v2_000011_04_nl2api_precise | expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 75 | pychrono_manual_gold_v2_000011_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 76 | pychrono_manual_gold_v2_000011_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'precise detail' |
| 77 | pychrono_manual_gold_v2_000011_07_repair_mixed | expanded ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant'; user: replaced user record wording |
| 78 | pychrono_manual_gold_v2_000012_01_api2nl_weak | expanded ports source_file |
| 79 | pychrono_manual_gold_v2_000012_02_api2nl_precise | expanded ports source_file |
| 80 | pychrono_manual_gold_v2_000012_03_nl2api_weak | expanded ports source_file |
| 81 | pychrono_manual_gold_v2_000012_04_nl2api_precise | expanded ports source_file |
| 82 | pychrono_manual_gold_v2_000012_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 83 | pychrono_manual_gold_v2_000012_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 84 | pychrono_manual_gold_v2_000012_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 85 | pychrono_manual_gold_v2_000013_01_api2nl_weak | fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py |
| 86 | pychrono_manual_gold_v2_000013_02_api2nl_precise | fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py |
| 87 | pychrono_manual_gold_v2_000013_03_nl2api_weak | fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py |
| 88 | pychrono_manual_gold_v2_000013_04_nl2api_precise | fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py |
| 89 | pychrono_manual_gold_v2_000013_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 90 | pychrono_manual_gold_v2_000013_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py |
| 91 | pychrono_manual_gold_v2_000013_07_repair_mixed | fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py |
| 92 | pychrono_manual_gold_v2_000014_01_api2nl_weak | expanded ports source_file |
| 93 | pychrono_manual_gold_v2_000014_02_api2nl_precise | expanded ports source_file |
| 94 | pychrono_manual_gold_v2_000014_03_nl2api_weak | expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 95 | pychrono_manual_gold_v2_000014_04_nl2api_precise | expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 96 | pychrono_manual_gold_v2_000014_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 97 | pychrono_manual_gold_v2_000014_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'precise detail' |
| 98 | pychrono_manual_gold_v2_000014_07_repair_mixed | expanded ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant' |
| 99 | pychrono_manual_gold_v2_000015_01_api2nl_weak | expanded ports source_file |
| 100 | pychrono_manual_gold_v2_000015_02_api2nl_precise | expanded ports source_file |
| 101 | pychrono_manual_gold_v2_000015_03_nl2api_weak | expanded ports source_file |
| 102 | pychrono_manual_gold_v2_000015_04_nl2api_precise | expanded ports source_file |
| 103 | pychrono_manual_gold_v2_000015_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 104 | pychrono_manual_gold_v2_000015_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 105 | pychrono_manual_gold_v2_000015_07_repair_mixed | expanded ports source_file; user: replaced 'training example' |
| 106 | pychrono_manual_gold_v2_000016_01_api2nl_weak | expanded ports source_file |
| 107 | pychrono_manual_gold_v2_000016_02_api2nl_precise | expanded ports source_file |
| 108 | pychrono_manual_gold_v2_000016_03_nl2api_weak | expanded ports source_file |
| 109 | pychrono_manual_gold_v2_000016_04_nl2api_precise | expanded ports source_file |
| 110 | pychrono_manual_gold_v2_000016_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 111 | pychrono_manual_gold_v2_000016_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 112 | pychrono_manual_gold_v2_000016_07_repair_mixed | expanded ports source_file |
| 113 | pychrono_manual_gold_v2_000017_01_api2nl_weak | expanded ports source_file |
| 114 | pychrono_manual_gold_v2_000017_02_api2nl_precise | expanded ports source_file |
| 115 | pychrono_manual_gold_v2_000017_03_nl2api_weak | expanded ports source_file |
| 116 | pychrono_manual_gold_v2_000017_04_nl2api_precise | expanded ports source_file |
| 117 | pychrono_manual_gold_v2_000017_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 118 | pychrono_manual_gold_v2_000017_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 119 | pychrono_manual_gold_v2_000017_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 120 | pychrono_manual_gold_v2_000018_01_api2nl_weak | expanded ports source_file |
| 121 | pychrono_manual_gold_v2_000018_02_api2nl_precise | expanded ports source_file |
| 122 | pychrono_manual_gold_v2_000018_03_nl2api_weak | expanded ports source_file |
| 123 | pychrono_manual_gold_v2_000018_04_nl2api_precise | expanded ports source_file |
| 124 | pychrono_manual_gold_v2_000018_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 125 | pychrono_manual_gold_v2_000018_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 126 | pychrono_manual_gold_v2_000018_07_repair_mixed | expanded ports source_file |
| 127 | pychrono_manual_gold_v2_000019_01_api2nl_weak | expanded ports source_file |
| 128 | pychrono_manual_gold_v2_000019_02_api2nl_precise | expanded ports source_file |
| 129 | pychrono_manual_gold_v2_000019_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 130 | pychrono_manual_gold_v2_000019_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 131 | pychrono_manual_gold_v2_000019_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 132 | pychrono_manual_gold_v2_000019_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'precise detail' |
| 133 | pychrono_manual_gold_v2_000019_07_repair_mixed | expanded ports source_file |
| 134 | pychrono_manual_gold_v2_000020_01_api2nl_weak | expanded ports source_file |
| 135 | pychrono_manual_gold_v2_000020_02_api2nl_precise | expanded ports source_file |
| 136 | pychrono_manual_gold_v2_000020_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 137 | pychrono_manual_gold_v2_000020_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 138 | pychrono_manual_gold_v2_000020_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 139 | pychrono_manual_gold_v2_000020_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 140 | pychrono_manual_gold_v2_000020_07_repair_mixed | expanded ports source_file |
| 143 | pychrono_manual_gold_v2_000021_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 144 | pychrono_manual_gold_v2_000021_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 145 | pychrono_manual_gold_v2_000021_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 146 | pychrono_manual_gold_v2_000021_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 147 | pychrono_manual_gold_v2_000021_07_repair_mixed | user: replaced user record wording |
| 150 | pychrono_manual_gold_v2_000022_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 151 | pychrono_manual_gold_v2_000022_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 152 | pychrono_manual_gold_v2_000022_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 153 | pychrono_manual_gold_v2_000022_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 157 | pychrono_manual_gold_v2_000023_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 158 | pychrono_manual_gold_v2_000023_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 159 | pychrono_manual_gold_v2_000023_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 160 | pychrono_manual_gold_v2_000023_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 164 | pychrono_manual_gold_v2_000024_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 165 | pychrono_manual_gold_v2_000024_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 166 | pychrono_manual_gold_v2_000024_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 167 | pychrono_manual_gold_v2_000024_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 171 | pychrono_manual_gold_v2_000025_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 172 | pychrono_manual_gold_v2_000025_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 173 | pychrono_manual_gold_v2_000025_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 174 | pychrono_manual_gold_v2_000025_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 178 | pychrono_manual_gold_v2_000026_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 179 | pychrono_manual_gold_v2_000026_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 180 | pychrono_manual_gold_v2_000026_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 181 | pychrono_manual_gold_v2_000026_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 185 | pychrono_manual_gold_v2_000027_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 186 | pychrono_manual_gold_v2_000027_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 187 | pychrono_manual_gold_v2_000027_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 188 | pychrono_manual_gold_v2_000027_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 192 | pychrono_manual_gold_v2_000028_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 193 | pychrono_manual_gold_v2_000028_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 194 | pychrono_manual_gold_v2_000028_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 195 | pychrono_manual_gold_v2_000028_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 199 | pychrono_manual_gold_v2_000029_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 200 | pychrono_manual_gold_v2_000029_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 201 | pychrono_manual_gold_v2_000029_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 202 | pychrono_manual_gold_v2_000029_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 206 | pychrono_manual_gold_v2_000030_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 207 | pychrono_manual_gold_v2_000030_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 208 | pychrono_manual_gold_v2_000030_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 209 | pychrono_manual_gold_v2_000030_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 213 | pychrono_manual_gold_v2_000031_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 214 | pychrono_manual_gold_v2_000031_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 215 | pychrono_manual_gold_v2_000031_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 216 | pychrono_manual_gold_v2_000031_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 220 | pychrono_manual_gold_v2_000032_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 221 | pychrono_manual_gold_v2_000032_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 222 | pychrono_manual_gold_v2_000032_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 223 | pychrono_manual_gold_v2_000032_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 227 | pychrono_manual_gold_v2_000033_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 228 | pychrono_manual_gold_v2_000033_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 229 | pychrono_manual_gold_v2_000033_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 230 | pychrono_manual_gold_v2_000033_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 234 | pychrono_manual_gold_v2_000034_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 235 | pychrono_manual_gold_v2_000034_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 236 | pychrono_manual_gold_v2_000034_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 237 | pychrono_manual_gold_v2_000034_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 241 | pychrono_manual_gold_v2_000035_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 242 | pychrono_manual_gold_v2_000035_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 243 | pychrono_manual_gold_v2_000035_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 244 | pychrono_manual_gold_v2_000035_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 248 | pychrono_manual_gold_v2_000036_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 249 | pychrono_manual_gold_v2_000036_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 250 | pychrono_manual_gold_v2_000036_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 251 | pychrono_manual_gold_v2_000036_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 255 | pychrono_manual_gold_v2_000037_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 256 | pychrono_manual_gold_v2_000037_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 257 | pychrono_manual_gold_v2_000037_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 258 | pychrono_manual_gold_v2_000037_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 262 | pychrono_manual_gold_v2_000038_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 263 | pychrono_manual_gold_v2_000038_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 264 | pychrono_manual_gold_v2_000038_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 265 | pychrono_manual_gold_v2_000038_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 269 | pychrono_manual_gold_v2_000039_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 270 | pychrono_manual_gold_v2_000039_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 271 | pychrono_manual_gold_v2_000039_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 272 | pychrono_manual_gold_v2_000039_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 276 | pychrono_manual_gold_v2_000040_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 277 | pychrono_manual_gold_v2_000040_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 278 | pychrono_manual_gold_v2_000040_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 279 | pychrono_manual_gold_v2_000040_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 283 | pychrono_manual_gold_v2_000041_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 284 | pychrono_manual_gold_v2_000041_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 285 | pychrono_manual_gold_v2_000041_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 286 | pychrono_manual_gold_v2_000041_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 290 | pychrono_manual_gold_v2_000042_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 291 | pychrono_manual_gold_v2_000042_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 292 | pychrono_manual_gold_v2_000042_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 293 | pychrono_manual_gold_v2_000042_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 297 | pychrono_manual_gold_v2_000043_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 298 | pychrono_manual_gold_v2_000043_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 299 | pychrono_manual_gold_v2_000043_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 300 | pychrono_manual_gold_v2_000043_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 304 | pychrono_manual_gold_v2_000044_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 305 | pychrono_manual_gold_v2_000044_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 306 | pychrono_manual_gold_v2_000044_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 307 | pychrono_manual_gold_v2_000044_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 311 | pychrono_manual_gold_v2_000045_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 312 | pychrono_manual_gold_v2_000045_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 313 | pychrono_manual_gold_v2_000045_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 314 | pychrono_manual_gold_v2_000045_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 318 | pychrono_manual_gold_v2_000046_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 319 | pychrono_manual_gold_v2_000046_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 320 | pychrono_manual_gold_v2_000046_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 321 | pychrono_manual_gold_v2_000046_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 325 | pychrono_manual_gold_v2_000047_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 326 | pychrono_manual_gold_v2_000047_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 327 | pychrono_manual_gold_v2_000047_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 328 | pychrono_manual_gold_v2_000047_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 332 | pychrono_manual_gold_v2_000048_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 333 | pychrono_manual_gold_v2_000048_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 334 | pychrono_manual_gold_v2_000048_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 335 | pychrono_manual_gold_v2_000048_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 339 | pychrono_manual_gold_v2_000049_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 340 | pychrono_manual_gold_v2_000049_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 341 | pychrono_manual_gold_v2_000049_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 342 | pychrono_manual_gold_v2_000049_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 346 | pychrono_manual_gold_v2_000050_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 347 | pychrono_manual_gold_v2_000050_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 348 | pychrono_manual_gold_v2_000050_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 349 | pychrono_manual_gold_v2_000050_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 353 | pychrono_manual_gold_v2_000051_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 354 | pychrono_manual_gold_v2_000051_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 355 | pychrono_manual_gold_v2_000051_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 356 | pychrono_manual_gold_v2_000051_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 360 | pychrono_manual_gold_v2_000052_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 361 | pychrono_manual_gold_v2_000052_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 362 | pychrono_manual_gold_v2_000052_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 363 | pychrono_manual_gold_v2_000052_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 367 | pychrono_manual_gold_v2_000053_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 368 | pychrono_manual_gold_v2_000053_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 369 | pychrono_manual_gold_v2_000053_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 370 | pychrono_manual_gold_v2_000053_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 374 | pychrono_manual_gold_v2_000054_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 375 | pychrono_manual_gold_v2_000054_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 376 | pychrono_manual_gold_v2_000054_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 377 | pychrono_manual_gold_v2_000054_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 381 | pychrono_manual_gold_v2_000055_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 382 | pychrono_manual_gold_v2_000055_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 383 | pychrono_manual_gold_v2_000055_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 384 | pychrono_manual_gold_v2_000055_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 388 | pychrono_manual_gold_v2_000056_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 389 | pychrono_manual_gold_v2_000056_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 390 | pychrono_manual_gold_v2_000056_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 391 | pychrono_manual_gold_v2_000056_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 395 | pychrono_manual_gold_v2_000057_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 396 | pychrono_manual_gold_v2_000057_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 397 | pychrono_manual_gold_v2_000057_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 398 | pychrono_manual_gold_v2_000057_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 402 | pychrono_manual_gold_v2_000058_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 403 | pychrono_manual_gold_v2_000058_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 404 | pychrono_manual_gold_v2_000058_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 405 | pychrono_manual_gold_v2_000058_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 409 | pychrono_manual_gold_v2_000059_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 410 | pychrono_manual_gold_v2_000059_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 411 | pychrono_manual_gold_v2_000059_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 412 | pychrono_manual_gold_v2_000059_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 416 | pychrono_manual_gold_v2_000060_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 417 | pychrono_manual_gold_v2_000060_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 418 | pychrono_manual_gold_v2_000060_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 419 | pychrono_manual_gold_v2_000060_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 423 | pychrono_manual_gold_v2_000061_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 424 | pychrono_manual_gold_v2_000061_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 425 | pychrono_manual_gold_v2_000061_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 426 | pychrono_manual_gold_v2_000061_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 430 | pychrono_manual_gold_v2_000062_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 431 | pychrono_manual_gold_v2_000062_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 432 | pychrono_manual_gold_v2_000062_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 433 | pychrono_manual_gold_v2_000062_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 437 | pychrono_manual_gold_v2_000063_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 438 | pychrono_manual_gold_v2_000063_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 439 | pychrono_manual_gold_v2_000063_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 440 | pychrono_manual_gold_v2_000063_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 441 | pychrono_manual_gold_v2_000063_07_repair_mixed | user: replaced user record wording |
| 442 | pychrono_manual_gold_v2_000064_01_api2nl_weak | user: replaced user record wording |
| 443 | pychrono_manual_gold_v2_000064_02_api2nl_precise | user: replaced user record wording |
| 444 | pychrono_manual_gold_v2_000064_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 445 | pychrono_manual_gold_v2_000064_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 446 | pychrono_manual_gold_v2_000064_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 447 | pychrono_manual_gold_v2_000064_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 448 | pychrono_manual_gold_v2_000064_07_repair_mixed | user: replaced 'training example' |
| 451 | pychrono_manual_gold_v2_000065_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 452 | pychrono_manual_gold_v2_000065_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 453 | pychrono_manual_gold_v2_000065_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 454 | pychrono_manual_gold_v2_000065_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 455 | pychrono_manual_gold_v2_000065_07_repair_mixed | user: replaced 'training example' |
| 458 | pychrono_manual_gold_v2_000066_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 459 | pychrono_manual_gold_v2_000066_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 460 | pychrono_manual_gold_v2_000066_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 461 | pychrono_manual_gold_v2_000066_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 465 | pychrono_manual_gold_v2_000067_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 466 | pychrono_manual_gold_v2_000067_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 467 | pychrono_manual_gold_v2_000067_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 468 | pychrono_manual_gold_v2_000067_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 469 | pychrono_manual_gold_v2_000067_07_repair_mixed | user: replaced user record wording |
| 472 | pychrono_manual_gold_v2_000068_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 473 | pychrono_manual_gold_v2_000068_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 474 | pychrono_manual_gold_v2_000068_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 475 | pychrono_manual_gold_v2_000068_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 476 | pychrono_manual_gold_v2_000068_07_repair_mixed | user: replaced user record wording |
| 479 | pychrono_manual_gold_v2_000069_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 480 | pychrono_manual_gold_v2_000069_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 481 | pychrono_manual_gold_v2_000069_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 482 | pychrono_manual_gold_v2_000069_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 483 | pychrono_manual_gold_v2_000069_07_repair_mixed | user: replaced user record wording |
| 486 | pychrono_manual_gold_v2_000070_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 487 | pychrono_manual_gold_v2_000070_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 488 | pychrono_manual_gold_v2_000070_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 489 | pychrono_manual_gold_v2_000070_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 490 | pychrono_manual_gold_v2_000070_07_repair_mixed | user: replaced user record wording |
| 493 | pychrono_manual_gold_v2_000071_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 494 | pychrono_manual_gold_v2_000071_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 495 | pychrono_manual_gold_v2_000071_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 496 | pychrono_manual_gold_v2_000071_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 497 | pychrono_manual_gold_v2_000071_07_repair_mixed | user: replaced user record wording |
| 500 | pychrono_manual_gold_v2_000072_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 501 | pychrono_manual_gold_v2_000072_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 502 | pychrono_manual_gold_v2_000072_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 503 | pychrono_manual_gold_v2_000072_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 507 | pychrono_manual_gold_v2_000073_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 508 | pychrono_manual_gold_v2_000073_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 509 | pychrono_manual_gold_v2_000073_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 510 | pychrono_manual_gold_v2_000073_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 511 | pychrono_manual_gold_v2_000073_07_repair_mixed | user: replaced user record wording |
| 514 | pychrono_manual_gold_v2_000074_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 515 | pychrono_manual_gold_v2_000074_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 516 | pychrono_manual_gold_v2_000074_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 517 | pychrono_manual_gold_v2_000074_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 518 | pychrono_manual_gold_v2_000074_07_repair_mixed | user: replaced user record wording |
| 521 | pychrono_manual_gold_v2_000075_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 522 | pychrono_manual_gold_v2_000075_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 523 | pychrono_manual_gold_v2_000075_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 524 | pychrono_manual_gold_v2_000075_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 525 | pychrono_manual_gold_v2_000075_07_repair_mixed | user: replaced user record wording |
| 528 | pychrono_manual_gold_v2_000076_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 529 | pychrono_manual_gold_v2_000076_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 530 | pychrono_manual_gold_v2_000076_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 531 | pychrono_manual_gold_v2_000076_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 532 | pychrono_manual_gold_v2_000076_07_repair_mixed | user: replaced user record wording |
| 535 | pychrono_manual_gold_v2_000077_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 536 | pychrono_manual_gold_v2_000077_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 537 | pychrono_manual_gold_v2_000077_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 538 | pychrono_manual_gold_v2_000077_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 542 | pychrono_manual_gold_v2_000078_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 543 | pychrono_manual_gold_v2_000078_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 544 | pychrono_manual_gold_v2_000078_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 545 | pychrono_manual_gold_v2_000078_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 546 | pychrono_manual_gold_v2_000078_07_repair_mixed | user: replaced 'training example' |
| 549 | pychrono_manual_gold_v2_000079_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 550 | pychrono_manual_gold_v2_000079_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 551 | pychrono_manual_gold_v2_000079_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 552 | pychrono_manual_gold_v2_000079_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 556 | pychrono_manual_gold_v2_000080_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 557 | pychrono_manual_gold_v2_000080_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 558 | pychrono_manual_gold_v2_000080_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 559 | pychrono_manual_gold_v2_000080_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 563 | pychrono_manual_gold_v2_000081_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 564 | pychrono_manual_gold_v2_000081_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 565 | pychrono_manual_gold_v2_000081_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 566 | pychrono_manual_gold_v2_000081_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 570 | pychrono_manual_gold_v2_000082_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 571 | pychrono_manual_gold_v2_000082_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 572 | pychrono_manual_gold_v2_000082_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 573 | pychrono_manual_gold_v2_000082_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 577 | pychrono_manual_gold_v2_000083_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 578 | pychrono_manual_gold_v2_000083_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 579 | pychrono_manual_gold_v2_000083_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 580 | pychrono_manual_gold_v2_000083_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 584 | pychrono_manual_gold_v2_000084_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 585 | pychrono_manual_gold_v2_000084_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 586 | pychrono_manual_gold_v2_000084_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 587 | pychrono_manual_gold_v2_000084_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 591 | pychrono_manual_gold_v2_000085_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 592 | pychrono_manual_gold_v2_000085_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 593 | pychrono_manual_gold_v2_000085_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 594 | pychrono_manual_gold_v2_000085_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 598 | pychrono_manual_gold_v2_000086_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 599 | pychrono_manual_gold_v2_000086_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 600 | pychrono_manual_gold_v2_000086_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 601 | pychrono_manual_gold_v2_000086_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 602 | pychrono_manual_gold_v2_000086_07_repair_mixed | user: replaced user record wording |
| 605 | pychrono_manual_gold_v2_000087_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 606 | pychrono_manual_gold_v2_000087_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 607 | pychrono_manual_gold_v2_000087_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 608 | pychrono_manual_gold_v2_000087_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 609 | pychrono_manual_gold_v2_000087_07_repair_mixed | user: replaced user record wording |
| 612 | pychrono_manual_gold_v2_000088_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 613 | pychrono_manual_gold_v2_000088_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 614 | pychrono_manual_gold_v2_000088_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 615 | pychrono_manual_gold_v2_000088_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 619 | pychrono_manual_gold_v2_000089_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 620 | pychrono_manual_gold_v2_000089_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 621 | pychrono_manual_gold_v2_000089_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 622 | pychrono_manual_gold_v2_000089_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 626 | pychrono_manual_gold_v2_000090_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 627 | pychrono_manual_gold_v2_000090_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 628 | pychrono_manual_gold_v2_000090_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 629 | pychrono_manual_gold_v2_000090_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 633 | pychrono_manual_gold_v2_000091_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 634 | pychrono_manual_gold_v2_000091_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 635 | pychrono_manual_gold_v2_000091_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 636 | pychrono_manual_gold_v2_000091_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 637 | pychrono_manual_gold_v2_000091_07_repair_mixed | user: replaced 'training example' |
| 640 | pychrono_manual_gold_v2_000092_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 641 | pychrono_manual_gold_v2_000092_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 642 | pychrono_manual_gold_v2_000092_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 643 | pychrono_manual_gold_v2_000092_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 647 | pychrono_manual_gold_v2_000093_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 648 | pychrono_manual_gold_v2_000093_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 649 | pychrono_manual_gold_v2_000093_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 650 | pychrono_manual_gold_v2_000093_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 654 | pychrono_manual_gold_v2_000094_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 655 | pychrono_manual_gold_v2_000094_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 656 | pychrono_manual_gold_v2_000094_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 657 | pychrono_manual_gold_v2_000094_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 658 | pychrono_manual_gold_v2_000094_07_repair_mixed | user: replaced user record wording |
| 661 | pychrono_manual_gold_v2_000095_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 662 | pychrono_manual_gold_v2_000095_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 663 | pychrono_manual_gold_v2_000095_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 664 | pychrono_manual_gold_v2_000095_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 665 | pychrono_manual_gold_v2_000095_07_repair_mixed | user: replaced 'training example' |
| 668 | pychrono_manual_gold_v2_000096_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 669 | pychrono_manual_gold_v2_000096_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 670 | pychrono_manual_gold_v2_000096_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 671 | pychrono_manual_gold_v2_000096_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 672 | pychrono_manual_gold_v2_000096_07_repair_mixed | user: replaced user record wording |
| 675 | pychrono_manual_gold_v2_000097_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 676 | pychrono_manual_gold_v2_000097_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 677 | pychrono_manual_gold_v2_000097_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 678 | pychrono_manual_gold_v2_000097_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 679 | pychrono_manual_gold_v2_000097_07_repair_mixed | user: replaced user record wording |
| 682 | pychrono_manual_gold_v2_000098_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 683 | pychrono_manual_gold_v2_000098_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 684 | pychrono_manual_gold_v2_000098_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 685 | pychrono_manual_gold_v2_000098_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 686 | pychrono_manual_gold_v2_000098_07_repair_mixed | user: replaced user record wording |
| 689 | pychrono_manual_gold_v2_000099_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 690 | pychrono_manual_gold_v2_000099_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 691 | pychrono_manual_gold_v2_000099_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 692 | pychrono_manual_gold_v2_000099_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 693 | pychrono_manual_gold_v2_000099_07_repair_mixed | user: replaced user record wording |
| 696 | pychrono_manual_gold_v2_000100_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 697 | pychrono_manual_gold_v2_000100_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 698 | pychrono_manual_gold_v2_000100_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 699 | pychrono_manual_gold_v2_000100_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 700 | pychrono_manual_gold_v2_000100_07_repair_mixed | user: replaced user record wording |
| 703 | pychrono_manual_gold_v2_000101_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 704 | pychrono_manual_gold_v2_000101_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 705 | pychrono_manual_gold_v2_000101_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 706 | pychrono_manual_gold_v2_000101_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 707 | pychrono_manual_gold_v2_000101_07_repair_mixed | user: replaced user record wording |
| 708 | pychrono_manual_gold_v2_000102_01_api2nl_weak | expanded ports source_file |
| 709 | pychrono_manual_gold_v2_000102_02_api2nl_precise | expanded ports source_file |
| 710 | pychrono_manual_gold_v2_000102_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 711 | pychrono_manual_gold_v2_000102_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 712 | pychrono_manual_gold_v2_000102_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 713 | pychrono_manual_gold_v2_000102_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 714 | pychrono_manual_gold_v2_000102_07_repair_mixed | expanded ports source_file |
| 715 | pychrono_manual_gold_v2_000103_01_api2nl_weak | expanded ports source_file |
| 716 | pychrono_manual_gold_v2_000103_02_api2nl_precise | expanded ports source_file |
| 717 | pychrono_manual_gold_v2_000103_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 718 | pychrono_manual_gold_v2_000103_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 719 | pychrono_manual_gold_v2_000103_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 720 | pychrono_manual_gold_v2_000103_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 721 | pychrono_manual_gold_v2_000103_07_repair_mixed | expanded ports source_file |
| 722 | pychrono_manual_gold_v2_000104_01_api2nl_weak | expanded ports source_file |
| 723 | pychrono_manual_gold_v2_000104_02_api2nl_precise | expanded ports source_file |
| 724 | pychrono_manual_gold_v2_000104_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 725 | pychrono_manual_gold_v2_000104_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 726 | pychrono_manual_gold_v2_000104_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 727 | pychrono_manual_gold_v2_000104_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 728 | pychrono_manual_gold_v2_000104_07_repair_mixed | expanded ports source_file |
| 729 | pychrono_manual_gold_v2_000105_01_api2nl_weak | expanded ports source_file |
| 730 | pychrono_manual_gold_v2_000105_02_api2nl_precise | expanded ports source_file |
| 731 | pychrono_manual_gold_v2_000105_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 732 | pychrono_manual_gold_v2_000105_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 733 | pychrono_manual_gold_v2_000105_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 734 | pychrono_manual_gold_v2_000105_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 735 | pychrono_manual_gold_v2_000105_07_repair_mixed | expanded ports source_file |
| 736 | pychrono_manual_gold_v2_000106_01_api2nl_weak | expanded ports source_file |
| 737 | pychrono_manual_gold_v2_000106_02_api2nl_precise | expanded ports source_file |
| 738 | pychrono_manual_gold_v2_000106_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 739 | pychrono_manual_gold_v2_000106_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 740 | pychrono_manual_gold_v2_000106_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 741 | pychrono_manual_gold_v2_000106_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 742 | pychrono_manual_gold_v2_000106_07_repair_mixed | expanded ports source_file |
| 743 | pychrono_manual_gold_v2_000107_01_api2nl_weak | expanded ports source_file |
| 744 | pychrono_manual_gold_v2_000107_02_api2nl_precise | expanded ports source_file |
| 745 | pychrono_manual_gold_v2_000107_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 746 | pychrono_manual_gold_v2_000107_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 747 | pychrono_manual_gold_v2_000107_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 748 | pychrono_manual_gold_v2_000107_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 749 | pychrono_manual_gold_v2_000107_07_repair_mixed | expanded ports source_file |
| 750 | pychrono_manual_gold_v2_000108_01_api2nl_weak | expanded ports source_file |
| 751 | pychrono_manual_gold_v2_000108_02_api2nl_precise | expanded ports source_file |
| 752 | pychrono_manual_gold_v2_000108_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 753 | pychrono_manual_gold_v2_000108_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 754 | pychrono_manual_gold_v2_000108_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 755 | pychrono_manual_gold_v2_000108_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 756 | pychrono_manual_gold_v2_000108_07_repair_mixed | expanded ports source_file |
| 757 | pychrono_manual_gold_v2_000109_01_api2nl_weak | expanded ports source_file |
| 758 | pychrono_manual_gold_v2_000109_02_api2nl_precise | expanded ports source_file |
| 759 | pychrono_manual_gold_v2_000109_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 760 | pychrono_manual_gold_v2_000109_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 761 | pychrono_manual_gold_v2_000109_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 762 | pychrono_manual_gold_v2_000109_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 763 | pychrono_manual_gold_v2_000109_07_repair_mixed | expanded ports source_file |
| 764 | pychrono_manual_gold_v2_000110_01_api2nl_weak | expanded ports source_file |
| 765 | pychrono_manual_gold_v2_000110_02_api2nl_precise | expanded ports source_file |
| 766 | pychrono_manual_gold_v2_000110_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 767 | pychrono_manual_gold_v2_000110_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 768 | pychrono_manual_gold_v2_000110_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 769 | pychrono_manual_gold_v2_000110_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 770 | pychrono_manual_gold_v2_000110_07_repair_mixed | expanded ports source_file |
| 771 | pychrono_manual_gold_v2_000111_01_api2nl_weak | expanded ports source_file |
| 772 | pychrono_manual_gold_v2_000111_02_api2nl_precise | expanded ports source_file |
| 773 | pychrono_manual_gold_v2_000111_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 774 | pychrono_manual_gold_v2_000111_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 775 | pychrono_manual_gold_v2_000111_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 776 | pychrono_manual_gold_v2_000111_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 777 | pychrono_manual_gold_v2_000111_07_repair_mixed | expanded ports source_file |
| 778 | pychrono_manual_gold_v2_000112_01_api2nl_weak | expanded ports source_file |
| 779 | pychrono_manual_gold_v2_000112_02_api2nl_precise | expanded ports source_file |
| 780 | pychrono_manual_gold_v2_000112_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 781 | pychrono_manual_gold_v2_000112_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 782 | pychrono_manual_gold_v2_000112_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 783 | pychrono_manual_gold_v2_000112_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 784 | pychrono_manual_gold_v2_000112_07_repair_mixed | expanded ports source_file |
| 785 | pychrono_manual_gold_v2_000113_01_api2nl_weak | expanded ports source_file |
| 786 | pychrono_manual_gold_v2_000113_02_api2nl_precise | expanded ports source_file |
| 787 | pychrono_manual_gold_v2_000113_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 788 | pychrono_manual_gold_v2_000113_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 789 | pychrono_manual_gold_v2_000113_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 790 | pychrono_manual_gold_v2_000113_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 791 | pychrono_manual_gold_v2_000113_07_repair_mixed | expanded ports source_file |
| 792 | pychrono_manual_gold_v2_000114_01_api2nl_weak | expanded ports source_file |
| 793 | pychrono_manual_gold_v2_000114_02_api2nl_precise | expanded ports source_file |
| 794 | pychrono_manual_gold_v2_000114_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 795 | pychrono_manual_gold_v2_000114_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 796 | pychrono_manual_gold_v2_000114_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 797 | pychrono_manual_gold_v2_000114_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 798 | pychrono_manual_gold_v2_000114_07_repair_mixed | expanded ports source_file |
| 799 | pychrono_manual_gold_v2_000115_01_api2nl_weak | expanded ports source_file |
| 800 | pychrono_manual_gold_v2_000115_02_api2nl_precise | expanded ports source_file |
| 801 | pychrono_manual_gold_v2_000115_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 802 | pychrono_manual_gold_v2_000115_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 803 | pychrono_manual_gold_v2_000115_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 804 | pychrono_manual_gold_v2_000115_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 805 | pychrono_manual_gold_v2_000115_07_repair_mixed | expanded ports source_file |
| 806 | pychrono_manual_gold_v2_000116_01_api2nl_weak | expanded ports source_file |
| 807 | pychrono_manual_gold_v2_000116_02_api2nl_precise | expanded ports source_file |
| 808 | pychrono_manual_gold_v2_000116_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 809 | pychrono_manual_gold_v2_000116_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 810 | pychrono_manual_gold_v2_000116_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 811 | pychrono_manual_gold_v2_000116_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 812 | pychrono_manual_gold_v2_000116_07_repair_mixed | expanded ports source_file |
| 813 | pychrono_manual_gold_v2_000117_01_api2nl_weak | expanded ports source_file |
| 814 | pychrono_manual_gold_v2_000117_02_api2nl_precise | expanded ports source_file |
| 815 | pychrono_manual_gold_v2_000117_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 816 | pychrono_manual_gold_v2_000117_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 817 | pychrono_manual_gold_v2_000117_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 818 | pychrono_manual_gold_v2_000117_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 819 | pychrono_manual_gold_v2_000117_07_repair_mixed | expanded ports source_file |
| 820 | pychrono_manual_gold_v2_000118_01_api2nl_weak | expanded ports source_file |
| 821 | pychrono_manual_gold_v2_000118_02_api2nl_precise | expanded ports source_file |
| 822 | pychrono_manual_gold_v2_000118_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 823 | pychrono_manual_gold_v2_000118_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 824 | pychrono_manual_gold_v2_000118_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 825 | pychrono_manual_gold_v2_000118_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 826 | pychrono_manual_gold_v2_000118_07_repair_mixed | expanded ports source_file |
| 827 | pychrono_manual_gold_v2_000119_01_api2nl_weak | expanded ports source_file |
| 828 | pychrono_manual_gold_v2_000119_02_api2nl_precise | expanded ports source_file |
| 829 | pychrono_manual_gold_v2_000119_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 830 | pychrono_manual_gold_v2_000119_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 831 | pychrono_manual_gold_v2_000119_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 832 | pychrono_manual_gold_v2_000119_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 833 | pychrono_manual_gold_v2_000119_07_repair_mixed | expanded ports source_file |
| 834 | pychrono_manual_gold_v2_000120_01_api2nl_weak | expanded ports source_file |
| 835 | pychrono_manual_gold_v2_000120_02_api2nl_precise | expanded ports source_file |
| 836 | pychrono_manual_gold_v2_000120_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 837 | pychrono_manual_gold_v2_000120_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 838 | pychrono_manual_gold_v2_000120_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 839 | pychrono_manual_gold_v2_000120_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 840 | pychrono_manual_gold_v2_000120_07_repair_mixed | expanded ports source_file |
| 841 | pychrono_manual_gold_v2_000121_01_api2nl_weak | expanded ports source_file |
| 842 | pychrono_manual_gold_v2_000121_02_api2nl_precise | expanded ports source_file |
| 843 | pychrono_manual_gold_v2_000121_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 844 | pychrono_manual_gold_v2_000121_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 845 | pychrono_manual_gold_v2_000121_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 846 | pychrono_manual_gold_v2_000121_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 847 | pychrono_manual_gold_v2_000121_07_repair_mixed | expanded ports source_file |
| 848 | pychrono_manual_gold_v2_000122_01_api2nl_weak | expanded ports source_file |
| 849 | pychrono_manual_gold_v2_000122_02_api2nl_precise | expanded ports source_file |
| 850 | pychrono_manual_gold_v2_000122_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 851 | pychrono_manual_gold_v2_000122_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 852 | pychrono_manual_gold_v2_000122_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 853 | pychrono_manual_gold_v2_000122_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 854 | pychrono_manual_gold_v2_000122_07_repair_mixed | expanded ports source_file |
| 855 | pychrono_manual_gold_v2_000123_01_api2nl_weak | expanded ports source_file |
| 856 | pychrono_manual_gold_v2_000123_02_api2nl_precise | expanded ports source_file |
| 857 | pychrono_manual_gold_v2_000123_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 858 | pychrono_manual_gold_v2_000123_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 859 | pychrono_manual_gold_v2_000123_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 860 | pychrono_manual_gold_v2_000123_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 861 | pychrono_manual_gold_v2_000123_07_repair_mixed | expanded ports source_file |
| 862 | pychrono_manual_gold_v2_000124_01_api2nl_weak | expanded ports source_file |
| 863 | pychrono_manual_gold_v2_000124_02_api2nl_precise | expanded ports source_file |
| 864 | pychrono_manual_gold_v2_000124_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 865 | pychrono_manual_gold_v2_000124_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 866 | pychrono_manual_gold_v2_000124_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 867 | pychrono_manual_gold_v2_000124_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 868 | pychrono_manual_gold_v2_000124_07_repair_mixed | expanded ports source_file |
| 869 | pychrono_manual_gold_v2_000125_01_api2nl_weak | expanded ports source_file |
| 870 | pychrono_manual_gold_v2_000125_02_api2nl_precise | expanded ports source_file |
| 871 | pychrono_manual_gold_v2_000125_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 872 | pychrono_manual_gold_v2_000125_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 873 | pychrono_manual_gold_v2_000125_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 874 | pychrono_manual_gold_v2_000125_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 875 | pychrono_manual_gold_v2_000125_07_repair_mixed | expanded ports source_file |
| 876 | pychrono_manual_gold_v2_000126_01_api2nl_weak | expanded ports source_file |
| 877 | pychrono_manual_gold_v2_000126_02_api2nl_precise | expanded ports source_file |
| 878 | pychrono_manual_gold_v2_000126_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 879 | pychrono_manual_gold_v2_000126_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 880 | pychrono_manual_gold_v2_000126_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 881 | pychrono_manual_gold_v2_000126_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 882 | pychrono_manual_gold_v2_000126_07_repair_mixed | expanded ports source_file |
| 883 | pychrono_manual_gold_v2_000127_01_api2nl_weak | expanded ports source_file |
| 884 | pychrono_manual_gold_v2_000127_02_api2nl_precise | expanded ports source_file |
| 885 | pychrono_manual_gold_v2_000127_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 886 | pychrono_manual_gold_v2_000127_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 887 | pychrono_manual_gold_v2_000127_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 888 | pychrono_manual_gold_v2_000127_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 889 | pychrono_manual_gold_v2_000127_07_repair_mixed | expanded ports source_file |
| 890 | pychrono_manual_gold_v2_000128_01_api2nl_weak | expanded ports source_file |
| 891 | pychrono_manual_gold_v2_000128_02_api2nl_precise | expanded ports source_file |
| 892 | pychrono_manual_gold_v2_000128_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 893 | pychrono_manual_gold_v2_000128_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 894 | pychrono_manual_gold_v2_000128_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 895 | pychrono_manual_gold_v2_000128_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 896 | pychrono_manual_gold_v2_000128_07_repair_mixed | expanded ports source_file |
| 897 | pychrono_manual_gold_v2_000129_01_api2nl_weak | expanded ports source_file |
| 898 | pychrono_manual_gold_v2_000129_02_api2nl_precise | expanded ports source_file |
| 899 | pychrono_manual_gold_v2_000129_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 900 | pychrono_manual_gold_v2_000129_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 901 | pychrono_manual_gold_v2_000129_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 902 | pychrono_manual_gold_v2_000129_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 903 | pychrono_manual_gold_v2_000129_07_repair_mixed | expanded ports source_file |
| 904 | pychrono_manual_gold_v2_000130_01_api2nl_weak | expanded ports source_file |
| 905 | pychrono_manual_gold_v2_000130_02_api2nl_precise | expanded ports source_file |
| 906 | pychrono_manual_gold_v2_000130_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 907 | pychrono_manual_gold_v2_000130_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 908 | pychrono_manual_gold_v2_000130_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 909 | pychrono_manual_gold_v2_000130_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 910 | pychrono_manual_gold_v2_000130_07_repair_mixed | expanded ports source_file |
| 911 | pychrono_manual_gold_v2_000131_01_api2nl_weak | expanded ports source_file |
| 912 | pychrono_manual_gold_v2_000131_02_api2nl_precise | expanded ports source_file |
| 913 | pychrono_manual_gold_v2_000131_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 914 | pychrono_manual_gold_v2_000131_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 915 | pychrono_manual_gold_v2_000131_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 916 | pychrono_manual_gold_v2_000131_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 917 | pychrono_manual_gold_v2_000131_07_repair_mixed | expanded ports source_file |
| 918 | pychrono_manual_gold_v2_000132_01_api2nl_weak | expanded ports source_file |
| 919 | pychrono_manual_gold_v2_000132_02_api2nl_precise | expanded ports source_file |
| 920 | pychrono_manual_gold_v2_000132_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 921 | pychrono_manual_gold_v2_000132_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 922 | pychrono_manual_gold_v2_000132_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 923 | pychrono_manual_gold_v2_000132_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 924 | pychrono_manual_gold_v2_000132_07_repair_mixed | expanded ports source_file |
| 925 | pychrono_manual_gold_v2_000133_01_api2nl_weak | expanded ports source_file |
| 926 | pychrono_manual_gold_v2_000133_02_api2nl_precise | expanded ports source_file |
| 927 | pychrono_manual_gold_v2_000133_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 928 | pychrono_manual_gold_v2_000133_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 929 | pychrono_manual_gold_v2_000133_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 930 | pychrono_manual_gold_v2_000133_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 931 | pychrono_manual_gold_v2_000133_07_repair_mixed | expanded ports source_file |
| 932 | pychrono_manual_gold_v2_000134_01_api2nl_weak | expanded ports source_file |
| 933 | pychrono_manual_gold_v2_000134_02_api2nl_precise | expanded ports source_file |
| 934 | pychrono_manual_gold_v2_000134_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 935 | pychrono_manual_gold_v2_000134_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 936 | pychrono_manual_gold_v2_000134_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 937 | pychrono_manual_gold_v2_000134_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 938 | pychrono_manual_gold_v2_000134_07_repair_mixed | expanded ports source_file |
| 939 | pychrono_manual_gold_v2_000135_01_api2nl_weak | expanded ports source_file |
| 940 | pychrono_manual_gold_v2_000135_02_api2nl_precise | expanded ports source_file |
| 941 | pychrono_manual_gold_v2_000135_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 942 | pychrono_manual_gold_v2_000135_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 943 | pychrono_manual_gold_v2_000135_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 944 | pychrono_manual_gold_v2_000135_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 945 | pychrono_manual_gold_v2_000135_07_repair_mixed | expanded ports source_file |
| 946 | pychrono_manual_gold_v2_000136_01_api2nl_weak | expanded ports source_file |
| 947 | pychrono_manual_gold_v2_000136_02_api2nl_precise | expanded ports source_file |
| 948 | pychrono_manual_gold_v2_000136_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 949 | pychrono_manual_gold_v2_000136_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 950 | pychrono_manual_gold_v2_000136_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 951 | pychrono_manual_gold_v2_000136_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 952 | pychrono_manual_gold_v2_000136_07_repair_mixed | expanded ports source_file |
| 953 | pychrono_manual_gold_v2_000137_01_api2nl_weak | expanded ports source_file |
| 954 | pychrono_manual_gold_v2_000137_02_api2nl_precise | expanded ports source_file |
| 955 | pychrono_manual_gold_v2_000137_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 956 | pychrono_manual_gold_v2_000137_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 957 | pychrono_manual_gold_v2_000137_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 958 | pychrono_manual_gold_v2_000137_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 959 | pychrono_manual_gold_v2_000137_07_repair_mixed | expanded ports source_file |
| 960 | pychrono_manual_gold_v2_000138_01_api2nl_weak | expanded ports source_file |
| 961 | pychrono_manual_gold_v2_000138_02_api2nl_precise | expanded ports source_file |
| 962 | pychrono_manual_gold_v2_000138_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 963 | pychrono_manual_gold_v2_000138_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 964 | pychrono_manual_gold_v2_000138_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 965 | pychrono_manual_gold_v2_000138_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 966 | pychrono_manual_gold_v2_000138_07_repair_mixed | expanded ports source_file |
| 967 | pychrono_manual_gold_v2_000139_01_api2nl_weak | expanded ports source_file |
| 968 | pychrono_manual_gold_v2_000139_02_api2nl_precise | expanded ports source_file |
| 969 | pychrono_manual_gold_v2_000139_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 970 | pychrono_manual_gold_v2_000139_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 971 | pychrono_manual_gold_v2_000139_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 972 | pychrono_manual_gold_v2_000139_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 973 | pychrono_manual_gold_v2_000139_07_repair_mixed | expanded ports source_file |
| 974 | pychrono_manual_gold_v2_000140_01_api2nl_weak | expanded ports source_file |
| 975 | pychrono_manual_gold_v2_000140_02_api2nl_precise | expanded ports source_file |
| 976 | pychrono_manual_gold_v2_000140_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 977 | pychrono_manual_gold_v2_000140_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 978 | pychrono_manual_gold_v2_000140_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 979 | pychrono_manual_gold_v2_000140_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 980 | pychrono_manual_gold_v2_000140_07_repair_mixed | expanded ports source_file |
| 981 | pychrono_manual_gold_v2_000141_01_api2nl_weak | expanded ports source_file |
| 982 | pychrono_manual_gold_v2_000141_02_api2nl_precise | expanded ports source_file |
| 983 | pychrono_manual_gold_v2_000141_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 984 | pychrono_manual_gold_v2_000141_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 985 | pychrono_manual_gold_v2_000141_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 986 | pychrono_manual_gold_v2_000141_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 987 | pychrono_manual_gold_v2_000141_07_repair_mixed | expanded ports source_file |
| 988 | pychrono_manual_gold_v2_000142_01_api2nl_weak | expanded ports source_file; user: replaced 'weak detail' |
| 989 | pychrono_manual_gold_v2_000142_02_api2nl_precise | expanded ports source_file; user: replaced 'precise detail' |
| 990 | pychrono_manual_gold_v2_000142_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 991 | pychrono_manual_gold_v2_000142_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 992 | pychrono_manual_gold_v2_000142_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 993 | pychrono_manual_gold_v2_000142_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'precise detail' |
| 994 | pychrono_manual_gold_v2_000142_07_repair_mixed | expanded ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant' |
| 995 | pychrono_manual_gold_v2_000143_01_api2nl_weak | expanded ports source_file |
| 996 | pychrono_manual_gold_v2_000143_02_api2nl_precise | expanded ports source_file |
| 997 | pychrono_manual_gold_v2_000143_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 998 | pychrono_manual_gold_v2_000143_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 999 | pychrono_manual_gold_v2_000143_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1000 | pychrono_manual_gold_v2_000143_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1001 | pychrono_manual_gold_v2_000143_07_repair_mixed | expanded ports source_file |
| 1002 | pychrono_manual_gold_v2_000144_01_api2nl_weak | expanded ports source_file |
| 1003 | pychrono_manual_gold_v2_000144_02_api2nl_precise | expanded ports source_file |
| 1004 | pychrono_manual_gold_v2_000144_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1005 | pychrono_manual_gold_v2_000144_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1006 | pychrono_manual_gold_v2_000144_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1007 | pychrono_manual_gold_v2_000144_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1008 | pychrono_manual_gold_v2_000144_07_repair_mixed | expanded ports source_file |
| 1009 | pychrono_manual_gold_v2_000145_01_api2nl_weak | expanded ports source_file |
| 1010 | pychrono_manual_gold_v2_000145_02_api2nl_precise | expanded ports source_file |
| 1011 | pychrono_manual_gold_v2_000145_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1012 | pychrono_manual_gold_v2_000145_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1013 | pychrono_manual_gold_v2_000145_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1014 | pychrono_manual_gold_v2_000145_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1015 | pychrono_manual_gold_v2_000145_07_repair_mixed | expanded ports source_file |
| 1016 | pychrono_manual_gold_v2_000146_01_api2nl_weak | expanded ports source_file |
| 1017 | pychrono_manual_gold_v2_000146_02_api2nl_precise | expanded ports source_file |
| 1018 | pychrono_manual_gold_v2_000146_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1019 | pychrono_manual_gold_v2_000146_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1020 | pychrono_manual_gold_v2_000146_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1021 | pychrono_manual_gold_v2_000146_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1022 | pychrono_manual_gold_v2_000146_07_repair_mixed | expanded ports source_file |
| 1023 | pychrono_manual_gold_v2_000147_01_api2nl_weak | expanded ports source_file |
| 1024 | pychrono_manual_gold_v2_000147_02_api2nl_precise | expanded ports source_file |
| 1025 | pychrono_manual_gold_v2_000147_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1026 | pychrono_manual_gold_v2_000147_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1027 | pychrono_manual_gold_v2_000147_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1028 | pychrono_manual_gold_v2_000147_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1029 | pychrono_manual_gold_v2_000147_07_repair_mixed | expanded ports source_file |
| 1030 | pychrono_manual_gold_v2_000148_01_api2nl_weak | expanded ports source_file |
| 1031 | pychrono_manual_gold_v2_000148_02_api2nl_precise | expanded ports source_file |
| 1032 | pychrono_manual_gold_v2_000148_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1033 | pychrono_manual_gold_v2_000148_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1034 | pychrono_manual_gold_v2_000148_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1035 | pychrono_manual_gold_v2_000148_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1036 | pychrono_manual_gold_v2_000148_07_repair_mixed | expanded ports source_file |
| 1037 | pychrono_manual_gold_v2_000149_01_api2nl_weak | expanded ports source_file |
| 1038 | pychrono_manual_gold_v2_000149_02_api2nl_precise | expanded ports source_file |
| 1039 | pychrono_manual_gold_v2_000149_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1040 | pychrono_manual_gold_v2_000149_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1041 | pychrono_manual_gold_v2_000149_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1042 | pychrono_manual_gold_v2_000149_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1043 | pychrono_manual_gold_v2_000149_07_repair_mixed | expanded ports source_file |
| 1044 | pychrono_manual_gold_v2_000150_01_api2nl_weak | expanded ports source_file |
| 1045 | pychrono_manual_gold_v2_000150_02_api2nl_precise | expanded ports source_file |
| 1046 | pychrono_manual_gold_v2_000150_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1047 | pychrono_manual_gold_v2_000150_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1048 | pychrono_manual_gold_v2_000150_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1049 | pychrono_manual_gold_v2_000150_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1050 | pychrono_manual_gold_v2_000150_07_repair_mixed | expanded ports source_file |
| 1051 | pychrono_manual_gold_v2_000151_01_api2nl_weak | expanded ports source_file |
| 1052 | pychrono_manual_gold_v2_000151_02_api2nl_precise | expanded ports source_file |
| 1053 | pychrono_manual_gold_v2_000151_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1054 | pychrono_manual_gold_v2_000151_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1055 | pychrono_manual_gold_v2_000151_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1056 | pychrono_manual_gold_v2_000151_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1057 | pychrono_manual_gold_v2_000151_07_repair_mixed | expanded ports source_file |
| 1058 | pychrono_manual_gold_v2_000152_01_api2nl_weak | expanded ports source_file |
| 1059 | pychrono_manual_gold_v2_000152_02_api2nl_precise | expanded ports source_file |
| 1060 | pychrono_manual_gold_v2_000152_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1061 | pychrono_manual_gold_v2_000152_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1062 | pychrono_manual_gold_v2_000152_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1063 | pychrono_manual_gold_v2_000152_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1064 | pychrono_manual_gold_v2_000152_07_repair_mixed | expanded ports source_file |
| 1065 | pychrono_manual_gold_v2_000153_01_api2nl_weak | expanded ports source_file |
| 1066 | pychrono_manual_gold_v2_000153_02_api2nl_precise | expanded ports source_file |
| 1067 | pychrono_manual_gold_v2_000153_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1068 | pychrono_manual_gold_v2_000153_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1069 | pychrono_manual_gold_v2_000153_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1070 | pychrono_manual_gold_v2_000153_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1071 | pychrono_manual_gold_v2_000153_07_repair_mixed | expanded ports source_file |
| 1072 | pychrono_manual_gold_v2_000154_01_api2nl_weak | expanded ports source_file |
| 1073 | pychrono_manual_gold_v2_000154_02_api2nl_precise | expanded ports source_file |
| 1074 | pychrono_manual_gold_v2_000154_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1075 | pychrono_manual_gold_v2_000154_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1076 | pychrono_manual_gold_v2_000154_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1077 | pychrono_manual_gold_v2_000154_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1078 | pychrono_manual_gold_v2_000154_07_repair_mixed | expanded ports source_file |
| 1079 | pychrono_manual_gold_v2_000155_01_api2nl_weak | expanded ports source_file |
| 1080 | pychrono_manual_gold_v2_000155_02_api2nl_precise | expanded ports source_file |
| 1081 | pychrono_manual_gold_v2_000155_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1082 | pychrono_manual_gold_v2_000155_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1083 | pychrono_manual_gold_v2_000155_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1084 | pychrono_manual_gold_v2_000155_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1085 | pychrono_manual_gold_v2_000155_07_repair_mixed | expanded ports source_file |
| 1086 | pychrono_manual_gold_v2_000156_01_api2nl_weak | expanded ports source_file |
| 1087 | pychrono_manual_gold_v2_000156_02_api2nl_precise | expanded ports source_file |
| 1088 | pychrono_manual_gold_v2_000156_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1089 | pychrono_manual_gold_v2_000156_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1090 | pychrono_manual_gold_v2_000156_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1091 | pychrono_manual_gold_v2_000156_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1092 | pychrono_manual_gold_v2_000156_07_repair_mixed | expanded ports source_file |
| 1093 | pychrono_manual_gold_v2_000157_01_api2nl_weak | expanded ports source_file |
| 1094 | pychrono_manual_gold_v2_000157_02_api2nl_precise | expanded ports source_file |
| 1095 | pychrono_manual_gold_v2_000157_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1096 | pychrono_manual_gold_v2_000157_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1097 | pychrono_manual_gold_v2_000157_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1098 | pychrono_manual_gold_v2_000157_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1099 | pychrono_manual_gold_v2_000157_07_repair_mixed | expanded ports source_file |
| 1100 | pychrono_manual_gold_v2_000158_01_api2nl_weak | expanded ports source_file |
| 1101 | pychrono_manual_gold_v2_000158_02_api2nl_precise | expanded ports source_file |
| 1102 | pychrono_manual_gold_v2_000158_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1103 | pychrono_manual_gold_v2_000158_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1104 | pychrono_manual_gold_v2_000158_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1105 | pychrono_manual_gold_v2_000158_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1106 | pychrono_manual_gold_v2_000158_07_repair_mixed | expanded ports source_file |
| 1107 | pychrono_manual_gold_v2_000159_01_api2nl_weak | expanded ports source_file |
| 1108 | pychrono_manual_gold_v2_000159_02_api2nl_precise | expanded ports source_file |
| 1109 | pychrono_manual_gold_v2_000159_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1110 | pychrono_manual_gold_v2_000159_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1111 | pychrono_manual_gold_v2_000159_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1112 | pychrono_manual_gold_v2_000159_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1113 | pychrono_manual_gold_v2_000159_07_repair_mixed | expanded ports source_file |
| 1114 | pychrono_manual_gold_v2_000160_01_api2nl_weak | expanded ports source_file |
| 1115 | pychrono_manual_gold_v2_000160_02_api2nl_precise | expanded ports source_file |
| 1116 | pychrono_manual_gold_v2_000160_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1117 | pychrono_manual_gold_v2_000160_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1118 | pychrono_manual_gold_v2_000160_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1119 | pychrono_manual_gold_v2_000160_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1120 | pychrono_manual_gold_v2_000160_07_repair_mixed | expanded ports source_file |
| 1121 | pychrono_manual_gold_v2_000161_01_api2nl_weak | expanded ports source_file |
| 1122 | pychrono_manual_gold_v2_000161_02_api2nl_precise | expanded ports source_file |
| 1123 | pychrono_manual_gold_v2_000161_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1124 | pychrono_manual_gold_v2_000161_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1125 | pychrono_manual_gold_v2_000161_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1126 | pychrono_manual_gold_v2_000161_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1127 | pychrono_manual_gold_v2_000161_07_repair_mixed | expanded ports source_file |
| 1128 | pychrono_manual_gold_v2_000162_01_api2nl_weak | expanded ports source_file |
| 1129 | pychrono_manual_gold_v2_000162_02_api2nl_precise | expanded ports source_file |
| 1130 | pychrono_manual_gold_v2_000162_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1131 | pychrono_manual_gold_v2_000162_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1132 | pychrono_manual_gold_v2_000162_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1133 | pychrono_manual_gold_v2_000162_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1134 | pychrono_manual_gold_v2_000162_07_repair_mixed | expanded ports source_file |
| 1135 | pychrono_manual_gold_v2_000163_01_api2nl_weak | expanded ports source_file |
| 1136 | pychrono_manual_gold_v2_000163_02_api2nl_precise | expanded ports source_file |
| 1137 | pychrono_manual_gold_v2_000163_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1138 | pychrono_manual_gold_v2_000163_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1139 | pychrono_manual_gold_v2_000163_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1140 | pychrono_manual_gold_v2_000163_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1141 | pychrono_manual_gold_v2_000163_07_repair_mixed | expanded ports source_file |
| 1142 | pychrono_manual_gold_v2_000164_01_api2nl_weak | expanded ports source_file |
| 1143 | pychrono_manual_gold_v2_000164_02_api2nl_precise | expanded ports source_file |
| 1144 | pychrono_manual_gold_v2_000164_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1145 | pychrono_manual_gold_v2_000164_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1146 | pychrono_manual_gold_v2_000164_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1147 | pychrono_manual_gold_v2_000164_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1148 | pychrono_manual_gold_v2_000164_07_repair_mixed | expanded ports source_file |
| 1149 | pychrono_manual_gold_v2_000165_01_api2nl_weak | expanded ports source_file |
| 1150 | pychrono_manual_gold_v2_000165_02_api2nl_precise | expanded ports source_file |
| 1151 | pychrono_manual_gold_v2_000165_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1152 | pychrono_manual_gold_v2_000165_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1153 | pychrono_manual_gold_v2_000165_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1154 | pychrono_manual_gold_v2_000165_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1155 | pychrono_manual_gold_v2_000165_07_repair_mixed | expanded ports source_file |
| 1156 | pychrono_manual_gold_v2_000166_01_api2nl_weak | expanded ports source_file |
| 1157 | pychrono_manual_gold_v2_000166_02_api2nl_precise | expanded ports source_file |
| 1158 | pychrono_manual_gold_v2_000166_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1159 | pychrono_manual_gold_v2_000166_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1160 | pychrono_manual_gold_v2_000166_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1161 | pychrono_manual_gold_v2_000166_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1162 | pychrono_manual_gold_v2_000166_07_repair_mixed | expanded ports source_file |
| 1163 | pychrono_manual_gold_v2_000167_01_api2nl_weak | expanded ports source_file |
| 1164 | pychrono_manual_gold_v2_000167_02_api2nl_precise | expanded ports source_file |
| 1165 | pychrono_manual_gold_v2_000167_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1166 | pychrono_manual_gold_v2_000167_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1167 | pychrono_manual_gold_v2_000167_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1168 | pychrono_manual_gold_v2_000167_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1169 | pychrono_manual_gold_v2_000167_07_repair_mixed | expanded ports source_file |
| 1170 | pychrono_manual_gold_v2_000168_01_api2nl_weak | expanded ports source_file |
| 1171 | pychrono_manual_gold_v2_000168_02_api2nl_precise | expanded ports source_file |
| 1172 | pychrono_manual_gold_v2_000168_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1173 | pychrono_manual_gold_v2_000168_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1174 | pychrono_manual_gold_v2_000168_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1175 | pychrono_manual_gold_v2_000168_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1176 | pychrono_manual_gold_v2_000168_07_repair_mixed | expanded ports source_file |
| 1177 | pychrono_manual_gold_v2_000169_01_api2nl_weak | expanded ports source_file |
| 1178 | pychrono_manual_gold_v2_000169_02_api2nl_precise | expanded ports source_file |
| 1179 | pychrono_manual_gold_v2_000169_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1180 | pychrono_manual_gold_v2_000169_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1181 | pychrono_manual_gold_v2_000169_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 1182 | pychrono_manual_gold_v2_000169_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1183 | pychrono_manual_gold_v2_000169_07_repair_mixed | expanded ports source_file |
| 1184 | pychrono_manual_gold_v2_000170_01_api2nl_weak | expanded ports source_file |
| 1185 | pychrono_manual_gold_v2_000170_02_api2nl_precise | expanded ports source_file |
| 1186 | pychrono_manual_gold_v2_000170_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1187 | pychrono_manual_gold_v2_000170_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1188 | pychrono_manual_gold_v2_000170_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1189 | pychrono_manual_gold_v2_000170_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1190 | pychrono_manual_gold_v2_000170_07_repair_mixed | expanded ports source_file |
| 1191 | pychrono_manual_gold_v2_000171_01_api2nl_weak | expanded ports source_file |
| 1192 | pychrono_manual_gold_v2_000171_02_api2nl_precise | expanded ports source_file |
| 1193 | pychrono_manual_gold_v2_000171_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1194 | pychrono_manual_gold_v2_000171_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1195 | pychrono_manual_gold_v2_000171_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1196 | pychrono_manual_gold_v2_000171_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1197 | pychrono_manual_gold_v2_000171_07_repair_mixed | expanded ports source_file |
| 1198 | pychrono_manual_gold_v2_000172_01_api2nl_weak | expanded ports source_file |
| 1199 | pychrono_manual_gold_v2_000172_02_api2nl_precise | expanded ports source_file |
| 1200 | pychrono_manual_gold_v2_000172_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1201 | pychrono_manual_gold_v2_000172_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1202 | pychrono_manual_gold_v2_000172_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1203 | pychrono_manual_gold_v2_000172_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1204 | pychrono_manual_gold_v2_000172_07_repair_mixed | expanded ports source_file |
| 1205 | pychrono_manual_gold_v2_000173_01_api2nl_weak | expanded ports source_file |
| 1206 | pychrono_manual_gold_v2_000173_02_api2nl_precise | expanded ports source_file |
| 1207 | pychrono_manual_gold_v2_000173_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1208 | pychrono_manual_gold_v2_000173_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1209 | pychrono_manual_gold_v2_000173_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1210 | pychrono_manual_gold_v2_000173_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1211 | pychrono_manual_gold_v2_000173_07_repair_mixed | expanded ports source_file |
| 1212 | pychrono_manual_gold_v2_000174_01_api2nl_weak | expanded ports source_file |
| 1213 | pychrono_manual_gold_v2_000174_02_api2nl_precise | expanded ports source_file |
| 1214 | pychrono_manual_gold_v2_000174_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1215 | pychrono_manual_gold_v2_000174_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1216 | pychrono_manual_gold_v2_000174_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1217 | pychrono_manual_gold_v2_000174_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1218 | pychrono_manual_gold_v2_000174_07_repair_mixed | expanded ports source_file |
| 1219 | pychrono_manual_gold_v2_000175_01_api2nl_weak | expanded ports source_file |
| 1220 | pychrono_manual_gold_v2_000175_02_api2nl_precise | expanded ports source_file |
| 1221 | pychrono_manual_gold_v2_000175_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1222 | pychrono_manual_gold_v2_000175_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1223 | pychrono_manual_gold_v2_000175_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1224 | pychrono_manual_gold_v2_000175_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1225 | pychrono_manual_gold_v2_000175_07_repair_mixed | expanded ports source_file |
| 1226 | pychrono_manual_gold_v2_000176_01_api2nl_weak | expanded ports source_file |
| 1227 | pychrono_manual_gold_v2_000176_02_api2nl_precise | expanded ports source_file |
| 1228 | pychrono_manual_gold_v2_000176_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1229 | pychrono_manual_gold_v2_000176_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1230 | pychrono_manual_gold_v2_000176_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1231 | pychrono_manual_gold_v2_000176_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1232 | pychrono_manual_gold_v2_000176_07_repair_mixed | expanded ports source_file |
| 1233 | pychrono_manual_gold_v2_000177_01_api2nl_weak | expanded ports source_file |
| 1234 | pychrono_manual_gold_v2_000177_02_api2nl_precise | expanded ports source_file |
| 1235 | pychrono_manual_gold_v2_000177_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1236 | pychrono_manual_gold_v2_000177_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1237 | pychrono_manual_gold_v2_000177_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1238 | pychrono_manual_gold_v2_000177_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1239 | pychrono_manual_gold_v2_000177_07_repair_mixed | expanded ports source_file |
| 1240 | pychrono_manual_gold_v2_000178_01_api2nl_weak | expanded ports source_file |
| 1241 | pychrono_manual_gold_v2_000178_02_api2nl_precise | expanded ports source_file |
| 1242 | pychrono_manual_gold_v2_000178_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1243 | pychrono_manual_gold_v2_000178_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1244 | pychrono_manual_gold_v2_000178_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1245 | pychrono_manual_gold_v2_000178_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1246 | pychrono_manual_gold_v2_000178_07_repair_mixed | expanded ports source_file |
| 1247 | pychrono_manual_gold_v2_000179_01_api2nl_weak | expanded ports source_file |
| 1248 | pychrono_manual_gold_v2_000179_02_api2nl_precise | expanded ports source_file |
| 1249 | pychrono_manual_gold_v2_000179_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1250 | pychrono_manual_gold_v2_000179_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1251 | pychrono_manual_gold_v2_000179_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1252 | pychrono_manual_gold_v2_000179_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1253 | pychrono_manual_gold_v2_000179_07_repair_mixed | expanded ports source_file |
| 1254 | pychrono_manual_gold_v2_000180_01_api2nl_weak | expanded ports source_file |
| 1255 | pychrono_manual_gold_v2_000180_02_api2nl_precise | expanded ports source_file |
| 1256 | pychrono_manual_gold_v2_000180_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1257 | pychrono_manual_gold_v2_000180_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1258 | pychrono_manual_gold_v2_000180_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1259 | pychrono_manual_gold_v2_000180_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1260 | pychrono_manual_gold_v2_000180_07_repair_mixed | expanded ports source_file |
| 1261 | pychrono_manual_gold_v2_000181_01_api2nl_weak | expanded ports source_file |
| 1262 | pychrono_manual_gold_v2_000181_02_api2nl_precise | expanded ports source_file |
| 1263 | pychrono_manual_gold_v2_000181_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1264 | pychrono_manual_gold_v2_000181_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1265 | pychrono_manual_gold_v2_000181_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1266 | pychrono_manual_gold_v2_000181_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1267 | pychrono_manual_gold_v2_000181_07_repair_mixed | expanded ports source_file |
| 1268 | pychrono_manual_gold_v2_000182_01_api2nl_weak | expanded ports source_file |
| 1269 | pychrono_manual_gold_v2_000182_02_api2nl_precise | expanded ports source_file |
| 1270 | pychrono_manual_gold_v2_000182_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 1271 | pychrono_manual_gold_v2_000182_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 1272 | pychrono_manual_gold_v2_000182_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 1273 | pychrono_manual_gold_v2_000182_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1274 | pychrono_manual_gold_v2_000182_07_repair_mixed | expanded ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant'; user: replaced 'training example' |
| 1275 | pychrono_manual_gold_v2_000183_01_api2nl_weak | expanded ports source_file; user: replaced 'weak detail' |
| 1276 | pychrono_manual_gold_v2_000183_02_api2nl_precise | expanded ports source_file; user: replaced 'precise detail' |
| 1277 | pychrono_manual_gold_v2_000183_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 1278 | pychrono_manual_gold_v2_000183_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 1279 | pychrono_manual_gold_v2_000183_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 1280 | pychrono_manual_gold_v2_000183_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'precise detail' |
| 1281 | pychrono_manual_gold_v2_000183_07_repair_mixed | expanded ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant' |
| 1282 | pychrono_manual_gold_v2_000184_01_api2nl_weak | expanded ports source_file |
| 1283 | pychrono_manual_gold_v2_000184_02_api2nl_precise | expanded ports source_file |
| 1284 | pychrono_manual_gold_v2_000184_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1285 | pychrono_manual_gold_v2_000184_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1286 | pychrono_manual_gold_v2_000184_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1287 | pychrono_manual_gold_v2_000184_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1288 | pychrono_manual_gold_v2_000184_07_repair_mixed | expanded ports source_file |
| 1291 | pychrono_manual_gold_v2_000185_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1292 | pychrono_manual_gold_v2_000185_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1293 | pychrono_manual_gold_v2_000185_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1294 | pychrono_manual_gold_v2_000185_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1298 | pychrono_manual_gold_v2_000186_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1299 | pychrono_manual_gold_v2_000186_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1300 | pychrono_manual_gold_v2_000186_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1301 | pychrono_manual_gold_v2_000186_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1303 | pychrono_manual_gold_v2_000187_01_api2nl_weak | expanded ports source_file |
| 1304 | pychrono_manual_gold_v2_000187_02_api2nl_precise | expanded ports source_file |
| 1305 | pychrono_manual_gold_v2_000187_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1306 | pychrono_manual_gold_v2_000187_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1307 | pychrono_manual_gold_v2_000187_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1308 | pychrono_manual_gold_v2_000187_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1309 | pychrono_manual_gold_v2_000187_07_repair_mixed | expanded ports source_file |
| 1310 | pychrono_manual_gold_v2_000188_01_api2nl_weak | expanded ports source_file |
| 1311 | pychrono_manual_gold_v2_000188_02_api2nl_precise | expanded ports source_file |
| 1312 | pychrono_manual_gold_v2_000188_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1313 | pychrono_manual_gold_v2_000188_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1314 | pychrono_manual_gold_v2_000188_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1315 | pychrono_manual_gold_v2_000188_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1316 | pychrono_manual_gold_v2_000188_07_repair_mixed | expanded ports source_file |
| 1317 | pychrono_manual_gold_v2_000189_01_api2nl_weak | expanded ports source_file |
| 1318 | pychrono_manual_gold_v2_000189_02_api2nl_precise | expanded ports source_file |
| 1319 | pychrono_manual_gold_v2_000189_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1320 | pychrono_manual_gold_v2_000189_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1321 | pychrono_manual_gold_v2_000189_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1322 | pychrono_manual_gold_v2_000189_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1323 | pychrono_manual_gold_v2_000189_07_repair_mixed | expanded ports source_file |
| 1324 | pychrono_manual_gold_v2_000190_01_api2nl_weak | expanded ports source_file |
| 1325 | pychrono_manual_gold_v2_000190_02_api2nl_precise | expanded ports source_file |
| 1326 | pychrono_manual_gold_v2_000190_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1327 | pychrono_manual_gold_v2_000190_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1328 | pychrono_manual_gold_v2_000190_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1329 | pychrono_manual_gold_v2_000190_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1330 | pychrono_manual_gold_v2_000190_07_repair_mixed | expanded ports source_file |
| 1331 | pychrono_manual_gold_v2_000191_01_api2nl_weak | expanded ports source_file |
| 1332 | pychrono_manual_gold_v2_000191_02_api2nl_precise | expanded ports source_file |
| 1333 | pychrono_manual_gold_v2_000191_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1334 | pychrono_manual_gold_v2_000191_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1335 | pychrono_manual_gold_v2_000191_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1336 | pychrono_manual_gold_v2_000191_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1337 | pychrono_manual_gold_v2_000191_07_repair_mixed | expanded ports source_file |
| 1338 | pychrono_manual_gold_v2_000192_01_api2nl_weak | expanded ports source_file |
| 1339 | pychrono_manual_gold_v2_000192_02_api2nl_precise | expanded ports source_file |
| 1340 | pychrono_manual_gold_v2_000192_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1341 | pychrono_manual_gold_v2_000192_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1342 | pychrono_manual_gold_v2_000192_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1343 | pychrono_manual_gold_v2_000192_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1344 | pychrono_manual_gold_v2_000192_07_repair_mixed | expanded ports source_file |
| 1345 | pychrono_manual_gold_v2_000193_01_api2nl_weak | expanded ports source_file |
| 1346 | pychrono_manual_gold_v2_000193_02_api2nl_precise | expanded ports source_file |
| 1347 | pychrono_manual_gold_v2_000193_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1348 | pychrono_manual_gold_v2_000193_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1349 | pychrono_manual_gold_v2_000193_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1350 | pychrono_manual_gold_v2_000193_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1351 | pychrono_manual_gold_v2_000193_07_repair_mixed | expanded ports source_file |
| 1352 | pychrono_manual_gold_v2_000194_01_api2nl_weak | expanded ports source_file |
| 1353 | pychrono_manual_gold_v2_000194_02_api2nl_precise | expanded ports source_file |
| 1354 | pychrono_manual_gold_v2_000194_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1355 | pychrono_manual_gold_v2_000194_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1356 | pychrono_manual_gold_v2_000194_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1357 | pychrono_manual_gold_v2_000194_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1358 | pychrono_manual_gold_v2_000194_07_repair_mixed | expanded ports source_file |
| 1359 | pychrono_manual_gold_v2_000195_01_api2nl_weak | expanded ports source_file |
| 1360 | pychrono_manual_gold_v2_000195_02_api2nl_precise | expanded ports source_file |
| 1361 | pychrono_manual_gold_v2_000195_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1362 | pychrono_manual_gold_v2_000195_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1363 | pychrono_manual_gold_v2_000195_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1364 | pychrono_manual_gold_v2_000195_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1365 | pychrono_manual_gold_v2_000195_07_repair_mixed | expanded ports source_file |
| 1366 | pychrono_manual_gold_v2_000196_01_api2nl_weak | expanded ports source_file |
| 1367 | pychrono_manual_gold_v2_000196_02_api2nl_precise | expanded ports source_file |
| 1368 | pychrono_manual_gold_v2_000196_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1369 | pychrono_manual_gold_v2_000196_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1370 | pychrono_manual_gold_v2_000196_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1371 | pychrono_manual_gold_v2_000196_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1372 | pychrono_manual_gold_v2_000196_07_repair_mixed | expanded ports source_file |
| 1373 | pychrono_manual_gold_v2_000197_01_api2nl_weak | expanded ports source_file |
| 1374 | pychrono_manual_gold_v2_000197_02_api2nl_precise | expanded ports source_file |
| 1375 | pychrono_manual_gold_v2_000197_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1376 | pychrono_manual_gold_v2_000197_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1377 | pychrono_manual_gold_v2_000197_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1378 | pychrono_manual_gold_v2_000197_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1379 | pychrono_manual_gold_v2_000197_07_repair_mixed | expanded ports source_file |
| 1380 | pychrono_manual_gold_v2_000198_01_api2nl_weak | expanded ports source_file |
| 1381 | pychrono_manual_gold_v2_000198_02_api2nl_precise | expanded ports source_file |
| 1382 | pychrono_manual_gold_v2_000198_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1383 | pychrono_manual_gold_v2_000198_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1384 | pychrono_manual_gold_v2_000198_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1385 | pychrono_manual_gold_v2_000198_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1386 | pychrono_manual_gold_v2_000198_07_repair_mixed | expanded ports source_file |
| 1387 | pychrono_manual_gold_v2_000199_01_api2nl_weak | expanded ports source_file |
| 1388 | pychrono_manual_gold_v2_000199_02_api2nl_precise | expanded ports source_file |
| 1389 | pychrono_manual_gold_v2_000199_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1390 | pychrono_manual_gold_v2_000199_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1391 | pychrono_manual_gold_v2_000199_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1392 | pychrono_manual_gold_v2_000199_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1393 | pychrono_manual_gold_v2_000199_07_repair_mixed | expanded ports source_file |
| 1394 | pychrono_manual_gold_v2_000200_01_api2nl_weak | expanded ports source_file |
| 1395 | pychrono_manual_gold_v2_000200_02_api2nl_precise | expanded ports source_file |
| 1396 | pychrono_manual_gold_v2_000200_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1397 | pychrono_manual_gold_v2_000200_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1398 | pychrono_manual_gold_v2_000200_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1399 | pychrono_manual_gold_v2_000200_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1400 | pychrono_manual_gold_v2_000200_07_repair_mixed | expanded ports source_file |
| 1401 | pychrono_manual_gold_v2_000201_01_api2nl_weak | expanded ports source_file |
| 1402 | pychrono_manual_gold_v2_000201_02_api2nl_precise | expanded ports source_file |
| 1403 | pychrono_manual_gold_v2_000201_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1404 | pychrono_manual_gold_v2_000201_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1405 | pychrono_manual_gold_v2_000201_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1406 | pychrono_manual_gold_v2_000201_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1407 | pychrono_manual_gold_v2_000201_07_repair_mixed | expanded ports source_file |
| 1408 | pychrono_manual_gold_v2_000202_01_api2nl_weak | expanded ports source_file |
| 1409 | pychrono_manual_gold_v2_000202_02_api2nl_precise | expanded ports source_file |
| 1410 | pychrono_manual_gold_v2_000202_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 1411 | pychrono_manual_gold_v2_000202_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 1412 | pychrono_manual_gold_v2_000202_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 1413 | pychrono_manual_gold_v2_000202_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'precise detail' |
| 1414 | pychrono_manual_gold_v2_000202_07_repair_mixed | expanded ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant'; user: replaced user record wording |
| 1415 | pychrono_manual_gold_v2_000203_01_api2nl_weak | expanded ports source_file |
| 1416 | pychrono_manual_gold_v2_000203_02_api2nl_precise | expanded ports source_file |
| 1417 | pychrono_manual_gold_v2_000203_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1418 | pychrono_manual_gold_v2_000203_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1419 | pychrono_manual_gold_v2_000203_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1420 | pychrono_manual_gold_v2_000203_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1421 | pychrono_manual_gold_v2_000203_07_repair_mixed | expanded ports source_file |
| 1422 | pychrono_manual_gold_v2_000204_01_api2nl_weak | expanded ports source_file |
| 1423 | pychrono_manual_gold_v2_000204_02_api2nl_precise | expanded ports source_file |
| 1424 | pychrono_manual_gold_v2_000204_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1425 | pychrono_manual_gold_v2_000204_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1426 | pychrono_manual_gold_v2_000204_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1427 | pychrono_manual_gold_v2_000204_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1428 | pychrono_manual_gold_v2_000204_07_repair_mixed | expanded ports source_file |
| 1429 | pychrono_manual_gold_v2_000205_01_api2nl_weak | expanded ports source_file |
| 1430 | pychrono_manual_gold_v2_000205_02_api2nl_precise | expanded ports source_file |
| 1431 | pychrono_manual_gold_v2_000205_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1432 | pychrono_manual_gold_v2_000205_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1433 | pychrono_manual_gold_v2_000205_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1434 | pychrono_manual_gold_v2_000205_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1435 | pychrono_manual_gold_v2_000205_07_repair_mixed | expanded ports source_file |
| 1436 | pychrono_manual_gold_v2_000206_01_api2nl_weak | expanded ports source_file |
| 1437 | pychrono_manual_gold_v2_000206_02_api2nl_precise | expanded ports source_file |
| 1438 | pychrono_manual_gold_v2_000206_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1439 | pychrono_manual_gold_v2_000206_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1440 | pychrono_manual_gold_v2_000206_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1441 | pychrono_manual_gold_v2_000206_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1442 | pychrono_manual_gold_v2_000206_07_repair_mixed | expanded ports source_file |
| 1443 | pychrono_manual_gold_v2_000207_01_api2nl_weak | expanded ports source_file |
| 1444 | pychrono_manual_gold_v2_000207_02_api2nl_precise | expanded ports source_file |
| 1445 | pychrono_manual_gold_v2_000207_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1446 | pychrono_manual_gold_v2_000207_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1447 | pychrono_manual_gold_v2_000207_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1448 | pychrono_manual_gold_v2_000207_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1449 | pychrono_manual_gold_v2_000207_07_repair_mixed | expanded ports source_file |
| 1450 | pychrono_manual_gold_v2_000208_01_api2nl_weak | expanded ports source_file |
| 1451 | pychrono_manual_gold_v2_000208_02_api2nl_precise | expanded ports source_file |
| 1452 | pychrono_manual_gold_v2_000208_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 1453 | pychrono_manual_gold_v2_000208_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 1454 | pychrono_manual_gold_v2_000208_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 1455 | pychrono_manual_gold_v2_000208_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'precise detail' |
| 1456 | pychrono_manual_gold_v2_000208_07_repair_mixed | expanded ports source_file |
| 1457 | pychrono_manual_gold_v2_000209_01_api2nl_weak | expanded ports source_file |
| 1458 | pychrono_manual_gold_v2_000209_02_api2nl_precise | expanded ports source_file |
| 1459 | pychrono_manual_gold_v2_000209_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1460 | pychrono_manual_gold_v2_000209_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1461 | pychrono_manual_gold_v2_000209_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1462 | pychrono_manual_gold_v2_000209_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1463 | pychrono_manual_gold_v2_000209_07_repair_mixed | expanded ports source_file |
| 1464 | pychrono_manual_gold_v2_000210_01_api2nl_weak | expanded ports source_file |
| 1465 | pychrono_manual_gold_v2_000210_02_api2nl_precise | expanded ports source_file |
| 1466 | pychrono_manual_gold_v2_000210_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1467 | pychrono_manual_gold_v2_000210_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1468 | pychrono_manual_gold_v2_000210_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1469 | pychrono_manual_gold_v2_000210_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1470 | pychrono_manual_gold_v2_000210_07_repair_mixed | expanded ports source_file |
| 1471 | pychrono_manual_gold_v2_000211_01_api2nl_weak | expanded ports source_file |
| 1472 | pychrono_manual_gold_v2_000211_02_api2nl_precise | expanded ports source_file |
| 1473 | pychrono_manual_gold_v2_000211_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1474 | pychrono_manual_gold_v2_000211_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1475 | pychrono_manual_gold_v2_000211_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1476 | pychrono_manual_gold_v2_000211_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1477 | pychrono_manual_gold_v2_000211_07_repair_mixed | expanded ports source_file |
| 1478 | pychrono_manual_gold_v2_000212_01_api2nl_weak | expanded ports source_file |
| 1479 | pychrono_manual_gold_v2_000212_02_api2nl_precise | expanded ports source_file |
| 1480 | pychrono_manual_gold_v2_000212_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1481 | pychrono_manual_gold_v2_000212_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1482 | pychrono_manual_gold_v2_000212_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1483 | pychrono_manual_gold_v2_000212_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1484 | pychrono_manual_gold_v2_000212_07_repair_mixed | expanded ports source_file |
| 1485 | pychrono_manual_gold_v2_000213_01_api2nl_weak | expanded ports source_file |
| 1486 | pychrono_manual_gold_v2_000213_02_api2nl_precise | expanded ports source_file |
| 1487 | pychrono_manual_gold_v2_000213_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1488 | pychrono_manual_gold_v2_000213_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1489 | pychrono_manual_gold_v2_000213_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1490 | pychrono_manual_gold_v2_000213_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1491 | pychrono_manual_gold_v2_000213_07_repair_mixed | expanded ports source_file |
| 1492 | pychrono_manual_gold_v2_000214_01_api2nl_weak | expanded ports source_file |
| 1493 | pychrono_manual_gold_v2_000214_02_api2nl_precise | expanded ports source_file |
| 1494 | pychrono_manual_gold_v2_000214_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1495 | pychrono_manual_gold_v2_000214_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1496 | pychrono_manual_gold_v2_000214_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1497 | pychrono_manual_gold_v2_000214_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1498 | pychrono_manual_gold_v2_000214_07_repair_mixed | expanded ports source_file |
| 1499 | pychrono_manual_gold_v2_000215_01_api2nl_weak | expanded ports source_file |
| 1500 | pychrono_manual_gold_v2_000215_02_api2nl_precise | expanded ports source_file |
| 1501 | pychrono_manual_gold_v2_000215_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1502 | pychrono_manual_gold_v2_000215_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1503 | pychrono_manual_gold_v2_000215_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1504 | pychrono_manual_gold_v2_000215_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1505 | pychrono_manual_gold_v2_000215_07_repair_mixed | expanded ports source_file |
| 1506 | pychrono_manual_gold_v2_000216_01_api2nl_weak | expanded ports source_file |
| 1507 | pychrono_manual_gold_v2_000216_02_api2nl_precise | expanded ports source_file |
| 1508 | pychrono_manual_gold_v2_000216_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1509 | pychrono_manual_gold_v2_000216_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1510 | pychrono_manual_gold_v2_000216_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1511 | pychrono_manual_gold_v2_000216_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1512 | pychrono_manual_gold_v2_000216_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 1513 | pychrono_manual_gold_v2_000217_01_api2nl_weak | expanded ports source_file |
| 1514 | pychrono_manual_gold_v2_000217_02_api2nl_precise | expanded ports source_file |
| 1515 | pychrono_manual_gold_v2_000217_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1516 | pychrono_manual_gold_v2_000217_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1517 | pychrono_manual_gold_v2_000217_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1518 | pychrono_manual_gold_v2_000217_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1519 | pychrono_manual_gold_v2_000217_07_repair_mixed | expanded ports source_file |
| 1520 | pychrono_manual_gold_v2_000218_01_api2nl_weak | expanded ports source_file |
| 1521 | pychrono_manual_gold_v2_000218_02_api2nl_precise | expanded ports source_file |
| 1522 | pychrono_manual_gold_v2_000218_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1523 | pychrono_manual_gold_v2_000218_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1524 | pychrono_manual_gold_v2_000218_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1525 | pychrono_manual_gold_v2_000218_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1526 | pychrono_manual_gold_v2_000218_07_repair_mixed | expanded ports source_file |
| 1527 | pychrono_manual_gold_v2_000219_01_api2nl_weak | expanded ports source_file |
| 1528 | pychrono_manual_gold_v2_000219_02_api2nl_precise | expanded ports source_file |
| 1529 | pychrono_manual_gold_v2_000219_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1530 | pychrono_manual_gold_v2_000219_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1531 | pychrono_manual_gold_v2_000219_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1532 | pychrono_manual_gold_v2_000219_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1533 | pychrono_manual_gold_v2_000219_07_repair_mixed | expanded ports source_file |
| 1534 | pychrono_manual_gold_v2_000220_01_api2nl_weak | expanded ports source_file |
| 1535 | pychrono_manual_gold_v2_000220_02_api2nl_precise | expanded ports source_file |
| 1536 | pychrono_manual_gold_v2_000220_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1537 | pychrono_manual_gold_v2_000220_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1538 | pychrono_manual_gold_v2_000220_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1539 | pychrono_manual_gold_v2_000220_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1540 | pychrono_manual_gold_v2_000220_07_repair_mixed | expanded ports source_file |
| 1541 | pychrono_manual_gold_v2_000221_01_api2nl_weak | expanded ports source_file |
| 1542 | pychrono_manual_gold_v2_000221_02_api2nl_precise | expanded ports source_file |
| 1543 | pychrono_manual_gold_v2_000221_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1544 | pychrono_manual_gold_v2_000221_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1545 | pychrono_manual_gold_v2_000221_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1546 | pychrono_manual_gold_v2_000221_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1547 | pychrono_manual_gold_v2_000221_07_repair_mixed | expanded ports source_file |
| 1548 | pychrono_manual_gold_v2_000222_01_api2nl_weak | expanded ports source_file |
| 1549 | pychrono_manual_gold_v2_000222_02_api2nl_precise | expanded ports source_file |
| 1550 | pychrono_manual_gold_v2_000222_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1551 | pychrono_manual_gold_v2_000222_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1552 | pychrono_manual_gold_v2_000222_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1553 | pychrono_manual_gold_v2_000222_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1554 | pychrono_manual_gold_v2_000222_07_repair_mixed | expanded ports source_file |
| 1555 | pychrono_manual_gold_v2_000223_01_api2nl_weak | expanded ports source_file |
| 1556 | pychrono_manual_gold_v2_000223_02_api2nl_precise | expanded ports source_file |
| 1557 | pychrono_manual_gold_v2_000223_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1558 | pychrono_manual_gold_v2_000223_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1559 | pychrono_manual_gold_v2_000223_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1560 | pychrono_manual_gold_v2_000223_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1561 | pychrono_manual_gold_v2_000223_07_repair_mixed | expanded ports source_file |
| 1562 | pychrono_manual_gold_v2_000224_01_api2nl_weak | expanded ports source_file |
| 1563 | pychrono_manual_gold_v2_000224_02_api2nl_precise | expanded ports source_file |
| 1564 | pychrono_manual_gold_v2_000224_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1565 | pychrono_manual_gold_v2_000224_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1566 | pychrono_manual_gold_v2_000224_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1567 | pychrono_manual_gold_v2_000224_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1568 | pychrono_manual_gold_v2_000224_07_repair_mixed | expanded ports source_file |
| 1571 | pychrono_manual_gold_v2_000225_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1572 | pychrono_manual_gold_v2_000225_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1573 | pychrono_manual_gold_v2_000225_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1574 | pychrono_manual_gold_v2_000225_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1578 | pychrono_manual_gold_v2_000226_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1579 | pychrono_manual_gold_v2_000226_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1580 | pychrono_manual_gold_v2_000226_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1581 | pychrono_manual_gold_v2_000226_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1585 | pychrono_manual_gold_v2_000227_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 1586 | pychrono_manual_gold_v2_000227_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 1587 | pychrono_manual_gold_v2_000227_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 1588 | pychrono_manual_gold_v2_000227_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1592 | pychrono_manual_gold_v2_000228_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1593 | pychrono_manual_gold_v2_000228_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1594 | pychrono_manual_gold_v2_000228_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1595 | pychrono_manual_gold_v2_000228_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1599 | pychrono_manual_gold_v2_000229_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1600 | pychrono_manual_gold_v2_000229_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1601 | pychrono_manual_gold_v2_000229_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1602 | pychrono_manual_gold_v2_000229_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1606 | pychrono_manual_gold_v2_000230_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 1607 | pychrono_manual_gold_v2_000230_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1608 | pychrono_manual_gold_v2_000230_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 1609 | pychrono_manual_gold_v2_000230_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1613 | pychrono_manual_gold_v2_000231_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1614 | pychrono_manual_gold_v2_000231_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1615 | pychrono_manual_gold_v2_000231_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1616 | pychrono_manual_gold_v2_000231_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1620 | pychrono_manual_gold_v2_000232_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1621 | pychrono_manual_gold_v2_000232_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1622 | pychrono_manual_gold_v2_000232_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1623 | pychrono_manual_gold_v2_000232_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1627 | pychrono_manual_gold_v2_000233_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1628 | pychrono_manual_gold_v2_000233_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1629 | pychrono_manual_gold_v2_000233_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1630 | pychrono_manual_gold_v2_000233_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1634 | pychrono_manual_gold_v2_000234_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1635 | pychrono_manual_gold_v2_000234_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1636 | pychrono_manual_gold_v2_000234_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1637 | pychrono_manual_gold_v2_000234_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1641 | pychrono_manual_gold_v2_000235_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1642 | pychrono_manual_gold_v2_000235_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1643 | pychrono_manual_gold_v2_000235_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1644 | pychrono_manual_gold_v2_000235_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1648 | pychrono_manual_gold_v2_000236_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1649 | pychrono_manual_gold_v2_000236_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1650 | pychrono_manual_gold_v2_000236_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1651 | pychrono_manual_gold_v2_000236_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1655 | pychrono_manual_gold_v2_000237_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1656 | pychrono_manual_gold_v2_000237_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1657 | pychrono_manual_gold_v2_000237_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1658 | pychrono_manual_gold_v2_000237_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1662 | pychrono_manual_gold_v2_000238_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1663 | pychrono_manual_gold_v2_000238_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1664 | pychrono_manual_gold_v2_000238_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1665 | pychrono_manual_gold_v2_000238_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1669 | pychrono_manual_gold_v2_000239_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1670 | pychrono_manual_gold_v2_000239_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1671 | pychrono_manual_gold_v2_000239_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1672 | pychrono_manual_gold_v2_000239_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1676 | pychrono_manual_gold_v2_000240_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1677 | pychrono_manual_gold_v2_000240_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1678 | pychrono_manual_gold_v2_000240_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1679 | pychrono_manual_gold_v2_000240_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1683 | pychrono_manual_gold_v2_000241_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 1684 | pychrono_manual_gold_v2_000241_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 1685 | pychrono_manual_gold_v2_000241_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 1686 | pychrono_manual_gold_v2_000241_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 1688 | pychrono_manual_gold_v2_000242_01_api2nl_weak | fixed standalone_pychrono_ports source_file; user: replaced 'weak detail' |
| 1689 | pychrono_manual_gold_v2_000242_02_api2nl_precise | fixed standalone_pychrono_ports source_file; user: replaced 'precise detail' |
| 1690 | pychrono_manual_gold_v2_000242_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 1691 | pychrono_manual_gold_v2_000242_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 1692 | pychrono_manual_gold_v2_000242_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 1693 | pychrono_manual_gold_v2_000242_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file |
| 1694 | pychrono_manual_gold_v2_000242_07_repair_mixed | fixed standalone_pychrono_ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant' |
| 1695 | pychrono_manual_gold_v2_000243_01_api2nl_weak | fixed standalone_pychrono_ports source_file |
| 1696 | pychrono_manual_gold_v2_000243_02_api2nl_precise | fixed standalone_pychrono_ports source_file |
| 1697 | pychrono_manual_gold_v2_000243_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file |
| 1698 | pychrono_manual_gold_v2_000243_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file |
| 1699 | pychrono_manual_gold_v2_000243_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file |
| 1700 | pychrono_manual_gold_v2_000243_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file |
| 1701 | pychrono_manual_gold_v2_000243_07_repair_mixed | fixed standalone_pychrono_ports source_file |
| 1702 | pychrono_manual_gold_v2_000244_01_api2nl_weak | fixed standalone_pychrono_ports source_file |
| 1703 | pychrono_manual_gold_v2_000244_02_api2nl_precise | fixed standalone_pychrono_ports source_file |
| 1704 | pychrono_manual_gold_v2_000244_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file |
| 1705 | pychrono_manual_gold_v2_000244_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file |
| 1706 | pychrono_manual_gold_v2_000244_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file |
| 1707 | pychrono_manual_gold_v2_000244_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; fixed standalone_pychrono_ports source_file |
| 1708 | pychrono_manual_gold_v2_000244_07_repair_mixed | fixed standalone_pychrono_ports source_file |
| 1709 | pychrono_manual_gold_v2_000245_01_api2nl_weak | expanded ports source_file |
| 1710 | pychrono_manual_gold_v2_000245_02_api2nl_precise | expanded ports source_file |
| 1711 | pychrono_manual_gold_v2_000245_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1712 | pychrono_manual_gold_v2_000245_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1713 | pychrono_manual_gold_v2_000245_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1714 | pychrono_manual_gold_v2_000245_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1715 | pychrono_manual_gold_v2_000245_07_repair_mixed | expanded ports source_file |
| 1716 | pychrono_manual_gold_v2_000246_01_api2nl_weak | expanded ports source_file |
| 1717 | pychrono_manual_gold_v2_000246_02_api2nl_precise | expanded ports source_file |
| 1718 | pychrono_manual_gold_v2_000246_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1719 | pychrono_manual_gold_v2_000246_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1720 | pychrono_manual_gold_v2_000246_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1721 | pychrono_manual_gold_v2_000246_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1722 | pychrono_manual_gold_v2_000246_07_repair_mixed | expanded ports source_file |
| 1723 | pychrono_manual_gold_v2_000247_01_api2nl_weak | expanded ports source_file |
| 1724 | pychrono_manual_gold_v2_000247_02_api2nl_precise | expanded ports source_file |
| 1725 | pychrono_manual_gold_v2_000247_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1726 | pychrono_manual_gold_v2_000247_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1727 | pychrono_manual_gold_v2_000247_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1728 | pychrono_manual_gold_v2_000247_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1729 | pychrono_manual_gold_v2_000247_07_repair_mixed | expanded ports source_file |
| 1730 | pychrono_manual_gold_v2_000248_01_api2nl_weak | expanded ports source_file |
| 1731 | pychrono_manual_gold_v2_000248_02_api2nl_precise | expanded ports source_file |
| 1732 | pychrono_manual_gold_v2_000248_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1733 | pychrono_manual_gold_v2_000248_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1734 | pychrono_manual_gold_v2_000248_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1735 | pychrono_manual_gold_v2_000248_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1736 | pychrono_manual_gold_v2_000248_07_repair_mixed | expanded ports source_file |
| 1737 | pychrono_manual_gold_v2_000249_01_api2nl_weak | expanded ports source_file |
| 1738 | pychrono_manual_gold_v2_000249_02_api2nl_precise | expanded ports source_file |
| 1739 | pychrono_manual_gold_v2_000249_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1740 | pychrono_manual_gold_v2_000249_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1741 | pychrono_manual_gold_v2_000249_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1742 | pychrono_manual_gold_v2_000249_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1743 | pychrono_manual_gold_v2_000249_07_repair_mixed | expanded ports source_file |
| 1744 | pychrono_manual_gold_v2_000250_01_api2nl_weak | expanded ports source_file |
| 1745 | pychrono_manual_gold_v2_000250_02_api2nl_precise | expanded ports source_file |
| 1746 | pychrono_manual_gold_v2_000250_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1747 | pychrono_manual_gold_v2_000250_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1748 | pychrono_manual_gold_v2_000250_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1749 | pychrono_manual_gold_v2_000250_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1750 | pychrono_manual_gold_v2_000250_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 1751 | pychrono_manual_gold_v2_000251_01_api2nl_weak | expanded ports source_file |
| 1752 | pychrono_manual_gold_v2_000251_02_api2nl_precise | expanded ports source_file |
| 1753 | pychrono_manual_gold_v2_000251_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1754 | pychrono_manual_gold_v2_000251_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1755 | pychrono_manual_gold_v2_000251_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1756 | pychrono_manual_gold_v2_000251_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1757 | pychrono_manual_gold_v2_000251_07_repair_mixed | expanded ports source_file |
| 1758 | pychrono_manual_gold_v2_000252_01_api2nl_weak | expanded ports source_file |
| 1759 | pychrono_manual_gold_v2_000252_02_api2nl_precise | expanded ports source_file |
| 1760 | pychrono_manual_gold_v2_000252_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1761 | pychrono_manual_gold_v2_000252_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1762 | pychrono_manual_gold_v2_000252_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1763 | pychrono_manual_gold_v2_000252_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1764 | pychrono_manual_gold_v2_000252_07_repair_mixed | expanded ports source_file |
| 1765 | pychrono_manual_gold_v2_000253_01_api2nl_weak | expanded ports source_file |
| 1766 | pychrono_manual_gold_v2_000253_02_api2nl_precise | expanded ports source_file |
| 1767 | pychrono_manual_gold_v2_000253_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1768 | pychrono_manual_gold_v2_000253_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1769 | pychrono_manual_gold_v2_000253_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1770 | pychrono_manual_gold_v2_000253_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1771 | pychrono_manual_gold_v2_000253_07_repair_mixed | expanded ports source_file |
| 1772 | pychrono_manual_gold_v2_000254_01_api2nl_weak | expanded ports source_file |
| 1773 | pychrono_manual_gold_v2_000254_02_api2nl_precise | expanded ports source_file |
| 1774 | pychrono_manual_gold_v2_000254_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1775 | pychrono_manual_gold_v2_000254_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1776 | pychrono_manual_gold_v2_000254_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1777 | pychrono_manual_gold_v2_000254_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1778 | pychrono_manual_gold_v2_000254_07_repair_mixed | expanded ports source_file |
| 1779 | pychrono_manual_gold_v2_000255_01_api2nl_weak | expanded ports source_file |
| 1780 | pychrono_manual_gold_v2_000255_02_api2nl_precise | expanded ports source_file |
| 1781 | pychrono_manual_gold_v2_000255_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1782 | pychrono_manual_gold_v2_000255_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1783 | pychrono_manual_gold_v2_000255_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1784 | pychrono_manual_gold_v2_000255_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1785 | pychrono_manual_gold_v2_000255_07_repair_mixed | expanded ports source_file |
| 1786 | pychrono_manual_gold_v2_000256_01_api2nl_weak | expanded ports source_file |
| 1787 | pychrono_manual_gold_v2_000256_02_api2nl_precise | expanded ports source_file |
| 1788 | pychrono_manual_gold_v2_000256_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1789 | pychrono_manual_gold_v2_000256_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1790 | pychrono_manual_gold_v2_000256_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1791 | pychrono_manual_gold_v2_000256_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1792 | pychrono_manual_gold_v2_000256_07_repair_mixed | expanded ports source_file |
| 1793 | pychrono_manual_gold_v2_000257_01_api2nl_weak | expanded ports source_file |
| 1794 | pychrono_manual_gold_v2_000257_02_api2nl_precise | expanded ports source_file |
| 1795 | pychrono_manual_gold_v2_000257_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1796 | pychrono_manual_gold_v2_000257_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1797 | pychrono_manual_gold_v2_000257_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1798 | pychrono_manual_gold_v2_000257_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1799 | pychrono_manual_gold_v2_000257_07_repair_mixed | expanded ports source_file |
| 1800 | pychrono_manual_gold_v2_000258_01_api2nl_weak | expanded ports source_file |
| 1801 | pychrono_manual_gold_v2_000258_02_api2nl_precise | expanded ports source_file |
| 1802 | pychrono_manual_gold_v2_000258_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1803 | pychrono_manual_gold_v2_000258_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1804 | pychrono_manual_gold_v2_000258_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1805 | pychrono_manual_gold_v2_000258_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1806 | pychrono_manual_gold_v2_000258_07_repair_mixed | expanded ports source_file |
| 1807 | pychrono_manual_gold_v2_000259_01_api2nl_weak | expanded ports source_file |
| 1808 | pychrono_manual_gold_v2_000259_02_api2nl_precise | expanded ports source_file |
| 1809 | pychrono_manual_gold_v2_000259_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1810 | pychrono_manual_gold_v2_000259_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1811 | pychrono_manual_gold_v2_000259_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1812 | pychrono_manual_gold_v2_000259_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1813 | pychrono_manual_gold_v2_000259_07_repair_mixed | expanded ports source_file |
| 1814 | pychrono_manual_gold_v2_000260_01_api2nl_weak | expanded ports source_file |
| 1815 | pychrono_manual_gold_v2_000260_02_api2nl_precise | expanded ports source_file |
| 1816 | pychrono_manual_gold_v2_000260_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1817 | pychrono_manual_gold_v2_000260_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1818 | pychrono_manual_gold_v2_000260_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1819 | pychrono_manual_gold_v2_000260_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1820 | pychrono_manual_gold_v2_000260_07_repair_mixed | expanded ports source_file |
| 1821 | pychrono_manual_gold_v2_000261_01_api2nl_weak | expanded ports source_file |
| 1822 | pychrono_manual_gold_v2_000261_02_api2nl_precise | expanded ports source_file |
| 1823 | pychrono_manual_gold_v2_000261_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1824 | pychrono_manual_gold_v2_000261_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1825 | pychrono_manual_gold_v2_000261_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1826 | pychrono_manual_gold_v2_000261_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1827 | pychrono_manual_gold_v2_000261_07_repair_mixed | expanded ports source_file |
| 1828 | pychrono_manual_gold_v2_000262_01_api2nl_weak | expanded ports source_file |
| 1829 | pychrono_manual_gold_v2_000262_02_api2nl_precise | expanded ports source_file |
| 1830 | pychrono_manual_gold_v2_000262_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1831 | pychrono_manual_gold_v2_000262_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1832 | pychrono_manual_gold_v2_000262_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1833 | pychrono_manual_gold_v2_000262_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1834 | pychrono_manual_gold_v2_000262_07_repair_mixed | expanded ports source_file |
| 1835 | pychrono_manual_gold_v2_000263_01_api2nl_weak | expanded ports source_file |
| 1836 | pychrono_manual_gold_v2_000263_02_api2nl_precise | expanded ports source_file |
| 1837 | pychrono_manual_gold_v2_000263_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1838 | pychrono_manual_gold_v2_000263_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1839 | pychrono_manual_gold_v2_000263_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1840 | pychrono_manual_gold_v2_000263_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1841 | pychrono_manual_gold_v2_000263_07_repair_mixed | expanded ports source_file |
| 1842 | pychrono_manual_gold_v2_000264_01_api2nl_weak | expanded ports source_file |
| 1843 | pychrono_manual_gold_v2_000264_02_api2nl_precise | expanded ports source_file |
| 1844 | pychrono_manual_gold_v2_000264_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1845 | pychrono_manual_gold_v2_000264_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1846 | pychrono_manual_gold_v2_000264_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1847 | pychrono_manual_gold_v2_000264_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1848 | pychrono_manual_gold_v2_000264_07_repair_mixed | expanded ports source_file |
| 1849 | pychrono_manual_gold_v2_000265_01_api2nl_weak | expanded ports source_file |
| 1850 | pychrono_manual_gold_v2_000265_02_api2nl_precise | expanded ports source_file |
| 1851 | pychrono_manual_gold_v2_000265_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1852 | pychrono_manual_gold_v2_000265_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1853 | pychrono_manual_gold_v2_000265_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1854 | pychrono_manual_gold_v2_000265_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1855 | pychrono_manual_gold_v2_000265_07_repair_mixed | expanded ports source_file |
| 1856 | pychrono_manual_gold_v2_000266_01_api2nl_weak | expanded ports source_file |
| 1857 | pychrono_manual_gold_v2_000266_02_api2nl_precise | expanded ports source_file |
| 1858 | pychrono_manual_gold_v2_000266_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1859 | pychrono_manual_gold_v2_000266_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1860 | pychrono_manual_gold_v2_000266_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1861 | pychrono_manual_gold_v2_000266_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1862 | pychrono_manual_gold_v2_000266_07_repair_mixed | expanded ports source_file |
| 1863 | pychrono_manual_gold_v2_000267_01_api2nl_weak | expanded ports source_file |
| 1864 | pychrono_manual_gold_v2_000267_02_api2nl_precise | expanded ports source_file |
| 1865 | pychrono_manual_gold_v2_000267_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1866 | pychrono_manual_gold_v2_000267_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1867 | pychrono_manual_gold_v2_000267_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1868 | pychrono_manual_gold_v2_000267_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1869 | pychrono_manual_gold_v2_000267_07_repair_mixed | expanded ports source_file |
| 1870 | pychrono_manual_gold_v2_000268_01_api2nl_weak | expanded ports source_file |
| 1871 | pychrono_manual_gold_v2_000268_02_api2nl_precise | expanded ports source_file |
| 1872 | pychrono_manual_gold_v2_000268_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1873 | pychrono_manual_gold_v2_000268_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1874 | pychrono_manual_gold_v2_000268_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1875 | pychrono_manual_gold_v2_000268_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1876 | pychrono_manual_gold_v2_000268_07_repair_mixed | expanded ports source_file |
| 1877 | pychrono_manual_gold_v2_000269_01_api2nl_weak | expanded ports source_file |
| 1878 | pychrono_manual_gold_v2_000269_02_api2nl_precise | expanded ports source_file |
| 1879 | pychrono_manual_gold_v2_000269_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1880 | pychrono_manual_gold_v2_000269_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1881 | pychrono_manual_gold_v2_000269_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1882 | pychrono_manual_gold_v2_000269_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1883 | pychrono_manual_gold_v2_000269_07_repair_mixed | expanded ports source_file |
| 1884 | pychrono_manual_gold_v2_000270_01_api2nl_weak | expanded ports source_file |
| 1885 | pychrono_manual_gold_v2_000270_02_api2nl_precise | expanded ports source_file |
| 1886 | pychrono_manual_gold_v2_000270_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1887 | pychrono_manual_gold_v2_000270_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1888 | pychrono_manual_gold_v2_000270_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1889 | pychrono_manual_gold_v2_000270_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1890 | pychrono_manual_gold_v2_000270_07_repair_mixed | expanded ports source_file |
| 1891 | pychrono_manual_gold_v2_000271_01_api2nl_weak | expanded ports source_file |
| 1892 | pychrono_manual_gold_v2_000271_02_api2nl_precise | expanded ports source_file |
| 1893 | pychrono_manual_gold_v2_000271_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1894 | pychrono_manual_gold_v2_000271_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1895 | pychrono_manual_gold_v2_000271_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1896 | pychrono_manual_gold_v2_000271_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1897 | pychrono_manual_gold_v2_000271_07_repair_mixed | expanded ports source_file |
| 1898 | pychrono_manual_gold_v2_000272_01_api2nl_weak | expanded ports source_file |
| 1899 | pychrono_manual_gold_v2_000272_02_api2nl_precise | expanded ports source_file |
| 1900 | pychrono_manual_gold_v2_000272_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1901 | pychrono_manual_gold_v2_000272_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1902 | pychrono_manual_gold_v2_000272_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1903 | pychrono_manual_gold_v2_000272_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1904 | pychrono_manual_gold_v2_000272_07_repair_mixed | expanded ports source_file |
| 1905 | pychrono_manual_gold_v2_000273_01_api2nl_weak | expanded ports source_file |
| 1906 | pychrono_manual_gold_v2_000273_02_api2nl_precise | expanded ports source_file |
| 1907 | pychrono_manual_gold_v2_000273_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1908 | pychrono_manual_gold_v2_000273_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1909 | pychrono_manual_gold_v2_000273_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1910 | pychrono_manual_gold_v2_000273_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1911 | pychrono_manual_gold_v2_000273_07_repair_mixed | expanded ports source_file |
| 1912 | pychrono_manual_gold_v2_000274_01_api2nl_weak | expanded ports source_file |
| 1913 | pychrono_manual_gold_v2_000274_02_api2nl_precise | expanded ports source_file |
| 1914 | pychrono_manual_gold_v2_000274_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1915 | pychrono_manual_gold_v2_000274_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1916 | pychrono_manual_gold_v2_000274_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1917 | pychrono_manual_gold_v2_000274_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1918 | pychrono_manual_gold_v2_000274_07_repair_mixed | expanded ports source_file |
| 1919 | pychrono_manual_gold_v2_000275_01_api2nl_weak | expanded ports source_file |
| 1920 | pychrono_manual_gold_v2_000275_02_api2nl_precise | expanded ports source_file |
| 1921 | pychrono_manual_gold_v2_000275_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1922 | pychrono_manual_gold_v2_000275_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1923 | pychrono_manual_gold_v2_000275_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1924 | pychrono_manual_gold_v2_000275_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1925 | pychrono_manual_gold_v2_000275_07_repair_mixed | expanded ports source_file |
| 1926 | pychrono_manual_gold_v2_000276_01_api2nl_weak | expanded ports source_file |
| 1927 | pychrono_manual_gold_v2_000276_02_api2nl_precise | expanded ports source_file |
| 1928 | pychrono_manual_gold_v2_000276_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1929 | pychrono_manual_gold_v2_000276_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1930 | pychrono_manual_gold_v2_000276_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1931 | pychrono_manual_gold_v2_000276_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1932 | pychrono_manual_gold_v2_000276_07_repair_mixed | expanded ports source_file |
| 1933 | pychrono_manual_gold_v2_000277_01_api2nl_weak | expanded ports source_file |
| 1934 | pychrono_manual_gold_v2_000277_02_api2nl_precise | expanded ports source_file |
| 1935 | pychrono_manual_gold_v2_000277_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1936 | pychrono_manual_gold_v2_000277_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1937 | pychrono_manual_gold_v2_000277_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1938 | pychrono_manual_gold_v2_000277_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1939 | pychrono_manual_gold_v2_000277_07_repair_mixed | expanded ports source_file |
| 1940 | pychrono_manual_gold_v2_000278_01_api2nl_weak | expanded ports source_file |
| 1941 | pychrono_manual_gold_v2_000278_02_api2nl_precise | expanded ports source_file |
| 1942 | pychrono_manual_gold_v2_000278_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1943 | pychrono_manual_gold_v2_000278_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1944 | pychrono_manual_gold_v2_000278_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1945 | pychrono_manual_gold_v2_000278_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1946 | pychrono_manual_gold_v2_000278_07_repair_mixed | expanded ports source_file |
| 1947 | pychrono_manual_gold_v2_000279_01_api2nl_weak | expanded ports source_file; user: replaced 'weak detail' |
| 1948 | pychrono_manual_gold_v2_000279_02_api2nl_precise | expanded ports source_file; user: replaced 'precise detail' |
| 1949 | pychrono_manual_gold_v2_000279_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 1950 | pychrono_manual_gold_v2_000279_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 1951 | pychrono_manual_gold_v2_000279_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 1952 | pychrono_manual_gold_v2_000279_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1953 | pychrono_manual_gold_v2_000279_07_repair_mixed | expanded ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant' |
| 1954 | pychrono_manual_gold_v2_000280_01_api2nl_weak | expanded ports source_file |
| 1955 | pychrono_manual_gold_v2_000280_02_api2nl_precise | expanded ports source_file |
| 1956 | pychrono_manual_gold_v2_000280_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1957 | pychrono_manual_gold_v2_000280_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1958 | pychrono_manual_gold_v2_000280_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1959 | pychrono_manual_gold_v2_000280_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1960 | pychrono_manual_gold_v2_000280_07_repair_mixed | expanded ports source_file |
| 1961 | pychrono_manual_gold_v2_000281_01_api2nl_weak | expanded ports source_file |
| 1962 | pychrono_manual_gold_v2_000281_02_api2nl_precise | expanded ports source_file |
| 1963 | pychrono_manual_gold_v2_000281_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1964 | pychrono_manual_gold_v2_000281_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1965 | pychrono_manual_gold_v2_000281_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1966 | pychrono_manual_gold_v2_000281_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1967 | pychrono_manual_gold_v2_000281_07_repair_mixed | expanded ports source_file |
| 1968 | pychrono_manual_gold_v2_000282_01_api2nl_weak | expanded ports source_file |
| 1969 | pychrono_manual_gold_v2_000282_02_api2nl_precise | expanded ports source_file |
| 1970 | pychrono_manual_gold_v2_000282_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1971 | pychrono_manual_gold_v2_000282_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1972 | pychrono_manual_gold_v2_000282_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1973 | pychrono_manual_gold_v2_000282_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1974 | pychrono_manual_gold_v2_000282_07_repair_mixed | expanded ports source_file |
| 1975 | pychrono_manual_gold_v2_000283_01_api2nl_weak | expanded ports source_file |
| 1976 | pychrono_manual_gold_v2_000283_02_api2nl_precise | expanded ports source_file |
| 1977 | pychrono_manual_gold_v2_000283_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1978 | pychrono_manual_gold_v2_000283_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1979 | pychrono_manual_gold_v2_000283_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1980 | pychrono_manual_gold_v2_000283_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1981 | pychrono_manual_gold_v2_000283_07_repair_mixed | expanded ports source_file |
| 1982 | pychrono_manual_gold_v2_000284_01_api2nl_weak | expanded ports source_file |
| 1983 | pychrono_manual_gold_v2_000284_02_api2nl_precise | expanded ports source_file |
| 1984 | pychrono_manual_gold_v2_000284_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1985 | pychrono_manual_gold_v2_000284_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1986 | pychrono_manual_gold_v2_000284_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1987 | pychrono_manual_gold_v2_000284_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1988 | pychrono_manual_gold_v2_000284_07_repair_mixed | expanded ports source_file |
| 1989 | pychrono_manual_gold_v2_000285_01_api2nl_weak | expanded ports source_file |
| 1990 | pychrono_manual_gold_v2_000285_02_api2nl_precise | expanded ports source_file |
| 1991 | pychrono_manual_gold_v2_000285_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1992 | pychrono_manual_gold_v2_000285_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1993 | pychrono_manual_gold_v2_000285_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1994 | pychrono_manual_gold_v2_000285_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1995 | pychrono_manual_gold_v2_000285_07_repair_mixed | expanded ports source_file |
| 1996 | pychrono_manual_gold_v2_000286_01_api2nl_weak | expanded ports source_file |
| 1997 | pychrono_manual_gold_v2_000286_02_api2nl_precise | expanded ports source_file |
| 1998 | pychrono_manual_gold_v2_000286_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 1999 | pychrono_manual_gold_v2_000286_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2000 | pychrono_manual_gold_v2_000286_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2001 | pychrono_manual_gold_v2_000286_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2002 | pychrono_manual_gold_v2_000286_07_repair_mixed | expanded ports source_file |
| 2003 | pychrono_manual_gold_v2_000287_01_api2nl_weak | expanded ports source_file |
| 2004 | pychrono_manual_gold_v2_000287_02_api2nl_precise | expanded ports source_file |
| 2005 | pychrono_manual_gold_v2_000287_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2006 | pychrono_manual_gold_v2_000287_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2007 | pychrono_manual_gold_v2_000287_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2008 | pychrono_manual_gold_v2_000287_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2009 | pychrono_manual_gold_v2_000287_07_repair_mixed | expanded ports source_file |
| 2010 | pychrono_manual_gold_v2_000288_01_api2nl_weak | expanded ports source_file |
| 2011 | pychrono_manual_gold_v2_000288_02_api2nl_precise | expanded ports source_file |
| 2012 | pychrono_manual_gold_v2_000288_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2013 | pychrono_manual_gold_v2_000288_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2014 | pychrono_manual_gold_v2_000288_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2015 | pychrono_manual_gold_v2_000288_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2016 | pychrono_manual_gold_v2_000288_07_repair_mixed | expanded ports source_file |
| 2017 | pychrono_manual_gold_v2_000289_01_api2nl_weak | expanded ports source_file |
| 2018 | pychrono_manual_gold_v2_000289_02_api2nl_precise | expanded ports source_file |
| 2019 | pychrono_manual_gold_v2_000289_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2020 | pychrono_manual_gold_v2_000289_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2021 | pychrono_manual_gold_v2_000289_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2022 | pychrono_manual_gold_v2_000289_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2023 | pychrono_manual_gold_v2_000289_07_repair_mixed | expanded ports source_file; user: replaced 'training example' |
| 2024 | pychrono_manual_gold_v2_000290_01_api2nl_weak | expanded ports source_file |
| 2025 | pychrono_manual_gold_v2_000290_02_api2nl_precise | expanded ports source_file |
| 2026 | pychrono_manual_gold_v2_000290_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2027 | pychrono_manual_gold_v2_000290_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2028 | pychrono_manual_gold_v2_000290_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2029 | pychrono_manual_gold_v2_000290_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2030 | pychrono_manual_gold_v2_000290_07_repair_mixed | expanded ports source_file |
| 2031 | pychrono_manual_gold_v2_000291_01_api2nl_weak | expanded ports source_file |
| 2032 | pychrono_manual_gold_v2_000291_02_api2nl_precise | expanded ports source_file |
| 2033 | pychrono_manual_gold_v2_000291_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2034 | pychrono_manual_gold_v2_000291_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2035 | pychrono_manual_gold_v2_000291_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2036 | pychrono_manual_gold_v2_000291_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2037 | pychrono_manual_gold_v2_000291_07_repair_mixed | expanded ports source_file |
| 2038 | pychrono_manual_gold_v2_000292_01_api2nl_weak | expanded ports source_file |
| 2039 | pychrono_manual_gold_v2_000292_02_api2nl_precise | expanded ports source_file |
| 2040 | pychrono_manual_gold_v2_000292_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2041 | pychrono_manual_gold_v2_000292_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2042 | pychrono_manual_gold_v2_000292_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2043 | pychrono_manual_gold_v2_000292_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2044 | pychrono_manual_gold_v2_000292_07_repair_mixed | expanded ports source_file |
| 2045 | pychrono_manual_gold_v2_000293_01_api2nl_weak | expanded ports source_file |
| 2046 | pychrono_manual_gold_v2_000293_02_api2nl_precise | expanded ports source_file |
| 2047 | pychrono_manual_gold_v2_000293_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2048 | pychrono_manual_gold_v2_000293_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2049 | pychrono_manual_gold_v2_000293_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2050 | pychrono_manual_gold_v2_000293_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2051 | pychrono_manual_gold_v2_000293_07_repair_mixed | expanded ports source_file |
| 2052 | pychrono_manual_gold_v2_000294_01_api2nl_weak | expanded ports source_file |
| 2053 | pychrono_manual_gold_v2_000294_02_api2nl_precise | expanded ports source_file |
| 2054 | pychrono_manual_gold_v2_000294_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2055 | pychrono_manual_gold_v2_000294_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2056 | pychrono_manual_gold_v2_000294_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2057 | pychrono_manual_gold_v2_000294_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2058 | pychrono_manual_gold_v2_000294_07_repair_mixed | expanded ports source_file |
| 2059 | pychrono_manual_gold_v2_000295_01_api2nl_weak | expanded ports source_file |
| 2060 | pychrono_manual_gold_v2_000295_02_api2nl_precise | expanded ports source_file |
| 2061 | pychrono_manual_gold_v2_000295_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2062 | pychrono_manual_gold_v2_000295_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2063 | pychrono_manual_gold_v2_000295_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2064 | pychrono_manual_gold_v2_000295_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2065 | pychrono_manual_gold_v2_000295_07_repair_mixed | expanded ports source_file |
| 2066 | pychrono_manual_gold_v2_000296_01_api2nl_weak | expanded ports source_file |
| 2067 | pychrono_manual_gold_v2_000296_02_api2nl_precise | expanded ports source_file |
| 2068 | pychrono_manual_gold_v2_000296_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2069 | pychrono_manual_gold_v2_000296_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2070 | pychrono_manual_gold_v2_000296_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2071 | pychrono_manual_gold_v2_000296_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2072 | pychrono_manual_gold_v2_000296_07_repair_mixed | expanded ports source_file |
| 2073 | pychrono_manual_gold_v2_000297_01_api2nl_weak | expanded ports source_file |
| 2074 | pychrono_manual_gold_v2_000297_02_api2nl_precise | expanded ports source_file |
| 2075 | pychrono_manual_gold_v2_000297_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2076 | pychrono_manual_gold_v2_000297_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2077 | pychrono_manual_gold_v2_000297_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2078 | pychrono_manual_gold_v2_000297_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2079 | pychrono_manual_gold_v2_000297_07_repair_mixed | expanded ports source_file |
| 2080 | pychrono_manual_gold_v2_000298_01_api2nl_weak | expanded ports source_file |
| 2081 | pychrono_manual_gold_v2_000298_02_api2nl_precise | expanded ports source_file |
| 2082 | pychrono_manual_gold_v2_000298_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2083 | pychrono_manual_gold_v2_000298_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2084 | pychrono_manual_gold_v2_000298_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2085 | pychrono_manual_gold_v2_000298_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2086 | pychrono_manual_gold_v2_000298_07_repair_mixed | expanded ports source_file |
| 2087 | pychrono_manual_gold_v2_000299_01_api2nl_weak | expanded ports source_file |
| 2088 | pychrono_manual_gold_v2_000299_02_api2nl_precise | expanded ports source_file |
| 2089 | pychrono_manual_gold_v2_000299_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2090 | pychrono_manual_gold_v2_000299_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2091 | pychrono_manual_gold_v2_000299_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2092 | pychrono_manual_gold_v2_000299_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2093 | pychrono_manual_gold_v2_000299_07_repair_mixed | expanded ports source_file |
| 2094 | pychrono_manual_gold_v2_000300_01_api2nl_weak | expanded ports source_file |
| 2095 | pychrono_manual_gold_v2_000300_02_api2nl_precise | expanded ports source_file |
| 2096 | pychrono_manual_gold_v2_000300_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2097 | pychrono_manual_gold_v2_000300_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2098 | pychrono_manual_gold_v2_000300_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2099 | pychrono_manual_gold_v2_000300_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2100 | pychrono_manual_gold_v2_000300_07_repair_mixed | expanded ports source_file |
| 2101 | pychrono_manual_gold_v2_000301_01_api2nl_weak | expanded ports source_file |
| 2102 | pychrono_manual_gold_v2_000301_02_api2nl_precise | expanded ports source_file |
| 2103 | pychrono_manual_gold_v2_000301_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2104 | pychrono_manual_gold_v2_000301_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2105 | pychrono_manual_gold_v2_000301_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2106 | pychrono_manual_gold_v2_000301_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2107 | pychrono_manual_gold_v2_000301_07_repair_mixed | expanded ports source_file |
| 2108 | pychrono_manual_gold_v2_000302_01_api2nl_weak | expanded ports source_file |
| 2109 | pychrono_manual_gold_v2_000302_02_api2nl_precise | expanded ports source_file |
| 2110 | pychrono_manual_gold_v2_000302_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2111 | pychrono_manual_gold_v2_000302_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2112 | pychrono_manual_gold_v2_000302_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2113 | pychrono_manual_gold_v2_000302_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2114 | pychrono_manual_gold_v2_000302_07_repair_mixed | expanded ports source_file |
| 2115 | pychrono_manual_gold_v2_000303_01_api2nl_weak | expanded ports source_file |
| 2116 | pychrono_manual_gold_v2_000303_02_api2nl_precise | expanded ports source_file |
| 2117 | pychrono_manual_gold_v2_000303_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2118 | pychrono_manual_gold_v2_000303_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2119 | pychrono_manual_gold_v2_000303_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2120 | pychrono_manual_gold_v2_000303_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2121 | pychrono_manual_gold_v2_000303_07_repair_mixed | expanded ports source_file |
| 2122 | pychrono_manual_gold_v2_000304_01_api2nl_weak | expanded ports source_file |
| 2123 | pychrono_manual_gold_v2_000304_02_api2nl_precise | expanded ports source_file |
| 2124 | pychrono_manual_gold_v2_000304_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2125 | pychrono_manual_gold_v2_000304_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2126 | pychrono_manual_gold_v2_000304_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2127 | pychrono_manual_gold_v2_000304_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2128 | pychrono_manual_gold_v2_000304_07_repair_mixed | expanded ports source_file |
| 2131 | pychrono_manual_gold_v2_000305_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 2132 | pychrono_manual_gold_v2_000305_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 2133 | pychrono_manual_gold_v2_000305_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 2134 | pychrono_manual_gold_v2_000305_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 2138 | pychrono_manual_gold_v2_000306_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 2139 | pychrono_manual_gold_v2_000306_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 2140 | pychrono_manual_gold_v2_000306_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 2141 | pychrono_manual_gold_v2_000306_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 2145 | pychrono_manual_gold_v2_000307_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 2146 | pychrono_manual_gold_v2_000307_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 2147 | pychrono_manual_gold_v2_000307_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 2148 | pychrono_manual_gold_v2_000307_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 2150 | pychrono_manual_gold_v2_000308_01_api2nl_weak | expanded ports source_file |
| 2151 | pychrono_manual_gold_v2_000308_02_api2nl_precise | expanded ports source_file |
| 2152 | pychrono_manual_gold_v2_000308_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2153 | pychrono_manual_gold_v2_000308_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2154 | pychrono_manual_gold_v2_000308_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2155 | pychrono_manual_gold_v2_000308_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2156 | pychrono_manual_gold_v2_000308_07_repair_mixed | expanded ports source_file |
| 2157 | pychrono_manual_gold_v2_000309_01_api2nl_weak | expanded ports source_file |
| 2158 | pychrono_manual_gold_v2_000309_02_api2nl_precise | expanded ports source_file |
| 2159 | pychrono_manual_gold_v2_000309_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2160 | pychrono_manual_gold_v2_000309_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2161 | pychrono_manual_gold_v2_000309_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2162 | pychrono_manual_gold_v2_000309_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2163 | pychrono_manual_gold_v2_000309_07_repair_mixed | expanded ports source_file |
| 2164 | pychrono_manual_gold_v2_000310_01_api2nl_weak | expanded ports source_file; user: replaced 'weak detail' |
| 2165 | pychrono_manual_gold_v2_000310_02_api2nl_precise | expanded ports source_file; user: replaced 'precise detail' |
| 2166 | pychrono_manual_gold_v2_000310_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 2167 | pychrono_manual_gold_v2_000310_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 2168 | pychrono_manual_gold_v2_000310_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 2169 | pychrono_manual_gold_v2_000310_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'precise detail' |
| 2170 | pychrono_manual_gold_v2_000310_07_repair_mixed | expanded ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant' |
| 2171 | pychrono_manual_gold_v2_000311_01_api2nl_weak | expanded ports source_file |
| 2172 | pychrono_manual_gold_v2_000311_02_api2nl_precise | expanded ports source_file |
| 2173 | pychrono_manual_gold_v2_000311_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2174 | pychrono_manual_gold_v2_000311_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2175 | pychrono_manual_gold_v2_000311_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2176 | pychrono_manual_gold_v2_000311_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2177 | pychrono_manual_gold_v2_000311_07_repair_mixed | expanded ports source_file |
| 2178 | pychrono_manual_gold_v2_000312_01_api2nl_weak | expanded ports source_file |
| 2179 | pychrono_manual_gold_v2_000312_02_api2nl_precise | expanded ports source_file |
| 2180 | pychrono_manual_gold_v2_000312_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2181 | pychrono_manual_gold_v2_000312_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2182 | pychrono_manual_gold_v2_000312_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2183 | pychrono_manual_gold_v2_000312_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2184 | pychrono_manual_gold_v2_000312_07_repair_mixed | expanded ports source_file |
| 2185 | pychrono_manual_gold_v2_000313_01_api2nl_weak | expanded ports source_file |
| 2186 | pychrono_manual_gold_v2_000313_02_api2nl_precise | expanded ports source_file |
| 2187 | pychrono_manual_gold_v2_000313_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2188 | pychrono_manual_gold_v2_000313_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2189 | pychrono_manual_gold_v2_000313_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2190 | pychrono_manual_gold_v2_000313_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2191 | pychrono_manual_gold_v2_000313_07_repair_mixed | expanded ports source_file |
| 2192 | pychrono_manual_gold_v2_000314_01_api2nl_weak | expanded ports source_file |
| 2193 | pychrono_manual_gold_v2_000314_02_api2nl_precise | expanded ports source_file |
| 2194 | pychrono_manual_gold_v2_000314_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 2195 | pychrono_manual_gold_v2_000314_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 2196 | pychrono_manual_gold_v2_000314_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 2197 | pychrono_manual_gold_v2_000314_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'precise detail' |
| 2198 | pychrono_manual_gold_v2_000314_07_repair_mixed | expanded ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant' |
| 2199 | pychrono_manual_gold_v2_000315_01_api2nl_weak | expanded ports source_file |
| 2200 | pychrono_manual_gold_v2_000315_02_api2nl_precise | expanded ports source_file |
| 2201 | pychrono_manual_gold_v2_000315_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2202 | pychrono_manual_gold_v2_000315_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2203 | pychrono_manual_gold_v2_000315_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2204 | pychrono_manual_gold_v2_000315_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2205 | pychrono_manual_gold_v2_000315_07_repair_mixed | expanded ports source_file |
| 2206 | pychrono_manual_gold_v2_000316_01_api2nl_weak | expanded ports source_file |
| 2207 | pychrono_manual_gold_v2_000316_02_api2nl_precise | expanded ports source_file |
| 2208 | pychrono_manual_gold_v2_000316_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2209 | pychrono_manual_gold_v2_000316_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2210 | pychrono_manual_gold_v2_000316_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2211 | pychrono_manual_gold_v2_000316_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2212 | pychrono_manual_gold_v2_000316_07_repair_mixed | expanded ports source_file |
| 2213 | pychrono_manual_gold_v2_000317_01_api2nl_weak | expanded ports source_file |
| 2214 | pychrono_manual_gold_v2_000317_02_api2nl_precise | expanded ports source_file |
| 2215 | pychrono_manual_gold_v2_000317_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2216 | pychrono_manual_gold_v2_000317_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2217 | pychrono_manual_gold_v2_000317_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2218 | pychrono_manual_gold_v2_000317_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2219 | pychrono_manual_gold_v2_000317_07_repair_mixed | expanded ports source_file |
| 2220 | pychrono_manual_gold_v2_000318_01_api2nl_weak | expanded ports source_file |
| 2221 | pychrono_manual_gold_v2_000318_02_api2nl_precise | expanded ports source_file |
| 2222 | pychrono_manual_gold_v2_000318_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2223 | pychrono_manual_gold_v2_000318_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2224 | pychrono_manual_gold_v2_000318_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2225 | pychrono_manual_gold_v2_000318_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2226 | pychrono_manual_gold_v2_000318_07_repair_mixed | expanded ports source_file |
| 2227 | pychrono_manual_gold_v2_000319_01_api2nl_weak | expanded ports source_file |
| 2228 | pychrono_manual_gold_v2_000319_02_api2nl_precise | expanded ports source_file |
| 2229 | pychrono_manual_gold_v2_000319_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2230 | pychrono_manual_gold_v2_000319_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2231 | pychrono_manual_gold_v2_000319_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2232 | pychrono_manual_gold_v2_000319_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2233 | pychrono_manual_gold_v2_000319_07_repair_mixed | expanded ports source_file |
| 2234 | pychrono_manual_gold_v2_000320_01_api2nl_weak | expanded ports source_file |
| 2235 | pychrono_manual_gold_v2_000320_02_api2nl_precise | expanded ports source_file |
| 2236 | pychrono_manual_gold_v2_000320_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2237 | pychrono_manual_gold_v2_000320_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2238 | pychrono_manual_gold_v2_000320_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2239 | pychrono_manual_gold_v2_000320_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2240 | pychrono_manual_gold_v2_000320_07_repair_mixed | expanded ports source_file |
| 2241 | pychrono_manual_gold_v2_000321_01_api2nl_weak | expanded ports source_file |
| 2242 | pychrono_manual_gold_v2_000321_02_api2nl_precise | expanded ports source_file |
| 2243 | pychrono_manual_gold_v2_000321_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2244 | pychrono_manual_gold_v2_000321_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2245 | pychrono_manual_gold_v2_000321_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2246 | pychrono_manual_gold_v2_000321_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2247 | pychrono_manual_gold_v2_000321_07_repair_mixed | expanded ports source_file |
| 2248 | pychrono_manual_gold_v2_000322_01_api2nl_weak | expanded ports source_file |
| 2249 | pychrono_manual_gold_v2_000322_02_api2nl_precise | expanded ports source_file |
| 2250 | pychrono_manual_gold_v2_000322_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2251 | pychrono_manual_gold_v2_000322_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2252 | pychrono_manual_gold_v2_000322_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2253 | pychrono_manual_gold_v2_000322_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2254 | pychrono_manual_gold_v2_000322_07_repair_mixed | expanded ports source_file |
| 2255 | pychrono_manual_gold_v2_000323_01_api2nl_weak | expanded ports source_file |
| 2256 | pychrono_manual_gold_v2_000323_02_api2nl_precise | expanded ports source_file |
| 2257 | pychrono_manual_gold_v2_000323_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2258 | pychrono_manual_gold_v2_000323_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2259 | pychrono_manual_gold_v2_000323_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2260 | pychrono_manual_gold_v2_000323_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2261 | pychrono_manual_gold_v2_000323_07_repair_mixed | expanded ports source_file |
| 2262 | pychrono_manual_gold_v2_000324_01_api2nl_weak | expanded ports source_file |
| 2263 | pychrono_manual_gold_v2_000324_02_api2nl_precise | expanded ports source_file |
| 2264 | pychrono_manual_gold_v2_000324_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2265 | pychrono_manual_gold_v2_000324_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2266 | pychrono_manual_gold_v2_000324_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2267 | pychrono_manual_gold_v2_000324_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2268 | pychrono_manual_gold_v2_000324_07_repair_mixed | expanded ports source_file |
| 2269 | pychrono_manual_gold_v2_000325_01_api2nl_weak | expanded ports source_file |
| 2270 | pychrono_manual_gold_v2_000325_02_api2nl_precise | expanded ports source_file |
| 2271 | pychrono_manual_gold_v2_000325_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2272 | pychrono_manual_gold_v2_000325_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2273 | pychrono_manual_gold_v2_000325_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2274 | pychrono_manual_gold_v2_000325_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2275 | pychrono_manual_gold_v2_000325_07_repair_mixed | expanded ports source_file |
| 2276 | pychrono_manual_gold_v2_000326_01_api2nl_weak | expanded ports source_file |
| 2277 | pychrono_manual_gold_v2_000326_02_api2nl_precise | expanded ports source_file |
| 2278 | pychrono_manual_gold_v2_000326_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2279 | pychrono_manual_gold_v2_000326_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2280 | pychrono_manual_gold_v2_000326_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2281 | pychrono_manual_gold_v2_000326_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2282 | pychrono_manual_gold_v2_000326_07_repair_mixed | expanded ports source_file |
| 2283 | pychrono_manual_gold_v2_000327_01_api2nl_weak | expanded ports source_file |
| 2284 | pychrono_manual_gold_v2_000327_02_api2nl_precise | expanded ports source_file |
| 2285 | pychrono_manual_gold_v2_000327_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2286 | pychrono_manual_gold_v2_000327_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2287 | pychrono_manual_gold_v2_000327_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2288 | pychrono_manual_gold_v2_000327_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2289 | pychrono_manual_gold_v2_000327_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2290 | pychrono_manual_gold_v2_000328_01_api2nl_weak | expanded ports source_file |
| 2291 | pychrono_manual_gold_v2_000328_02_api2nl_precise | expanded ports source_file |
| 2292 | pychrono_manual_gold_v2_000328_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2293 | pychrono_manual_gold_v2_000328_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2294 | pychrono_manual_gold_v2_000328_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2295 | pychrono_manual_gold_v2_000328_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2296 | pychrono_manual_gold_v2_000328_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2297 | pychrono_manual_gold_v2_000329_01_api2nl_weak | expanded ports source_file; user: replaced 'weak detail' |
| 2298 | pychrono_manual_gold_v2_000329_02_api2nl_precise | expanded ports source_file; user: replaced 'precise detail' |
| 2299 | pychrono_manual_gold_v2_000329_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'weak detail' |
| 2300 | pychrono_manual_gold_v2_000329_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2api variant'; user: replaced 'precise detail' |
| 2301 | pychrono_manual_gold_v2_000329_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'weak detail' |
| 2302 | pychrono_manual_gold_v2_000329_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: replaced 'nl2code variant'; user: replaced 'precise detail' |
| 2303 | pychrono_manual_gold_v2_000329_07_repair_mixed | expanded ports source_file; user: replaced 'mixed detail'; user: replaced 'repair variant' |
| 2304 | pychrono_manual_gold_v2_000330_01_api2nl_weak | expanded ports source_file |
| 2305 | pychrono_manual_gold_v2_000330_02_api2nl_precise | expanded ports source_file |
| 2306 | pychrono_manual_gold_v2_000330_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2307 | pychrono_manual_gold_v2_000330_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2308 | pychrono_manual_gold_v2_000330_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2309 | pychrono_manual_gold_v2_000330_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2310 | pychrono_manual_gold_v2_000330_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2311 | pychrono_manual_gold_v2_000331_01_api2nl_weak | expanded ports source_file |
| 2312 | pychrono_manual_gold_v2_000331_02_api2nl_precise | expanded ports source_file |
| 2313 | pychrono_manual_gold_v2_000331_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2314 | pychrono_manual_gold_v2_000331_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2315 | pychrono_manual_gold_v2_000331_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2316 | pychrono_manual_gold_v2_000331_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2317 | pychrono_manual_gold_v2_000331_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2318 | pychrono_manual_gold_v2_000332_01_api2nl_weak | expanded ports source_file |
| 2319 | pychrono_manual_gold_v2_000332_02_api2nl_precise | expanded ports source_file |
| 2320 | pychrono_manual_gold_v2_000332_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2321 | pychrono_manual_gold_v2_000332_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2322 | pychrono_manual_gold_v2_000332_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2323 | pychrono_manual_gold_v2_000332_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2324 | pychrono_manual_gold_v2_000332_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2325 | pychrono_manual_gold_v2_000333_01_api2nl_weak | expanded ports source_file |
| 2326 | pychrono_manual_gold_v2_000333_02_api2nl_precise | expanded ports source_file |
| 2327 | pychrono_manual_gold_v2_000333_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2328 | pychrono_manual_gold_v2_000333_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2329 | pychrono_manual_gold_v2_000333_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2330 | pychrono_manual_gold_v2_000333_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2331 | pychrono_manual_gold_v2_000333_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2332 | pychrono_manual_gold_v2_000334_01_api2nl_weak | expanded ports source_file |
| 2333 | pychrono_manual_gold_v2_000334_02_api2nl_precise | expanded ports source_file |
| 2334 | pychrono_manual_gold_v2_000334_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2335 | pychrono_manual_gold_v2_000334_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2336 | pychrono_manual_gold_v2_000334_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2337 | pychrono_manual_gold_v2_000334_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2338 | pychrono_manual_gold_v2_000334_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2339 | pychrono_manual_gold_v2_000335_01_api2nl_weak | expanded ports source_file |
| 2340 | pychrono_manual_gold_v2_000335_02_api2nl_precise | expanded ports source_file |
| 2341 | pychrono_manual_gold_v2_000335_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2342 | pychrono_manual_gold_v2_000335_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2343 | pychrono_manual_gold_v2_000335_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2344 | pychrono_manual_gold_v2_000335_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2345 | pychrono_manual_gold_v2_000335_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2346 | pychrono_manual_gold_v2_000336_01_api2nl_weak | expanded ports source_file |
| 2347 | pychrono_manual_gold_v2_000336_02_api2nl_precise | expanded ports source_file |
| 2348 | pychrono_manual_gold_v2_000336_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2349 | pychrono_manual_gold_v2_000336_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2350 | pychrono_manual_gold_v2_000336_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2351 | pychrono_manual_gold_v2_000336_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2352 | pychrono_manual_gold_v2_000336_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2353 | pychrono_manual_gold_v2_000337_01_api2nl_weak | expanded ports source_file |
| 2354 | pychrono_manual_gold_v2_000337_02_api2nl_precise | expanded ports source_file |
| 2355 | pychrono_manual_gold_v2_000337_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2356 | pychrono_manual_gold_v2_000337_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2357 | pychrono_manual_gold_v2_000337_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2358 | pychrono_manual_gold_v2_000337_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2359 | pychrono_manual_gold_v2_000337_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2360 | pychrono_manual_gold_v2_000338_01_api2nl_weak | expanded ports source_file |
| 2361 | pychrono_manual_gold_v2_000338_02_api2nl_precise | expanded ports source_file |
| 2362 | pychrono_manual_gold_v2_000338_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2363 | pychrono_manual_gold_v2_000338_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2364 | pychrono_manual_gold_v2_000338_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2365 | pychrono_manual_gold_v2_000338_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2366 | pychrono_manual_gold_v2_000338_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2367 | pychrono_manual_gold_v2_000339_01_api2nl_weak | expanded ports source_file |
| 2368 | pychrono_manual_gold_v2_000339_02_api2nl_precise | expanded ports source_file |
| 2369 | pychrono_manual_gold_v2_000339_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2370 | pychrono_manual_gold_v2_000339_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2371 | pychrono_manual_gold_v2_000339_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2372 | pychrono_manual_gold_v2_000339_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2373 | pychrono_manual_gold_v2_000339_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2374 | pychrono_manual_gold_v2_000340_01_api2nl_weak | expanded ports source_file |
| 2375 | pychrono_manual_gold_v2_000340_02_api2nl_precise | expanded ports source_file |
| 2376 | pychrono_manual_gold_v2_000340_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2377 | pychrono_manual_gold_v2_000340_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2378 | pychrono_manual_gold_v2_000340_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2379 | pychrono_manual_gold_v2_000340_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2380 | pychrono_manual_gold_v2_000340_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2381 | pychrono_manual_gold_v2_000341_01_api2nl_weak | expanded ports source_file |
| 2382 | pychrono_manual_gold_v2_000341_02_api2nl_precise | expanded ports source_file |
| 2383 | pychrono_manual_gold_v2_000341_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2384 | pychrono_manual_gold_v2_000341_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2385 | pychrono_manual_gold_v2_000341_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2386 | pychrono_manual_gold_v2_000341_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2387 | pychrono_manual_gold_v2_000341_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2388 | pychrono_manual_gold_v2_000342_01_api2nl_weak | expanded ports source_file |
| 2389 | pychrono_manual_gold_v2_000342_02_api2nl_precise | expanded ports source_file |
| 2390 | pychrono_manual_gold_v2_000342_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2391 | pychrono_manual_gold_v2_000342_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2392 | pychrono_manual_gold_v2_000342_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2393 | pychrono_manual_gold_v2_000342_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2394 | pychrono_manual_gold_v2_000342_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2395 | pychrono_manual_gold_v2_000343_01_api2nl_weak | expanded ports source_file |
| 2396 | pychrono_manual_gold_v2_000343_02_api2nl_precise | expanded ports source_file |
| 2397 | pychrono_manual_gold_v2_000343_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2398 | pychrono_manual_gold_v2_000343_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2399 | pychrono_manual_gold_v2_000343_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2400 | pychrono_manual_gold_v2_000343_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2401 | pychrono_manual_gold_v2_000343_07_repair_mixed | expanded ports source_file |
| 2402 | pychrono_manual_gold_v2_000344_01_api2nl_weak | expanded ports source_file |
| 2403 | pychrono_manual_gold_v2_000344_02_api2nl_precise | expanded ports source_file |
| 2404 | pychrono_manual_gold_v2_000344_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2405 | pychrono_manual_gold_v2_000344_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2406 | pychrono_manual_gold_v2_000344_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2407 | pychrono_manual_gold_v2_000344_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2408 | pychrono_manual_gold_v2_000344_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2409 | pychrono_manual_gold_v2_000365_01_api2nl_weak | expanded ports source_file |
| 2410 | pychrono_manual_gold_v2_000365_02_api2nl_precise | expanded ports source_file |
| 2411 | pychrono_manual_gold_v2_000365_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2412 | pychrono_manual_gold_v2_000365_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2413 | pychrono_manual_gold_v2_000365_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2414 | pychrono_manual_gold_v2_000365_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2415 | pychrono_manual_gold_v2_000365_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2416 | pychrono_manual_gold_v2_000366_01_api2nl_weak | expanded ports source_file |
| 2417 | pychrono_manual_gold_v2_000366_02_api2nl_precise | expanded ports source_file |
| 2418 | pychrono_manual_gold_v2_000366_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2419 | pychrono_manual_gold_v2_000366_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2420 | pychrono_manual_gold_v2_000366_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2421 | pychrono_manual_gold_v2_000366_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2422 | pychrono_manual_gold_v2_000366_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2423 | pychrono_manual_gold_v2_000367_01_api2nl_weak | expanded ports source_file |
| 2424 | pychrono_manual_gold_v2_000367_02_api2nl_precise | expanded ports source_file |
| 2425 | pychrono_manual_gold_v2_000367_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2426 | pychrono_manual_gold_v2_000367_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2427 | pychrono_manual_gold_v2_000367_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2428 | pychrono_manual_gold_v2_000367_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2429 | pychrono_manual_gold_v2_000367_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2430 | pychrono_manual_gold_v2_000368_01_api2nl_weak | expanded ports source_file |
| 2431 | pychrono_manual_gold_v2_000368_02_api2nl_precise | expanded ports source_file |
| 2432 | pychrono_manual_gold_v2_000368_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2433 | pychrono_manual_gold_v2_000368_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2434 | pychrono_manual_gold_v2_000368_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2435 | pychrono_manual_gold_v2_000368_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2436 | pychrono_manual_gold_v2_000368_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2437 | pychrono_manual_gold_v2_000369_01_api2nl_weak | expanded ports source_file |
| 2438 | pychrono_manual_gold_v2_000369_02_api2nl_precise | expanded ports source_file |
| 2439 | pychrono_manual_gold_v2_000369_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2440 | pychrono_manual_gold_v2_000369_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2441 | pychrono_manual_gold_v2_000369_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2442 | pychrono_manual_gold_v2_000369_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2443 | pychrono_manual_gold_v2_000369_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2444 | pychrono_manual_gold_v2_000370_01_api2nl_weak | expanded ports source_file |
| 2445 | pychrono_manual_gold_v2_000370_02_api2nl_precise | expanded ports source_file |
| 2446 | pychrono_manual_gold_v2_000370_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2447 | pychrono_manual_gold_v2_000370_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2448 | pychrono_manual_gold_v2_000370_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2449 | pychrono_manual_gold_v2_000370_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2450 | pychrono_manual_gold_v2_000370_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2451 | pychrono_manual_gold_v2_000371_01_api2nl_weak | expanded ports source_file |
| 2452 | pychrono_manual_gold_v2_000371_02_api2nl_precise | expanded ports source_file |
| 2453 | pychrono_manual_gold_v2_000371_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2454 | pychrono_manual_gold_v2_000371_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2455 | pychrono_manual_gold_v2_000371_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2456 | pychrono_manual_gold_v2_000371_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2457 | pychrono_manual_gold_v2_000371_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2458 | pychrono_manual_gold_v2_000372_01_api2nl_weak | expanded ports source_file |
| 2459 | pychrono_manual_gold_v2_000372_02_api2nl_precise | expanded ports source_file |
| 2460 | pychrono_manual_gold_v2_000372_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2461 | pychrono_manual_gold_v2_000372_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2462 | pychrono_manual_gold_v2_000372_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2463 | pychrono_manual_gold_v2_000372_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2464 | pychrono_manual_gold_v2_000372_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2465 | pychrono_manual_gold_v2_000373_01_api2nl_weak | expanded ports source_file |
| 2466 | pychrono_manual_gold_v2_000373_02_api2nl_precise | expanded ports source_file |
| 2467 | pychrono_manual_gold_v2_000373_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2468 | pychrono_manual_gold_v2_000373_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2469 | pychrono_manual_gold_v2_000373_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2470 | pychrono_manual_gold_v2_000373_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2471 | pychrono_manual_gold_v2_000373_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2472 | pychrono_manual_gold_v2_000374_01_api2nl_weak | expanded ports source_file |
| 2473 | pychrono_manual_gold_v2_000374_02_api2nl_precise | expanded ports source_file |
| 2474 | pychrono_manual_gold_v2_000374_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2475 | pychrono_manual_gold_v2_000374_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2476 | pychrono_manual_gold_v2_000374_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2477 | pychrono_manual_gold_v2_000374_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2478 | pychrono_manual_gold_v2_000374_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2479 | pychrono_manual_gold_v2_000375_01_api2nl_weak | expanded ports source_file |
| 2480 | pychrono_manual_gold_v2_000375_02_api2nl_precise | expanded ports source_file |
| 2481 | pychrono_manual_gold_v2_000375_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2482 | pychrono_manual_gold_v2_000375_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2483 | pychrono_manual_gold_v2_000375_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2484 | pychrono_manual_gold_v2_000375_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2485 | pychrono_manual_gold_v2_000375_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2486 | pychrono_manual_gold_v2_000376_01_api2nl_weak | expanded ports source_file |
| 2487 | pychrono_manual_gold_v2_000376_02_api2nl_precise | expanded ports source_file |
| 2488 | pychrono_manual_gold_v2_000376_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2489 | pychrono_manual_gold_v2_000376_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2490 | pychrono_manual_gold_v2_000376_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2491 | pychrono_manual_gold_v2_000376_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2492 | pychrono_manual_gold_v2_000376_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2493 | pychrono_manual_gold_v2_000377_01_api2nl_weak | expanded ports source_file |
| 2494 | pychrono_manual_gold_v2_000377_02_api2nl_precise | expanded ports source_file |
| 2495 | pychrono_manual_gold_v2_000377_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2496 | pychrono_manual_gold_v2_000377_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2497 | pychrono_manual_gold_v2_000377_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2498 | pychrono_manual_gold_v2_000377_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2499 | pychrono_manual_gold_v2_000377_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2500 | pychrono_manual_gold_v2_000378_01_api2nl_weak | expanded ports source_file |
| 2501 | pychrono_manual_gold_v2_000378_02_api2nl_precise | expanded ports source_file |
| 2502 | pychrono_manual_gold_v2_000378_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2503 | pychrono_manual_gold_v2_000378_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2504 | pychrono_manual_gold_v2_000378_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2505 | pychrono_manual_gold_v2_000378_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2506 | pychrono_manual_gold_v2_000378_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2507 | pychrono_manual_gold_v2_000379_01_api2nl_weak | expanded ports source_file |
| 2508 | pychrono_manual_gold_v2_000379_02_api2nl_precise | expanded ports source_file |
| 2509 | pychrono_manual_gold_v2_000379_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2510 | pychrono_manual_gold_v2_000379_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2511 | pychrono_manual_gold_v2_000379_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2512 | pychrono_manual_gold_v2_000379_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2513 | pychrono_manual_gold_v2_000379_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2514 | pychrono_manual_gold_v2_000380_01_api2nl_weak | expanded ports source_file |
| 2515 | pychrono_manual_gold_v2_000380_02_api2nl_precise | expanded ports source_file |
| 2516 | pychrono_manual_gold_v2_000380_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2517 | pychrono_manual_gold_v2_000380_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2518 | pychrono_manual_gold_v2_000380_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2519 | pychrono_manual_gold_v2_000380_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2520 | pychrono_manual_gold_v2_000380_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2521 | pychrono_manual_gold_v2_000381_01_api2nl_weak | expanded ports source_file |
| 2522 | pychrono_manual_gold_v2_000381_02_api2nl_precise | expanded ports source_file |
| 2523 | pychrono_manual_gold_v2_000381_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2524 | pychrono_manual_gold_v2_000381_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2525 | pychrono_manual_gold_v2_000381_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2526 | pychrono_manual_gold_v2_000381_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2527 | pychrono_manual_gold_v2_000381_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2528 | pychrono_manual_gold_v2_000382_01_api2nl_weak | expanded ports source_file |
| 2529 | pychrono_manual_gold_v2_000382_02_api2nl_precise | expanded ports source_file |
| 2530 | pychrono_manual_gold_v2_000382_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2531 | pychrono_manual_gold_v2_000382_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2532 | pychrono_manual_gold_v2_000382_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2533 | pychrono_manual_gold_v2_000382_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2534 | pychrono_manual_gold_v2_000382_07_repair_mixed | expanded ports source_file |
| 2535 | pychrono_manual_gold_v2_000383_01_api2nl_weak | expanded ports source_file |
| 2536 | pychrono_manual_gold_v2_000383_02_api2nl_precise | expanded ports source_file |
| 2537 | pychrono_manual_gold_v2_000383_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2538 | pychrono_manual_gold_v2_000383_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2539 | pychrono_manual_gold_v2_000383_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2540 | pychrono_manual_gold_v2_000383_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2541 | pychrono_manual_gold_v2_000383_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2542 | pychrono_manual_gold_v2_000384_01_api2nl_weak | expanded ports source_file |
| 2543 | pychrono_manual_gold_v2_000384_02_api2nl_precise | expanded ports source_file |
| 2544 | pychrono_manual_gold_v2_000384_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2545 | pychrono_manual_gold_v2_000384_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2546 | pychrono_manual_gold_v2_000384_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2547 | pychrono_manual_gold_v2_000384_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2548 | pychrono_manual_gold_v2_000384_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2549 | pychrono_manual_gold_v2_000385_01_api2nl_weak | expanded ports source_file |
| 2550 | pychrono_manual_gold_v2_000385_02_api2nl_precise | expanded ports source_file |
| 2551 | pychrono_manual_gold_v2_000385_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2552 | pychrono_manual_gold_v2_000385_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2553 | pychrono_manual_gold_v2_000385_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2554 | pychrono_manual_gold_v2_000385_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2555 | pychrono_manual_gold_v2_000385_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2556 | pychrono_manual_gold_v2_000386_01_api2nl_weak | expanded ports source_file |
| 2557 | pychrono_manual_gold_v2_000386_02_api2nl_precise | expanded ports source_file |
| 2558 | pychrono_manual_gold_v2_000386_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2559 | pychrono_manual_gold_v2_000386_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2560 | pychrono_manual_gold_v2_000386_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2561 | pychrono_manual_gold_v2_000386_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2562 | pychrono_manual_gold_v2_000386_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2563 | pychrono_manual_gold_v2_000387_01_api2nl_weak | expanded ports source_file |
| 2564 | pychrono_manual_gold_v2_000387_02_api2nl_precise | expanded ports source_file |
| 2565 | pychrono_manual_gold_v2_000387_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2566 | pychrono_manual_gold_v2_000387_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2567 | pychrono_manual_gold_v2_000387_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2568 | pychrono_manual_gold_v2_000387_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2569 | pychrono_manual_gold_v2_000387_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2570 | pychrono_manual_gold_v2_000388_01_api2nl_weak | expanded ports source_file |
| 2571 | pychrono_manual_gold_v2_000388_02_api2nl_precise | expanded ports source_file |
| 2572 | pychrono_manual_gold_v2_000388_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2573 | pychrono_manual_gold_v2_000388_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2574 | pychrono_manual_gold_v2_000388_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2575 | pychrono_manual_gold_v2_000388_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2576 | pychrono_manual_gold_v2_000388_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2577 | pychrono_manual_gold_v2_000389_01_api2nl_weak | expanded ports source_file |
| 2578 | pychrono_manual_gold_v2_000389_02_api2nl_precise | expanded ports source_file |
| 2579 | pychrono_manual_gold_v2_000389_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2580 | pychrono_manual_gold_v2_000389_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2581 | pychrono_manual_gold_v2_000389_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2582 | pychrono_manual_gold_v2_000389_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2583 | pychrono_manual_gold_v2_000389_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2584 | pychrono_manual_gold_v2_000390_01_api2nl_weak | expanded ports source_file |
| 2585 | pychrono_manual_gold_v2_000390_02_api2nl_precise | expanded ports source_file |
| 2586 | pychrono_manual_gold_v2_000390_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2587 | pychrono_manual_gold_v2_000390_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2588 | pychrono_manual_gold_v2_000390_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2589 | pychrono_manual_gold_v2_000390_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2590 | pychrono_manual_gold_v2_000390_07_repair_mixed | expanded ports source_file |
| 2591 | pychrono_manual_gold_v2_000391_01_api2nl_weak | expanded ports source_file |
| 2592 | pychrono_manual_gold_v2_000391_02_api2nl_precise | expanded ports source_file |
| 2593 | pychrono_manual_gold_v2_000391_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2594 | pychrono_manual_gold_v2_000391_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2595 | pychrono_manual_gold_v2_000391_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2596 | pychrono_manual_gold_v2_000391_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2597 | pychrono_manual_gold_v2_000391_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2598 | pychrono_manual_gold_v2_000392_01_api2nl_weak | expanded ports source_file |
| 2599 | pychrono_manual_gold_v2_000392_02_api2nl_precise | expanded ports source_file |
| 2600 | pychrono_manual_gold_v2_000392_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2601 | pychrono_manual_gold_v2_000392_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2602 | pychrono_manual_gold_v2_000392_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2603 | pychrono_manual_gold_v2_000392_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2604 | pychrono_manual_gold_v2_000392_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2605 | pychrono_manual_gold_v2_000393_01_api2nl_weak | expanded ports source_file |
| 2606 | pychrono_manual_gold_v2_000393_02_api2nl_precise | expanded ports source_file |
| 2607 | pychrono_manual_gold_v2_000393_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2608 | pychrono_manual_gold_v2_000393_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2609 | pychrono_manual_gold_v2_000393_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2610 | pychrono_manual_gold_v2_000393_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2611 | pychrono_manual_gold_v2_000393_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2612 | pychrono_manual_gold_v2_000394_01_api2nl_weak | expanded ports source_file |
| 2613 | pychrono_manual_gold_v2_000394_02_api2nl_precise | expanded ports source_file |
| 2614 | pychrono_manual_gold_v2_000394_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2615 | pychrono_manual_gold_v2_000394_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2616 | pychrono_manual_gold_v2_000394_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2617 | pychrono_manual_gold_v2_000394_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2618 | pychrono_manual_gold_v2_000394_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2619 | pychrono_manual_gold_v2_000395_01_api2nl_weak | expanded ports source_file |
| 2620 | pychrono_manual_gold_v2_000395_02_api2nl_precise | expanded ports source_file |
| 2621 | pychrono_manual_gold_v2_000395_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2622 | pychrono_manual_gold_v2_000395_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2623 | pychrono_manual_gold_v2_000395_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2624 | pychrono_manual_gold_v2_000395_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2625 | pychrono_manual_gold_v2_000395_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2626 | pychrono_manual_gold_v2_000396_01_api2nl_weak | expanded ports source_file |
| 2627 | pychrono_manual_gold_v2_000396_02_api2nl_precise | expanded ports source_file |
| 2628 | pychrono_manual_gold_v2_000396_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2629 | pychrono_manual_gold_v2_000396_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2630 | pychrono_manual_gold_v2_000396_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2631 | pychrono_manual_gold_v2_000396_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2632 | pychrono_manual_gold_v2_000396_07_repair_mixed | expanded ports source_file |
| 2633 | pychrono_manual_gold_v2_000397_01_api2nl_weak | expanded ports source_file |
| 2634 | pychrono_manual_gold_v2_000397_02_api2nl_precise | expanded ports source_file |
| 2635 | pychrono_manual_gold_v2_000397_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2636 | pychrono_manual_gold_v2_000397_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2637 | pychrono_manual_gold_v2_000397_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2638 | pychrono_manual_gold_v2_000397_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2639 | pychrono_manual_gold_v2_000397_07_repair_mixed | expanded ports source_file |
| 2640 | pychrono_manual_gold_v2_000398_01_api2nl_weak | expanded ports source_file |
| 2641 | pychrono_manual_gold_v2_000398_02_api2nl_precise | expanded ports source_file |
| 2642 | pychrono_manual_gold_v2_000398_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2643 | pychrono_manual_gold_v2_000398_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2644 | pychrono_manual_gold_v2_000398_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2645 | pychrono_manual_gold_v2_000398_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2646 | pychrono_manual_gold_v2_000398_07_repair_mixed | expanded ports source_file |
| 2647 | pychrono_manual_gold_v2_000399_01_api2nl_weak | expanded ports source_file |
| 2648 | pychrono_manual_gold_v2_000399_02_api2nl_precise | expanded ports source_file |
| 2649 | pychrono_manual_gold_v2_000399_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2650 | pychrono_manual_gold_v2_000399_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2651 | pychrono_manual_gold_v2_000399_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2652 | pychrono_manual_gold_v2_000399_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2653 | pychrono_manual_gold_v2_000399_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2654 | pychrono_manual_gold_v2_000400_01_api2nl_weak | expanded ports source_file |
| 2655 | pychrono_manual_gold_v2_000400_02_api2nl_precise | expanded ports source_file |
| 2656 | pychrono_manual_gold_v2_000400_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2657 | pychrono_manual_gold_v2_000400_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2658 | pychrono_manual_gold_v2_000400_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2659 | pychrono_manual_gold_v2_000400_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2660 | pychrono_manual_gold_v2_000400_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2661 | pychrono_manual_gold_v2_000401_01_api2nl_weak | expanded ports source_file |
| 2662 | pychrono_manual_gold_v2_000401_02_api2nl_precise | expanded ports source_file |
| 2663 | pychrono_manual_gold_v2_000401_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2664 | pychrono_manual_gold_v2_000401_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2665 | pychrono_manual_gold_v2_000401_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2666 | pychrono_manual_gold_v2_000401_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2667 | pychrono_manual_gold_v2_000401_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2668 | pychrono_manual_gold_v2_000402_01_api2nl_weak | expanded ports source_file |
| 2669 | pychrono_manual_gold_v2_000402_02_api2nl_precise | expanded ports source_file |
| 2670 | pychrono_manual_gold_v2_000402_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2671 | pychrono_manual_gold_v2_000402_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2672 | pychrono_manual_gold_v2_000402_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2673 | pychrono_manual_gold_v2_000402_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2674 | pychrono_manual_gold_v2_000402_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2675 | pychrono_manual_gold_v2_000403_01_api2nl_weak | expanded ports source_file |
| 2676 | pychrono_manual_gold_v2_000403_02_api2nl_precise | expanded ports source_file |
| 2677 | pychrono_manual_gold_v2_000403_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2678 | pychrono_manual_gold_v2_000403_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2679 | pychrono_manual_gold_v2_000403_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2680 | pychrono_manual_gold_v2_000403_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2681 | pychrono_manual_gold_v2_000403_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2682 | pychrono_manual_gold_v2_000404_01_api2nl_weak | expanded ports source_file |
| 2683 | pychrono_manual_gold_v2_000404_02_api2nl_precise | expanded ports source_file |
| 2684 | pychrono_manual_gold_v2_000404_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2685 | pychrono_manual_gold_v2_000404_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2686 | pychrono_manual_gold_v2_000404_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2687 | pychrono_manual_gold_v2_000404_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2688 | pychrono_manual_gold_v2_000404_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2689 | pychrono_manual_gold_v2_000405_01_api2nl_weak | expanded ports source_file |
| 2690 | pychrono_manual_gold_v2_000405_02_api2nl_precise | expanded ports source_file |
| 2691 | pychrono_manual_gold_v2_000405_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2692 | pychrono_manual_gold_v2_000405_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2693 | pychrono_manual_gold_v2_000405_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2694 | pychrono_manual_gold_v2_000405_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2695 | pychrono_manual_gold_v2_000405_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2696 | pychrono_manual_gold_v2_000406_01_api2nl_weak | expanded ports source_file |
| 2697 | pychrono_manual_gold_v2_000406_02_api2nl_precise | expanded ports source_file |
| 2698 | pychrono_manual_gold_v2_000406_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2699 | pychrono_manual_gold_v2_000406_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2700 | pychrono_manual_gold_v2_000406_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2701 | pychrono_manual_gold_v2_000406_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2702 | pychrono_manual_gold_v2_000406_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2703 | pychrono_manual_gold_v2_000407_01_api2nl_weak | expanded ports source_file |
| 2704 | pychrono_manual_gold_v2_000407_02_api2nl_precise | expanded ports source_file |
| 2705 | pychrono_manual_gold_v2_000407_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2706 | pychrono_manual_gold_v2_000407_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2707 | pychrono_manual_gold_v2_000407_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2708 | pychrono_manual_gold_v2_000407_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2709 | pychrono_manual_gold_v2_000407_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2710 | pychrono_manual_gold_v2_000408_01_api2nl_weak | expanded ports source_file |
| 2711 | pychrono_manual_gold_v2_000408_02_api2nl_precise | expanded ports source_file |
| 2712 | pychrono_manual_gold_v2_000408_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2713 | pychrono_manual_gold_v2_000408_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2714 | pychrono_manual_gold_v2_000408_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2715 | pychrono_manual_gold_v2_000408_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2716 | pychrono_manual_gold_v2_000408_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2717 | pychrono_manual_gold_v2_000409_01_api2nl_weak | expanded ports source_file |
| 2718 | pychrono_manual_gold_v2_000409_02_api2nl_precise | expanded ports source_file |
| 2719 | pychrono_manual_gold_v2_000409_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2720 | pychrono_manual_gold_v2_000409_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2721 | pychrono_manual_gold_v2_000409_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2722 | pychrono_manual_gold_v2_000409_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2723 | pychrono_manual_gold_v2_000409_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2724 | pychrono_manual_gold_v2_000410_01_api2nl_weak | expanded ports source_file |
| 2725 | pychrono_manual_gold_v2_000410_02_api2nl_precise | expanded ports source_file |
| 2726 | pychrono_manual_gold_v2_000410_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2727 | pychrono_manual_gold_v2_000410_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2728 | pychrono_manual_gold_v2_000410_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2729 | pychrono_manual_gold_v2_000410_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2730 | pychrono_manual_gold_v2_000410_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2731 | pychrono_manual_gold_v2_000411_01_api2nl_weak | expanded ports source_file |
| 2732 | pychrono_manual_gold_v2_000411_02_api2nl_precise | expanded ports source_file |
| 2733 | pychrono_manual_gold_v2_000411_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2734 | pychrono_manual_gold_v2_000411_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2735 | pychrono_manual_gold_v2_000411_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2736 | pychrono_manual_gold_v2_000411_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2737 | pychrono_manual_gold_v2_000411_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2738 | pychrono_manual_gold_v2_000412_01_api2nl_weak | expanded ports source_file |
| 2739 | pychrono_manual_gold_v2_000412_02_api2nl_precise | expanded ports source_file |
| 2740 | pychrono_manual_gold_v2_000412_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2741 | pychrono_manual_gold_v2_000412_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2742 | pychrono_manual_gold_v2_000412_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2743 | pychrono_manual_gold_v2_000412_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2744 | pychrono_manual_gold_v2_000412_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2745 | pychrono_manual_gold_v2_000413_01_api2nl_weak | expanded ports source_file |
| 2746 | pychrono_manual_gold_v2_000413_02_api2nl_precise | expanded ports source_file |
| 2747 | pychrono_manual_gold_v2_000413_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2748 | pychrono_manual_gold_v2_000413_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2749 | pychrono_manual_gold_v2_000413_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2750 | pychrono_manual_gold_v2_000413_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2751 | pychrono_manual_gold_v2_000413_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2752 | pychrono_manual_gold_v2_000414_01_api2nl_weak | expanded ports source_file |
| 2753 | pychrono_manual_gold_v2_000414_02_api2nl_precise | expanded ports source_file |
| 2754 | pychrono_manual_gold_v2_000414_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2755 | pychrono_manual_gold_v2_000414_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2756 | pychrono_manual_gold_v2_000414_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2757 | pychrono_manual_gold_v2_000414_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2758 | pychrono_manual_gold_v2_000414_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2759 | pychrono_manual_gold_v2_000415_01_api2nl_weak | expanded ports source_file |
| 2760 | pychrono_manual_gold_v2_000415_02_api2nl_precise | expanded ports source_file |
| 2761 | pychrono_manual_gold_v2_000415_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2762 | pychrono_manual_gold_v2_000415_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2763 | pychrono_manual_gold_v2_000415_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2764 | pychrono_manual_gold_v2_000415_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2765 | pychrono_manual_gold_v2_000415_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2766 | pychrono_manual_gold_v2_000416_01_api2nl_weak | expanded ports source_file |
| 2767 | pychrono_manual_gold_v2_000416_02_api2nl_precise | expanded ports source_file |
| 2768 | pychrono_manual_gold_v2_000416_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2769 | pychrono_manual_gold_v2_000416_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2770 | pychrono_manual_gold_v2_000416_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2771 | pychrono_manual_gold_v2_000416_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2772 | pychrono_manual_gold_v2_000416_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2773 | pychrono_manual_gold_v2_000417_01_api2nl_weak | expanded ports source_file |
| 2774 | pychrono_manual_gold_v2_000417_02_api2nl_precise | expanded ports source_file |
| 2775 | pychrono_manual_gold_v2_000417_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2776 | pychrono_manual_gold_v2_000417_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2777 | pychrono_manual_gold_v2_000417_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2778 | pychrono_manual_gold_v2_000417_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2779 | pychrono_manual_gold_v2_000417_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2780 | pychrono_manual_gold_v2_000418_01_api2nl_weak | expanded ports source_file |
| 2781 | pychrono_manual_gold_v2_000418_02_api2nl_precise | expanded ports source_file |
| 2782 | pychrono_manual_gold_v2_000418_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2783 | pychrono_manual_gold_v2_000418_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2784 | pychrono_manual_gold_v2_000418_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2785 | pychrono_manual_gold_v2_000418_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2786 | pychrono_manual_gold_v2_000418_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2787 | pychrono_manual_gold_v2_000419_01_api2nl_weak | expanded ports source_file |
| 2788 | pychrono_manual_gold_v2_000419_02_api2nl_precise | expanded ports source_file |
| 2789 | pychrono_manual_gold_v2_000419_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2790 | pychrono_manual_gold_v2_000419_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2791 | pychrono_manual_gold_v2_000419_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2792 | pychrono_manual_gold_v2_000419_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2793 | pychrono_manual_gold_v2_000419_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2794 | pychrono_manual_gold_v2_000420_01_api2nl_weak | expanded ports source_file |
| 2795 | pychrono_manual_gold_v2_000420_02_api2nl_precise | expanded ports source_file |
| 2796 | pychrono_manual_gold_v2_000420_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2797 | pychrono_manual_gold_v2_000420_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2798 | pychrono_manual_gold_v2_000420_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2799 | pychrono_manual_gold_v2_000420_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2800 | pychrono_manual_gold_v2_000420_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2801 | pychrono_manual_gold_v2_000421_01_api2nl_weak | expanded ports source_file |
| 2802 | pychrono_manual_gold_v2_000421_02_api2nl_precise | expanded ports source_file |
| 2803 | pychrono_manual_gold_v2_000421_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2804 | pychrono_manual_gold_v2_000421_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2805 | pychrono_manual_gold_v2_000421_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2806 | pychrono_manual_gold_v2_000421_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2807 | pychrono_manual_gold_v2_000421_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2808 | pychrono_manual_gold_v2_000422_01_api2nl_weak | expanded ports source_file |
| 2809 | pychrono_manual_gold_v2_000422_02_api2nl_precise | expanded ports source_file |
| 2810 | pychrono_manual_gold_v2_000422_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2811 | pychrono_manual_gold_v2_000422_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2812 | pychrono_manual_gold_v2_000422_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2813 | pychrono_manual_gold_v2_000422_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2814 | pychrono_manual_gold_v2_000422_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2815 | pychrono_manual_gold_v2_000423_01_api2nl_weak | expanded ports source_file |
| 2816 | pychrono_manual_gold_v2_000423_02_api2nl_precise | expanded ports source_file |
| 2817 | pychrono_manual_gold_v2_000423_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2818 | pychrono_manual_gold_v2_000423_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2819 | pychrono_manual_gold_v2_000423_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2820 | pychrono_manual_gold_v2_000423_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2821 | pychrono_manual_gold_v2_000423_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2822 | pychrono_manual_gold_v2_000424_01_api2nl_weak | expanded ports source_file |
| 2823 | pychrono_manual_gold_v2_000424_02_api2nl_precise | expanded ports source_file |
| 2824 | pychrono_manual_gold_v2_000424_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2825 | pychrono_manual_gold_v2_000424_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2826 | pychrono_manual_gold_v2_000424_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2827 | pychrono_manual_gold_v2_000424_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2828 | pychrono_manual_gold_v2_000424_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2829 | pychrono_manual_gold_v2_000425_01_api2nl_weak | expanded ports source_file |
| 2830 | pychrono_manual_gold_v2_000425_02_api2nl_precise | expanded ports source_file |
| 2831 | pychrono_manual_gold_v2_000425_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2832 | pychrono_manual_gold_v2_000425_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2833 | pychrono_manual_gold_v2_000425_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2834 | pychrono_manual_gold_v2_000425_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2835 | pychrono_manual_gold_v2_000425_07_repair_mixed | expanded ports source_file |
| 2836 | pychrono_manual_gold_v2_000426_01_api2nl_weak | expanded ports source_file |
| 2837 | pychrono_manual_gold_v2_000426_02_api2nl_precise | expanded ports source_file |
| 2838 | pychrono_manual_gold_v2_000426_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2839 | pychrono_manual_gold_v2_000426_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2840 | pychrono_manual_gold_v2_000426_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2841 | pychrono_manual_gold_v2_000426_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2842 | pychrono_manual_gold_v2_000426_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2843 | pychrono_manual_gold_v2_000427_01_api2nl_weak | expanded ports source_file |
| 2844 | pychrono_manual_gold_v2_000427_02_api2nl_precise | expanded ports source_file |
| 2845 | pychrono_manual_gold_v2_000427_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2846 | pychrono_manual_gold_v2_000427_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2847 | pychrono_manual_gold_v2_000427_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2848 | pychrono_manual_gold_v2_000427_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2849 | pychrono_manual_gold_v2_000427_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2850 | pychrono_manual_gold_v2_000428_01_api2nl_weak | expanded ports source_file |
| 2851 | pychrono_manual_gold_v2_000428_02_api2nl_precise | expanded ports source_file |
| 2852 | pychrono_manual_gold_v2_000428_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2853 | pychrono_manual_gold_v2_000428_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2854 | pychrono_manual_gold_v2_000428_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2855 | pychrono_manual_gold_v2_000428_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2856 | pychrono_manual_gold_v2_000428_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2857 | pychrono_manual_gold_v2_000429_01_api2nl_weak | expanded ports source_file |
| 2858 | pychrono_manual_gold_v2_000429_02_api2nl_precise | expanded ports source_file |
| 2859 | pychrono_manual_gold_v2_000429_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2860 | pychrono_manual_gold_v2_000429_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2861 | pychrono_manual_gold_v2_000429_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2862 | pychrono_manual_gold_v2_000429_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2863 | pychrono_manual_gold_v2_000429_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2864 | pychrono_manual_gold_v2_000430_01_api2nl_weak | expanded ports source_file |
| 2865 | pychrono_manual_gold_v2_000430_02_api2nl_precise | expanded ports source_file |
| 2866 | pychrono_manual_gold_v2_000430_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2867 | pychrono_manual_gold_v2_000430_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2868 | pychrono_manual_gold_v2_000430_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2869 | pychrono_manual_gold_v2_000430_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2870 | pychrono_manual_gold_v2_000430_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2871 | pychrono_manual_gold_v2_000431_01_api2nl_weak | expanded ports source_file |
| 2872 | pychrono_manual_gold_v2_000431_02_api2nl_precise | expanded ports source_file |
| 2873 | pychrono_manual_gold_v2_000431_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2874 | pychrono_manual_gold_v2_000431_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2875 | pychrono_manual_gold_v2_000431_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2876 | pychrono_manual_gold_v2_000431_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2877 | pychrono_manual_gold_v2_000431_07_repair_mixed | expanded ports source_file |
| 2878 | pychrono_manual_gold_v2_000432_01_api2nl_weak | expanded ports source_file |
| 2879 | pychrono_manual_gold_v2_000432_02_api2nl_precise | expanded ports source_file |
| 2880 | pychrono_manual_gold_v2_000432_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2881 | pychrono_manual_gold_v2_000432_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2882 | pychrono_manual_gold_v2_000432_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2883 | pychrono_manual_gold_v2_000432_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2884 | pychrono_manual_gold_v2_000432_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2885 | pychrono_manual_gold_v2_000433_01_api2nl_weak | expanded ports source_file |
| 2886 | pychrono_manual_gold_v2_000433_02_api2nl_precise | expanded ports source_file |
| 2887 | pychrono_manual_gold_v2_000433_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2888 | pychrono_manual_gold_v2_000433_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2889 | pychrono_manual_gold_v2_000433_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2890 | pychrono_manual_gold_v2_000433_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2891 | pychrono_manual_gold_v2_000433_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2892 | pychrono_manual_gold_v2_000434_01_api2nl_weak | expanded ports source_file |
| 2893 | pychrono_manual_gold_v2_000434_02_api2nl_precise | expanded ports source_file |
| 2894 | pychrono_manual_gold_v2_000434_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2895 | pychrono_manual_gold_v2_000434_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2896 | pychrono_manual_gold_v2_000434_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2897 | pychrono_manual_gold_v2_000434_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2898 | pychrono_manual_gold_v2_000434_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2899 | pychrono_manual_gold_v2_000435_01_api2nl_weak | expanded ports source_file |
| 2900 | pychrono_manual_gold_v2_000435_02_api2nl_precise | expanded ports source_file |
| 2901 | pychrono_manual_gold_v2_000435_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2902 | pychrono_manual_gold_v2_000435_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2903 | pychrono_manual_gold_v2_000435_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2904 | pychrono_manual_gold_v2_000435_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2905 | pychrono_manual_gold_v2_000435_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2906 | pychrono_manual_gold_v2_000436_01_api2nl_weak | expanded ports source_file |
| 2907 | pychrono_manual_gold_v2_000436_02_api2nl_precise | expanded ports source_file |
| 2908 | pychrono_manual_gold_v2_000436_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2909 | pychrono_manual_gold_v2_000436_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2910 | pychrono_manual_gold_v2_000436_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2911 | pychrono_manual_gold_v2_000436_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2912 | pychrono_manual_gold_v2_000436_07_repair_mixed | expanded ports source_file |
| 2913 | pychrono_manual_gold_v2_000437_01_api2nl_weak | expanded ports source_file |
| 2914 | pychrono_manual_gold_v2_000437_02_api2nl_precise | expanded ports source_file |
| 2915 | pychrono_manual_gold_v2_000437_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2916 | pychrono_manual_gold_v2_000437_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2917 | pychrono_manual_gold_v2_000437_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2918 | pychrono_manual_gold_v2_000437_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2919 | pychrono_manual_gold_v2_000437_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2920 | pychrono_manual_gold_v2_000438_01_api2nl_weak | expanded ports source_file |
| 2921 | pychrono_manual_gold_v2_000438_02_api2nl_precise | expanded ports source_file |
| 2922 | pychrono_manual_gold_v2_000438_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2923 | pychrono_manual_gold_v2_000438_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2924 | pychrono_manual_gold_v2_000438_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2925 | pychrono_manual_gold_v2_000438_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2926 | pychrono_manual_gold_v2_000438_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2927 | pychrono_manual_gold_v2_000439_01_api2nl_weak | expanded ports source_file |
| 2928 | pychrono_manual_gold_v2_000439_02_api2nl_precise | expanded ports source_file |
| 2929 | pychrono_manual_gold_v2_000439_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2930 | pychrono_manual_gold_v2_000439_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2931 | pychrono_manual_gold_v2_000439_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2932 | pychrono_manual_gold_v2_000439_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2933 | pychrono_manual_gold_v2_000439_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2934 | pychrono_manual_gold_v2_000440_01_api2nl_weak | expanded ports source_file |
| 2935 | pychrono_manual_gold_v2_000440_02_api2nl_precise | expanded ports source_file |
| 2936 | pychrono_manual_gold_v2_000440_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2937 | pychrono_manual_gold_v2_000440_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2938 | pychrono_manual_gold_v2_000440_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2939 | pychrono_manual_gold_v2_000440_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2940 | pychrono_manual_gold_v2_000440_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2941 | pychrono_manual_gold_v2_000441_01_api2nl_weak | expanded ports source_file |
| 2942 | pychrono_manual_gold_v2_000441_02_api2nl_precise | expanded ports source_file |
| 2943 | pychrono_manual_gold_v2_000441_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2944 | pychrono_manual_gold_v2_000441_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2945 | pychrono_manual_gold_v2_000441_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2946 | pychrono_manual_gold_v2_000441_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2947 | pychrono_manual_gold_v2_000441_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2948 | pychrono_manual_gold_v2_000442_01_api2nl_weak | expanded ports source_file |
| 2949 | pychrono_manual_gold_v2_000442_02_api2nl_precise | expanded ports source_file |
| 2950 | pychrono_manual_gold_v2_000442_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2951 | pychrono_manual_gold_v2_000442_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2952 | pychrono_manual_gold_v2_000442_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2953 | pychrono_manual_gold_v2_000442_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2954 | pychrono_manual_gold_v2_000442_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2955 | pychrono_manual_gold_v2_000443_01_api2nl_weak | expanded ports source_file |
| 2956 | pychrono_manual_gold_v2_000443_02_api2nl_precise | expanded ports source_file |
| 2957 | pychrono_manual_gold_v2_000443_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2958 | pychrono_manual_gold_v2_000443_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2959 | pychrono_manual_gold_v2_000443_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2960 | pychrono_manual_gold_v2_000443_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2961 | pychrono_manual_gold_v2_000443_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2962 | pychrono_manual_gold_v2_000444_01_api2nl_weak | expanded ports source_file |
| 2963 | pychrono_manual_gold_v2_000444_02_api2nl_precise | expanded ports source_file |
| 2964 | pychrono_manual_gold_v2_000444_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2965 | pychrono_manual_gold_v2_000444_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2966 | pychrono_manual_gold_v2_000444_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2967 | pychrono_manual_gold_v2_000444_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2968 | pychrono_manual_gold_v2_000444_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2969 | pychrono_manual_gold_v2_000445_01_api2nl_weak | expanded ports source_file |
| 2970 | pychrono_manual_gold_v2_000445_02_api2nl_precise | expanded ports source_file |
| 2971 | pychrono_manual_gold_v2_000445_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2972 | pychrono_manual_gold_v2_000445_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2973 | pychrono_manual_gold_v2_000445_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2974 | pychrono_manual_gold_v2_000445_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2975 | pychrono_manual_gold_v2_000445_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2976 | pychrono_manual_gold_v2_000446_01_api2nl_weak | expanded ports source_file |
| 2977 | pychrono_manual_gold_v2_000446_02_api2nl_precise | expanded ports source_file |
| 2978 | pychrono_manual_gold_v2_000446_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2979 | pychrono_manual_gold_v2_000446_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2980 | pychrono_manual_gold_v2_000446_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2981 | pychrono_manual_gold_v2_000446_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2982 | pychrono_manual_gold_v2_000446_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2983 | pychrono_manual_gold_v2_000447_01_api2nl_weak | expanded ports source_file |
| 2984 | pychrono_manual_gold_v2_000447_02_api2nl_precise | expanded ports source_file |
| 2985 | pychrono_manual_gold_v2_000447_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2986 | pychrono_manual_gold_v2_000447_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2987 | pychrono_manual_gold_v2_000447_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2988 | pychrono_manual_gold_v2_000447_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2989 | pychrono_manual_gold_v2_000447_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2990 | pychrono_manual_gold_v2_000448_01_api2nl_weak | expanded ports source_file |
| 2991 | pychrono_manual_gold_v2_000448_02_api2nl_precise | expanded ports source_file |
| 2992 | pychrono_manual_gold_v2_000448_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2993 | pychrono_manual_gold_v2_000448_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2994 | pychrono_manual_gold_v2_000448_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2995 | pychrono_manual_gold_v2_000448_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 2996 | pychrono_manual_gold_v2_000448_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 2997 | pychrono_manual_gold_v2_000449_01_api2nl_weak | expanded ports source_file |
| 2998 | pychrono_manual_gold_v2_000449_02_api2nl_precise | expanded ports source_file |
| 2999 | pychrono_manual_gold_v2_000449_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3000 | pychrono_manual_gold_v2_000449_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3001 | pychrono_manual_gold_v2_000449_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3002 | pychrono_manual_gold_v2_000449_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3003 | pychrono_manual_gold_v2_000449_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3004 | pychrono_manual_gold_v2_000450_01_api2nl_weak | expanded ports source_file |
| 3005 | pychrono_manual_gold_v2_000450_02_api2nl_precise | expanded ports source_file |
| 3006 | pychrono_manual_gold_v2_000450_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3007 | pychrono_manual_gold_v2_000450_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3008 | pychrono_manual_gold_v2_000450_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3009 | pychrono_manual_gold_v2_000450_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3010 | pychrono_manual_gold_v2_000450_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3011 | pychrono_manual_gold_v2_000451_01_api2nl_weak | expanded ports source_file |
| 3012 | pychrono_manual_gold_v2_000451_02_api2nl_precise | expanded ports source_file |
| 3013 | pychrono_manual_gold_v2_000451_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3014 | pychrono_manual_gold_v2_000451_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3015 | pychrono_manual_gold_v2_000451_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3016 | pychrono_manual_gold_v2_000451_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3017 | pychrono_manual_gold_v2_000451_07_repair_mixed | expanded ports source_file |
| 3018 | pychrono_manual_gold_v2_000452_01_api2nl_weak | expanded ports source_file |
| 3019 | pychrono_manual_gold_v2_000452_02_api2nl_precise | expanded ports source_file |
| 3020 | pychrono_manual_gold_v2_000452_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3021 | pychrono_manual_gold_v2_000452_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3022 | pychrono_manual_gold_v2_000452_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3023 | pychrono_manual_gold_v2_000452_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3024 | pychrono_manual_gold_v2_000452_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3025 | pychrono_manual_gold_v2_000453_01_api2nl_weak | expanded ports source_file |
| 3026 | pychrono_manual_gold_v2_000453_02_api2nl_precise | expanded ports source_file |
| 3027 | pychrono_manual_gold_v2_000453_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3028 | pychrono_manual_gold_v2_000453_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3029 | pychrono_manual_gold_v2_000453_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3030 | pychrono_manual_gold_v2_000453_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3031 | pychrono_manual_gold_v2_000453_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3032 | pychrono_manual_gold_v2_000454_01_api2nl_weak | expanded ports source_file |
| 3033 | pychrono_manual_gold_v2_000454_02_api2nl_precise | expanded ports source_file |
| 3034 | pychrono_manual_gold_v2_000454_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3035 | pychrono_manual_gold_v2_000454_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3036 | pychrono_manual_gold_v2_000454_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3037 | pychrono_manual_gold_v2_000454_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3038 | pychrono_manual_gold_v2_000454_07_repair_mixed | expanded ports source_file |
| 3039 | pychrono_manual_gold_v2_000455_01_api2nl_weak | expanded ports source_file |
| 3040 | pychrono_manual_gold_v2_000455_02_api2nl_precise | expanded ports source_file |
| 3041 | pychrono_manual_gold_v2_000455_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3042 | pychrono_manual_gold_v2_000455_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3043 | pychrono_manual_gold_v2_000455_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3044 | pychrono_manual_gold_v2_000455_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3045 | pychrono_manual_gold_v2_000455_07_repair_mixed | expanded ports source_file |
| 3046 | pychrono_manual_gold_v2_000456_01_api2nl_weak | expanded ports source_file |
| 3047 | pychrono_manual_gold_v2_000456_02_api2nl_precise | expanded ports source_file |
| 3048 | pychrono_manual_gold_v2_000456_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3049 | pychrono_manual_gold_v2_000456_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3050 | pychrono_manual_gold_v2_000456_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3051 | pychrono_manual_gold_v2_000456_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3052 | pychrono_manual_gold_v2_000456_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3053 | pychrono_manual_gold_v2_000457_01_api2nl_weak | expanded ports source_file |
| 3054 | pychrono_manual_gold_v2_000457_02_api2nl_precise | expanded ports source_file |
| 3055 | pychrono_manual_gold_v2_000457_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3056 | pychrono_manual_gold_v2_000457_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3057 | pychrono_manual_gold_v2_000457_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3058 | pychrono_manual_gold_v2_000457_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3059 | pychrono_manual_gold_v2_000457_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3060 | pychrono_manual_gold_v2_000458_01_api2nl_weak | expanded ports source_file |
| 3061 | pychrono_manual_gold_v2_000458_02_api2nl_precise | expanded ports source_file |
| 3062 | pychrono_manual_gold_v2_000458_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3063 | pychrono_manual_gold_v2_000458_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3064 | pychrono_manual_gold_v2_000458_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3065 | pychrono_manual_gold_v2_000458_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3066 | pychrono_manual_gold_v2_000458_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3067 | pychrono_manual_gold_v2_000459_01_api2nl_weak | expanded ports source_file |
| 3068 | pychrono_manual_gold_v2_000459_02_api2nl_precise | expanded ports source_file |
| 3069 | pychrono_manual_gold_v2_000459_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3070 | pychrono_manual_gold_v2_000459_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3071 | pychrono_manual_gold_v2_000459_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3072 | pychrono_manual_gold_v2_000459_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3073 | pychrono_manual_gold_v2_000459_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3074 | pychrono_manual_gold_v2_000460_01_api2nl_weak | expanded ports source_file |
| 3075 | pychrono_manual_gold_v2_000460_02_api2nl_precise | expanded ports source_file |
| 3076 | pychrono_manual_gold_v2_000460_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3077 | pychrono_manual_gold_v2_000460_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3078 | pychrono_manual_gold_v2_000460_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3079 | pychrono_manual_gold_v2_000460_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3080 | pychrono_manual_gold_v2_000460_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3081 | pychrono_manual_gold_v2_000461_01_api2nl_weak | expanded ports source_file |
| 3082 | pychrono_manual_gold_v2_000461_02_api2nl_precise | expanded ports source_file |
| 3083 | pychrono_manual_gold_v2_000461_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3084 | pychrono_manual_gold_v2_000461_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3085 | pychrono_manual_gold_v2_000461_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3086 | pychrono_manual_gold_v2_000461_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3087 | pychrono_manual_gold_v2_000461_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3088 | pychrono_manual_gold_v2_000462_01_api2nl_weak | expanded ports source_file |
| 3089 | pychrono_manual_gold_v2_000462_02_api2nl_precise | expanded ports source_file |
| 3090 | pychrono_manual_gold_v2_000462_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3091 | pychrono_manual_gold_v2_000462_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3092 | pychrono_manual_gold_v2_000462_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3093 | pychrono_manual_gold_v2_000462_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3094 | pychrono_manual_gold_v2_000462_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3095 | pychrono_manual_gold_v2_000463_01_api2nl_weak | expanded ports source_file |
| 3096 | pychrono_manual_gold_v2_000463_02_api2nl_precise | expanded ports source_file |
| 3097 | pychrono_manual_gold_v2_000463_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3098 | pychrono_manual_gold_v2_000463_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3099 | pychrono_manual_gold_v2_000463_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3100 | pychrono_manual_gold_v2_000463_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3101 | pychrono_manual_gold_v2_000463_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3102 | pychrono_manual_gold_v2_000464_01_api2nl_weak | expanded ports source_file |
| 3103 | pychrono_manual_gold_v2_000464_02_api2nl_precise | expanded ports source_file |
| 3104 | pychrono_manual_gold_v2_000464_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3105 | pychrono_manual_gold_v2_000464_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3106 | pychrono_manual_gold_v2_000464_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3107 | pychrono_manual_gold_v2_000464_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3108 | pychrono_manual_gold_v2_000464_07_repair_mixed | expanded ports source_file; user: fixed My a/an grammar |
| 3109 | pychrono_manual_gold_v2_000465_01_api2nl_weak | expanded ports source_file |
| 3110 | pychrono_manual_gold_v2_000465_02_api2nl_precise | expanded ports source_file |
| 3111 | pychrono_manual_gold_v2_000465_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3112 | pychrono_manual_gold_v2_000465_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3113 | pychrono_manual_gold_v2_000465_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3114 | pychrono_manual_gold_v2_000465_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3115 | pychrono_manual_gold_v2_000465_07_repair_mixed | expanded ports source_file |
| 3116 | pychrono_manual_gold_v2_000466_01_api2nl_weak | expanded ports source_file |
| 3117 | pychrono_manual_gold_v2_000466_02_api2nl_precise | expanded ports source_file |
| 3118 | pychrono_manual_gold_v2_000466_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3119 | pychrono_manual_gold_v2_000466_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3120 | pychrono_manual_gold_v2_000466_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3121 | pychrono_manual_gold_v2_000466_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3122 | pychrono_manual_gold_v2_000466_07_repair_mixed | expanded ports source_file |
| 3123 | pychrono_manual_gold_v2_000467_01_api2nl_weak | expanded ports source_file |
| 3124 | pychrono_manual_gold_v2_000467_02_api2nl_precise | expanded ports source_file |
| 3125 | pychrono_manual_gold_v2_000467_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3126 | pychrono_manual_gold_v2_000467_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3127 | pychrono_manual_gold_v2_000467_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3128 | pychrono_manual_gold_v2_000467_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3129 | pychrono_manual_gold_v2_000467_07_repair_mixed | expanded ports source_file |
| 3130 | pychrono_manual_gold_v2_000468_01_api2nl_weak | expanded ports source_file |
| 3131 | pychrono_manual_gold_v2_000468_02_api2nl_precise | expanded ports source_file |
| 3132 | pychrono_manual_gold_v2_000468_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3133 | pychrono_manual_gold_v2_000468_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3134 | pychrono_manual_gold_v2_000468_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3135 | pychrono_manual_gold_v2_000468_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3136 | pychrono_manual_gold_v2_000468_07_repair_mixed | expanded ports source_file |
| 3137 | pychrono_manual_gold_v2_000469_01_api2nl_weak | expanded ports source_file |
| 3138 | pychrono_manual_gold_v2_000469_02_api2nl_precise | expanded ports source_file |
| 3139 | pychrono_manual_gold_v2_000469_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3140 | pychrono_manual_gold_v2_000469_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3141 | pychrono_manual_gold_v2_000469_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3142 | pychrono_manual_gold_v2_000469_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3143 | pychrono_manual_gold_v2_000469_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 3144 | pychrono_manual_gold_v2_000470_01_api2nl_weak | expanded ports source_file |
| 3145 | pychrono_manual_gold_v2_000470_02_api2nl_precise | expanded ports source_file |
| 3146 | pychrono_manual_gold_v2_000470_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3147 | pychrono_manual_gold_v2_000470_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3148 | pychrono_manual_gold_v2_000470_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3149 | pychrono_manual_gold_v2_000470_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3150 | pychrono_manual_gold_v2_000470_07_repair_mixed | expanded ports source_file |
| 3151 | pychrono_manual_gold_v2_000471_01_api2nl_weak | expanded ports source_file |
| 3152 | pychrono_manual_gold_v2_000471_02_api2nl_precise | expanded ports source_file |
| 3153 | pychrono_manual_gold_v2_000471_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3154 | pychrono_manual_gold_v2_000471_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3155 | pychrono_manual_gold_v2_000471_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3156 | pychrono_manual_gold_v2_000471_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3157 | pychrono_manual_gold_v2_000471_07_repair_mixed | expanded ports source_file |
| 3158 | pychrono_manual_gold_v2_000472_01_api2nl_weak | expanded ports source_file |
| 3159 | pychrono_manual_gold_v2_000472_02_api2nl_precise | expanded ports source_file |
| 3160 | pychrono_manual_gold_v2_000472_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3161 | pychrono_manual_gold_v2_000472_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3162 | pychrono_manual_gold_v2_000472_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3163 | pychrono_manual_gold_v2_000472_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3164 | pychrono_manual_gold_v2_000472_07_repair_mixed | expanded ports source_file |
| 3165 | pychrono_manual_gold_v2_000473_01_api2nl_weak | expanded ports source_file |
| 3166 | pychrono_manual_gold_v2_000473_02_api2nl_precise | expanded ports source_file |
| 3167 | pychrono_manual_gold_v2_000473_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3168 | pychrono_manual_gold_v2_000473_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3169 | pychrono_manual_gold_v2_000473_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3170 | pychrono_manual_gold_v2_000473_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3171 | pychrono_manual_gold_v2_000473_07_repair_mixed | expanded ports source_file |
| 3172 | pychrono_manual_gold_v2_000474_01_api2nl_weak | expanded ports source_file |
| 3173 | pychrono_manual_gold_v2_000474_02_api2nl_precise | expanded ports source_file |
| 3174 | pychrono_manual_gold_v2_000474_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3175 | pychrono_manual_gold_v2_000474_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3176 | pychrono_manual_gold_v2_000474_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3177 | pychrono_manual_gold_v2_000474_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3178 | pychrono_manual_gold_v2_000474_07_repair_mixed | expanded ports source_file |
| 3179 | pychrono_manual_gold_v2_000475_01_api2nl_weak | expanded ports source_file |
| 3180 | pychrono_manual_gold_v2_000475_02_api2nl_precise | expanded ports source_file |
| 3181 | pychrono_manual_gold_v2_000475_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3182 | pychrono_manual_gold_v2_000475_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3183 | pychrono_manual_gold_v2_000475_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3184 | pychrono_manual_gold_v2_000475_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3185 | pychrono_manual_gold_v2_000475_07_repair_mixed | expanded ports source_file |
| 3186 | pychrono_manual_gold_v2_000476_01_api2nl_weak | expanded ports source_file |
| 3187 | pychrono_manual_gold_v2_000476_02_api2nl_precise | expanded ports source_file |
| 3188 | pychrono_manual_gold_v2_000476_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3189 | pychrono_manual_gold_v2_000476_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3190 | pychrono_manual_gold_v2_000476_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3191 | pychrono_manual_gold_v2_000476_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3192 | pychrono_manual_gold_v2_000476_07_repair_mixed | expanded ports source_file |
| 3193 | pychrono_manual_gold_v2_000477_01_api2nl_weak | expanded ports source_file |
| 3194 | pychrono_manual_gold_v2_000477_02_api2nl_precise | expanded ports source_file |
| 3195 | pychrono_manual_gold_v2_000477_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3196 | pychrono_manual_gold_v2_000477_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3197 | pychrono_manual_gold_v2_000477_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3198 | pychrono_manual_gold_v2_000477_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3199 | pychrono_manual_gold_v2_000477_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 3200 | pychrono_manual_gold_v2_000478_01_api2nl_weak | expanded ports source_file |
| 3201 | pychrono_manual_gold_v2_000478_02_api2nl_precise | expanded ports source_file |
| 3202 | pychrono_manual_gold_v2_000478_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3203 | pychrono_manual_gold_v2_000478_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3204 | pychrono_manual_gold_v2_000478_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3205 | pychrono_manual_gold_v2_000478_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3206 | pychrono_manual_gold_v2_000478_07_repair_mixed | expanded ports source_file |
| 3207 | pychrono_manual_gold_v2_000479_01_api2nl_weak | expanded ports source_file |
| 3208 | pychrono_manual_gold_v2_000479_02_api2nl_precise | expanded ports source_file |
| 3209 | pychrono_manual_gold_v2_000479_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3210 | pychrono_manual_gold_v2_000479_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3211 | pychrono_manual_gold_v2_000479_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3212 | pychrono_manual_gold_v2_000479_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3213 | pychrono_manual_gold_v2_000479_07_repair_mixed | expanded ports source_file |
| 3214 | pychrono_manual_gold_v2_000480_01_api2nl_weak | expanded ports source_file |
| 3215 | pychrono_manual_gold_v2_000480_02_api2nl_precise | expanded ports source_file |
| 3216 | pychrono_manual_gold_v2_000480_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3217 | pychrono_manual_gold_v2_000480_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3218 | pychrono_manual_gold_v2_000480_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3219 | pychrono_manual_gold_v2_000480_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3220 | pychrono_manual_gold_v2_000480_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 3221 | pychrono_manual_gold_v2_000481_01_api2nl_weak | expanded ports source_file |
| 3222 | pychrono_manual_gold_v2_000481_02_api2nl_precise | expanded ports source_file |
| 3223 | pychrono_manual_gold_v2_000481_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3224 | pychrono_manual_gold_v2_000481_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3225 | pychrono_manual_gold_v2_000481_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3226 | pychrono_manual_gold_v2_000481_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3227 | pychrono_manual_gold_v2_000481_07_repair_mixed | expanded ports source_file |
| 3228 | pychrono_manual_gold_v2_000482_01_api2nl_weak | expanded ports source_file |
| 3229 | pychrono_manual_gold_v2_000482_02_api2nl_precise | expanded ports source_file |
| 3230 | pychrono_manual_gold_v2_000482_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3231 | pychrono_manual_gold_v2_000482_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3232 | pychrono_manual_gold_v2_000482_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3233 | pychrono_manual_gold_v2_000482_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3234 | pychrono_manual_gold_v2_000482_07_repair_mixed | expanded ports source_file |
| 3235 | pychrono_manual_gold_v2_000483_01_api2nl_weak | assistant: updated shape optimization numeric constant; expanded ports source_file |
| 3236 | pychrono_manual_gold_v2_000483_02_api2nl_precise | assistant: updated shape optimization numeric constant; expanded ports source_file |
| 3237 | pychrono_manual_gold_v2_000483_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; assistant: updated shape optimization numeric constant; expanded ports source_file |
| 3238 | pychrono_manual_gold_v2_000483_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; assistant: updated shape optimization numeric constant; expanded ports source_file |
| 3239 | pychrono_manual_gold_v2_000483_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; assistant: updated shape optimization numeric constant; expanded ports source_file |
| 3240 | pychrono_manual_gold_v2_000483_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; assistant: updated shape optimization numeric constant; expanded ports source_file; user: updated shape optimization numeric constant |
| 3241 | pychrono_manual_gold_v2_000483_07_repair_mixed | assistant: updated shape optimization numeric constant; expanded ports source_file; user: replaced user record wording |
| 3242 | pychrono_manual_gold_v2_000484_01_api2nl_weak | expanded ports source_file |
| 3243 | pychrono_manual_gold_v2_000484_02_api2nl_precise | expanded ports source_file |
| 3244 | pychrono_manual_gold_v2_000484_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3245 | pychrono_manual_gold_v2_000484_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3246 | pychrono_manual_gold_v2_000484_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3247 | pychrono_manual_gold_v2_000484_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3248 | pychrono_manual_gold_v2_000484_07_repair_mixed | expanded ports source_file |
| 3249 | pychrono_manual_gold_v2_000485_01_api2nl_weak | expanded ports source_file |
| 3250 | pychrono_manual_gold_v2_000485_02_api2nl_precise | expanded ports source_file |
| 3251 | pychrono_manual_gold_v2_000485_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3252 | pychrono_manual_gold_v2_000485_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3253 | pychrono_manual_gold_v2_000485_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3254 | pychrono_manual_gold_v2_000485_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3255 | pychrono_manual_gold_v2_000485_07_repair_mixed | expanded ports source_file |
| 3256 | pychrono_manual_gold_v2_000486_01_api2nl_weak | expanded ports source_file |
| 3257 | pychrono_manual_gold_v2_000486_02_api2nl_precise | expanded ports source_file |
| 3258 | pychrono_manual_gold_v2_000486_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3259 | pychrono_manual_gold_v2_000486_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3260 | pychrono_manual_gold_v2_000486_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3261 | pychrono_manual_gold_v2_000486_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3262 | pychrono_manual_gold_v2_000486_07_repair_mixed | expanded ports source_file |
| 3263 | pychrono_manual_gold_v2_000487_01_api2nl_weak | expanded ports source_file |
| 3264 | pychrono_manual_gold_v2_000487_02_api2nl_precise | expanded ports source_file |
| 3265 | pychrono_manual_gold_v2_000487_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3266 | pychrono_manual_gold_v2_000487_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3267 | pychrono_manual_gold_v2_000487_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3268 | pychrono_manual_gold_v2_000487_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3269 | pychrono_manual_gold_v2_000487_07_repair_mixed | expanded ports source_file |
| 3270 | pychrono_manual_gold_v2_000488_01_api2nl_weak | expanded ports source_file |
| 3271 | pychrono_manual_gold_v2_000488_02_api2nl_precise | expanded ports source_file |
| 3272 | pychrono_manual_gold_v2_000488_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3273 | pychrono_manual_gold_v2_000488_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3274 | pychrono_manual_gold_v2_000488_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3275 | pychrono_manual_gold_v2_000488_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3276 | pychrono_manual_gold_v2_000488_07_repair_mixed | expanded ports source_file |
| 3277 | pychrono_manual_gold_v2_000489_01_api2nl_weak | expanded ports source_file |
| 3278 | pychrono_manual_gold_v2_000489_02_api2nl_precise | expanded ports source_file |
| 3279 | pychrono_manual_gold_v2_000489_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3280 | pychrono_manual_gold_v2_000489_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3281 | pychrono_manual_gold_v2_000489_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3282 | pychrono_manual_gold_v2_000489_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3283 | pychrono_manual_gold_v2_000489_07_repair_mixed | expanded ports source_file |
| 3284 | pychrono_manual_gold_v2_000490_01_api2nl_weak | expanded ports source_file |
| 3285 | pychrono_manual_gold_v2_000490_02_api2nl_precise | expanded ports source_file |
| 3286 | pychrono_manual_gold_v2_000490_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3287 | pychrono_manual_gold_v2_000490_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3288 | pychrono_manual_gold_v2_000490_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3289 | pychrono_manual_gold_v2_000490_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3290 | pychrono_manual_gold_v2_000490_07_repair_mixed | expanded ports source_file |
| 3291 | pychrono_manual_gold_v2_000491_01_api2nl_weak | expanded ports source_file |
| 3292 | pychrono_manual_gold_v2_000491_02_api2nl_precise | expanded ports source_file |
| 3293 | pychrono_manual_gold_v2_000491_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3294 | pychrono_manual_gold_v2_000491_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3295 | pychrono_manual_gold_v2_000491_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3296 | pychrono_manual_gold_v2_000491_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3297 | pychrono_manual_gold_v2_000491_07_repair_mixed | expanded ports source_file |
| 3298 | pychrono_manual_gold_v2_000492_01_api2nl_weak | expanded ports source_file |
| 3299 | pychrono_manual_gold_v2_000492_02_api2nl_precise | expanded ports source_file |
| 3300 | pychrono_manual_gold_v2_000492_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3301 | pychrono_manual_gold_v2_000492_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3302 | pychrono_manual_gold_v2_000492_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3303 | pychrono_manual_gold_v2_000492_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3304 | pychrono_manual_gold_v2_000492_07_repair_mixed | expanded ports source_file |
| 3305 | pychrono_manual_gold_v2_000493_01_api2nl_weak | expanded ports source_file |
| 3306 | pychrono_manual_gold_v2_000493_02_api2nl_precise | expanded ports source_file |
| 3307 | pychrono_manual_gold_v2_000493_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3308 | pychrono_manual_gold_v2_000493_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3309 | pychrono_manual_gold_v2_000493_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3310 | pychrono_manual_gold_v2_000493_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3311 | pychrono_manual_gold_v2_000493_07_repair_mixed | expanded ports source_file |
| 3312 | pychrono_manual_gold_v2_000494_01_api2nl_weak | expanded ports source_file |
| 3313 | pychrono_manual_gold_v2_000494_02_api2nl_precise | expanded ports source_file |
| 3314 | pychrono_manual_gold_v2_000494_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3315 | pychrono_manual_gold_v2_000494_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3316 | pychrono_manual_gold_v2_000494_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3317 | pychrono_manual_gold_v2_000494_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3318 | pychrono_manual_gold_v2_000494_07_repair_mixed | expanded ports source_file |
| 3319 | pychrono_manual_gold_v2_000495_01_api2nl_weak | expanded ports source_file |
| 3320 | pychrono_manual_gold_v2_000495_02_api2nl_precise | expanded ports source_file |
| 3321 | pychrono_manual_gold_v2_000495_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3322 | pychrono_manual_gold_v2_000495_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3323 | pychrono_manual_gold_v2_000495_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3324 | pychrono_manual_gold_v2_000495_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3325 | pychrono_manual_gold_v2_000495_07_repair_mixed | expanded ports source_file |
| 3326 | pychrono_manual_gold_v2_000496_01_api2nl_weak | expanded ports source_file |
| 3327 | pychrono_manual_gold_v2_000496_02_api2nl_precise | expanded ports source_file |
| 3328 | pychrono_manual_gold_v2_000496_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3329 | pychrono_manual_gold_v2_000496_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3330 | pychrono_manual_gold_v2_000496_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3331 | pychrono_manual_gold_v2_000496_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3332 | pychrono_manual_gold_v2_000496_07_repair_mixed | expanded ports source_file |
| 3333 | pychrono_manual_gold_v2_000497_01_api2nl_weak | expanded ports source_file |
| 3334 | pychrono_manual_gold_v2_000497_02_api2nl_precise | expanded ports source_file |
| 3335 | pychrono_manual_gold_v2_000497_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3336 | pychrono_manual_gold_v2_000497_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3337 | pychrono_manual_gold_v2_000497_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3338 | pychrono_manual_gold_v2_000497_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3339 | pychrono_manual_gold_v2_000497_07_repair_mixed | expanded ports source_file |
| 3340 | pychrono_manual_gold_v2_000498_01_api2nl_weak | expanded ports source_file |
| 3341 | pychrono_manual_gold_v2_000498_02_api2nl_precise | expanded ports source_file |
| 3342 | pychrono_manual_gold_v2_000498_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3343 | pychrono_manual_gold_v2_000498_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3344 | pychrono_manual_gold_v2_000498_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3345 | pychrono_manual_gold_v2_000498_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3346 | pychrono_manual_gold_v2_000498_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 3347 | pychrono_manual_gold_v2_000499_01_api2nl_weak | expanded ports source_file |
| 3348 | pychrono_manual_gold_v2_000499_02_api2nl_precise | expanded ports source_file |
| 3349 | pychrono_manual_gold_v2_000499_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3350 | pychrono_manual_gold_v2_000499_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3351 | pychrono_manual_gold_v2_000499_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3352 | pychrono_manual_gold_v2_000499_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3353 | pychrono_manual_gold_v2_000499_07_repair_mixed | expanded ports source_file |
| 3354 | pychrono_manual_gold_v2_000500_01_api2nl_weak | expanded ports source_file |
| 3355 | pychrono_manual_gold_v2_000500_02_api2nl_precise | expanded ports source_file |
| 3356 | pychrono_manual_gold_v2_000500_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3357 | pychrono_manual_gold_v2_000500_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3358 | pychrono_manual_gold_v2_000500_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3359 | pychrono_manual_gold_v2_000500_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3360 | pychrono_manual_gold_v2_000500_07_repair_mixed | expanded ports source_file; user: replaced user record wording |
| 3361 | pychrono_manual_gold_v2_000501_01_api2nl_weak | expanded ports source_file |
| 3362 | pychrono_manual_gold_v2_000501_02_api2nl_precise | expanded ports source_file |
| 3363 | pychrono_manual_gold_v2_000501_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3364 | pychrono_manual_gold_v2_000501_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3365 | pychrono_manual_gold_v2_000501_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3366 | pychrono_manual_gold_v2_000501_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3367 | pychrono_manual_gold_v2_000501_07_repair_mixed | expanded ports source_file |
| 3368 | pychrono_manual_gold_v2_000502_01_api2nl_weak | expanded ports source_file |
| 3369 | pychrono_manual_gold_v2_000502_02_api2nl_precise | expanded ports source_file |
| 3370 | pychrono_manual_gold_v2_000502_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3371 | pychrono_manual_gold_v2_000502_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3372 | pychrono_manual_gold_v2_000502_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3373 | pychrono_manual_gold_v2_000502_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3374 | pychrono_manual_gold_v2_000502_07_repair_mixed | expanded ports source_file |
| 3375 | pychrono_manual_gold_v2_000503_01_api2nl_weak | expanded ports source_file |
| 3376 | pychrono_manual_gold_v2_000503_02_api2nl_precise | expanded ports source_file |
| 3377 | pychrono_manual_gold_v2_000503_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3378 | pychrono_manual_gold_v2_000503_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3379 | pychrono_manual_gold_v2_000503_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3380 | pychrono_manual_gold_v2_000503_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3381 | pychrono_manual_gold_v2_000503_07_repair_mixed | expanded ports source_file |
| 3382 | pychrono_manual_gold_v2_000504_01_api2nl_weak | expanded ports source_file |
| 3383 | pychrono_manual_gold_v2_000504_02_api2nl_precise | expanded ports source_file |
| 3384 | pychrono_manual_gold_v2_000504_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3385 | pychrono_manual_gold_v2_000504_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3386 | pychrono_manual_gold_v2_000504_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3387 | pychrono_manual_gold_v2_000504_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3388 | pychrono_manual_gold_v2_000504_07_repair_mixed | expanded ports source_file |
| 3389 | pychrono_manual_gold_v2_000505_01_api2nl_weak | expanded ports source_file |
| 3390 | pychrono_manual_gold_v2_000505_02_api2nl_precise | expanded ports source_file |
| 3391 | pychrono_manual_gold_v2_000505_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3392 | pychrono_manual_gold_v2_000505_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3393 | pychrono_manual_gold_v2_000505_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3394 | pychrono_manual_gold_v2_000505_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3395 | pychrono_manual_gold_v2_000505_07_repair_mixed | expanded ports source_file |
| 3396 | pychrono_manual_gold_v2_000506_01_api2nl_weak | expanded ports source_file |
| 3397 | pychrono_manual_gold_v2_000506_02_api2nl_precise | expanded ports source_file |
| 3398 | pychrono_manual_gold_v2_000506_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3399 | pychrono_manual_gold_v2_000506_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3400 | pychrono_manual_gold_v2_000506_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3401 | pychrono_manual_gold_v2_000506_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3402 | pychrono_manual_gold_v2_000506_07_repair_mixed | expanded ports source_file |
| 3403 | pychrono_manual_gold_v2_000507_01_api2nl_weak | expanded ports source_file |
| 3404 | pychrono_manual_gold_v2_000507_02_api2nl_precise | expanded ports source_file |
| 3405 | pychrono_manual_gold_v2_000507_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3406 | pychrono_manual_gold_v2_000507_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3407 | pychrono_manual_gold_v2_000507_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3408 | pychrono_manual_gold_v2_000507_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3409 | pychrono_manual_gold_v2_000507_07_repair_mixed | expanded ports source_file |
| 3410 | pychrono_manual_gold_v2_000508_01_api2nl_weak | expanded ports source_file |
| 3411 | pychrono_manual_gold_v2_000508_02_api2nl_precise | expanded ports source_file |
| 3412 | pychrono_manual_gold_v2_000508_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3413 | pychrono_manual_gold_v2_000508_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3414 | pychrono_manual_gold_v2_000508_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3415 | pychrono_manual_gold_v2_000508_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3416 | pychrono_manual_gold_v2_000508_07_repair_mixed | expanded ports source_file |
| 3417 | pychrono_manual_gold_v2_000509_01_api2nl_weak | expanded ports source_file |
| 3418 | pychrono_manual_gold_v2_000509_02_api2nl_precise | expanded ports source_file |
| 3419 | pychrono_manual_gold_v2_000509_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3420 | pychrono_manual_gold_v2_000509_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3421 | pychrono_manual_gold_v2_000509_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3422 | pychrono_manual_gold_v2_000509_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3423 | pychrono_manual_gold_v2_000509_07_repair_mixed | expanded ports source_file |
| 3424 | pychrono_manual_gold_v2_000510_01_api2nl_weak | expanded ports source_file |
| 3425 | pychrono_manual_gold_v2_000510_02_api2nl_precise | expanded ports source_file |
| 3426 | pychrono_manual_gold_v2_000510_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3427 | pychrono_manual_gold_v2_000510_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3428 | pychrono_manual_gold_v2_000510_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3429 | pychrono_manual_gold_v2_000510_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3430 | pychrono_manual_gold_v2_000510_07_repair_mixed | expanded ports source_file |
| 3433 | pychrono_manual_gold_v2_000511_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 3434 | pychrono_manual_gold_v2_000511_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 3435 | pychrono_manual_gold_v2_000511_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 3436 | pychrono_manual_gold_v2_000511_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 3440 | pychrono_manual_gold_v2_000512_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 3441 | pychrono_manual_gold_v2_000512_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 3442 | pychrono_manual_gold_v2_000512_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 3443 | pychrono_manual_gold_v2_000512_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 3447 | pychrono_manual_gold_v2_000513_03_nl2api_weak | assistant: removed RECORD_VARIANT assignment |
| 3448 | pychrono_manual_gold_v2_000513_04_nl2api_precise | assistant: removed RECORD_VARIANT assignment |
| 3449 | pychrono_manual_gold_v2_000513_05_nl2code_weak | assistant: removed RECORD_VARIANT assignment |
| 3450 | pychrono_manual_gold_v2_000513_06_nl2code_precise | assistant: removed RECORD_VARIANT assignment |
| 3452 | pychrono_simbench_reasoning_v1_3_000001_multiturn_fea_euler_beam_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3453 | pychrono_simbench_reasoning_v1_3_000001_multiturn_fea_euler_beam_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3454 | pychrono_simbench_reasoning_v1_3_000001_multiturn_fea_euler_beam_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3455 | pychrono_simbench_reasoning_v1_3_000002_modify_fea_euler_beam | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3456 | pychrono_simbench_reasoning_v1_3_000003_repair_fea_euler_beam | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3457 | pychrono_simbench_reasoning_v1_3_000004_multiturn_fea_ancf_beam_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3458 | pychrono_simbench_reasoning_v1_3_000004_multiturn_fea_ancf_beam_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3459 | pychrono_simbench_reasoning_v1_3_000004_multiturn_fea_ancf_beam_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3460 | pychrono_simbench_reasoning_v1_3_000005_modify_fea_ancf_beam | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3461 | pychrono_simbench_reasoning_v1_3_000006_repair_fea_ancf_beam | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3462 | pychrono_simbench_reasoning_v1_3_000007_multiturn_fea_ancf_cable_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3463 | pychrono_simbench_reasoning_v1_3_000007_multiturn_fea_ancf_cable_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3464 | pychrono_simbench_reasoning_v1_3_000007_multiturn_fea_ancf_cable_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3465 | pychrono_simbench_reasoning_v1_3_000008_modify_fea_ancf_cable | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3466 | pychrono_simbench_reasoning_v1_3_000009_repair_fea_ancf_cable | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3467 | pychrono_simbench_reasoning_v1_3_000010_multiturn_multi_link_pendulum_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3468 | pychrono_simbench_reasoning_v1_3_000010_multiturn_multi_link_pendulum_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3469 | pychrono_simbench_reasoning_v1_3_000010_multiturn_multi_link_pendulum_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3470 | pychrono_simbench_reasoning_v1_3_000011_modify_multi_link_pendulum | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3471 | pychrono_simbench_reasoning_v1_3_000012_repair_multi_link_pendulum | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3472 | pychrono_simbench_reasoning_v1_3_000013_multiturn_gear_constraints_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3473 | pychrono_simbench_reasoning_v1_3_000013_multiturn_gear_constraints_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3474 | pychrono_simbench_reasoning_v1_3_000013_multiturn_gear_constraints_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3475 | pychrono_simbench_reasoning_v1_3_000014_modify_gear_constraints | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3476 | pychrono_simbench_reasoning_v1_3_000015_repair_gear_constraints | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3477 | pychrono_simbench_reasoning_v1_3_000016_multiturn_bushing_flexible_joint_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3478 | pychrono_simbench_reasoning_v1_3_000016_multiturn_bushing_flexible_joint_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3479 | pychrono_simbench_reasoning_v1_3_000016_multiturn_bushing_flexible_joint_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3480 | pychrono_simbench_reasoning_v1_3_000017_modify_bushing_flexible_joint | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3481 | pychrono_simbench_reasoning_v1_3_000018_repair_bushing_flexible_joint | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3482 | pychrono_simbench_reasoning_v1_3_000019_multiturn_planar_joint_with_tsda_spring_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3483 | pychrono_simbench_reasoning_v1_3_000019_multiturn_planar_joint_with_tsda_spring_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3484 | pychrono_simbench_reasoning_v1_3_000019_multiturn_planar_joint_with_tsda_spring_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3485 | pychrono_simbench_reasoning_v1_3_000020_modify_planar_joint_with_tsda_spring | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3486 | pychrono_simbench_reasoning_v1_3_000021_repair_planar_joint_with_tsda_spring | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3487 | pychrono_simbench_reasoning_v1_3_000022_multiturn_actuated_prismatic_joint_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3488 | pychrono_simbench_reasoning_v1_3_000022_multiturn_actuated_prismatic_joint_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3489 | pychrono_simbench_reasoning_v1_3_000022_multiturn_actuated_prismatic_joint_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3490 | pychrono_simbench_reasoning_v1_3_000023_modify_actuated_prismatic_joint | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3491 | pychrono_simbench_reasoning_v1_3_000024_repair_actuated_prismatic_joint | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3492 | pychrono_simbench_reasoning_v1_3_000025_multiturn_joint_limits_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3493 | pychrono_simbench_reasoning_v1_3_000025_multiturn_joint_limits_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3494 | pychrono_simbench_reasoning_v1_3_000025_multiturn_joint_limits_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3495 | pychrono_simbench_reasoning_v1_3_000026_modify_joint_limits | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3496 | pychrono_simbench_reasoning_v1_3_000027_repair_joint_limits | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3497 | pychrono_simbench_reasoning_v1_3_000028_multiturn_rotational_spring_damper_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3498 | pychrono_simbench_reasoning_v1_3_000028_multiturn_rotational_spring_damper_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3499 | pychrono_simbench_reasoning_v1_3_000028_multiturn_rotational_spring_damper_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3500 | pychrono_simbench_reasoning_v1_3_000029_modify_rotational_spring_damper | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3501 | pychrono_simbench_reasoning_v1_3_000030_repair_rotational_spring_damper | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3502 | pychrono_simbench_reasoning_v1_3_000031_multiturn_spring_damper_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3503 | pychrono_simbench_reasoning_v1_3_000031_multiturn_spring_damper_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3504 | pychrono_simbench_reasoning_v1_3_000031_multiturn_spring_damper_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3505 | pychrono_simbench_reasoning_v1_3_000032_modify_spring_damper | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3506 | pychrono_simbench_reasoning_v1_3_000033_repair_spring_damper | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3507 | pychrono_simbench_reasoning_v1_3_000034_multiturn_pendulum_revolute_turn01 | assistant: removed RECORD_VARIANT assignment; fixed source_file mbs/single_pendulum/single_pendulum.py -> mbs/single_pendulum/SinglePendulum.py; user: removed simbench variant sentence |
| 3508 | pychrono_simbench_reasoning_v1_3_000034_multiturn_pendulum_revolute_turn02 | assistant: removed RECORD_VARIANT assignment; fixed source_file mbs/single_pendulum/single_pendulum.py -> mbs/single_pendulum/SinglePendulum.py; user: removed RECORD_VARIANT assignment |
| 3509 | pychrono_simbench_reasoning_v1_3_000034_multiturn_pendulum_revolute_turn03 | assistant: removed RECORD_VARIANT assignment; fixed source_file mbs/single_pendulum/single_pendulum.py -> mbs/single_pendulum/SinglePendulum.py; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3510 | pychrono_simbench_reasoning_v1_3_000035_modify_pendulum_revolute | assistant: removed RECORD_VARIANT assignment; fixed source_file mbs/single_pendulum/single_pendulum.py -> mbs/single_pendulum/SinglePendulum.py; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3511 | pychrono_simbench_reasoning_v1_3_000036_repair_pendulum_revolute | assistant: removed RECORD_VARIANT assignment; fixed source_file mbs/single_pendulum/single_pendulum.py -> mbs/single_pendulum/SinglePendulum.py; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3512 | pychrono_simbench_reasoning_v1_3_000037_multiturn_kinematic_linkage_turn01 | assistant: removed RECORD_VARIANT assignment; fixed source_file mbs/slider_crank/slider_crank.py -> mbs/slider_crank/SliderCrank.py; user: removed simbench variant sentence |
| 3513 | pychrono_simbench_reasoning_v1_3_000037_multiturn_kinematic_linkage_turn02 | assistant: removed RECORD_VARIANT assignment; fixed source_file mbs/slider_crank/slider_crank.py -> mbs/slider_crank/SliderCrank.py; user: removed RECORD_VARIANT assignment |
| 3514 | pychrono_simbench_reasoning_v1_3_000037_multiturn_kinematic_linkage_turn03 | assistant: removed RECORD_VARIANT assignment; fixed source_file mbs/slider_crank/slider_crank.py -> mbs/slider_crank/SliderCrank.py; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3515 | pychrono_simbench_reasoning_v1_3_000038_modify_kinematic_linkage | assistant: removed RECORD_VARIANT assignment; fixed source_file mbs/slider_crank/slider_crank.py -> mbs/slider_crank/SliderCrank.py; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3516 | pychrono_simbench_reasoning_v1_3_000039_repair_kinematic_linkage | assistant: removed RECORD_VARIANT assignment; fixed source_file mbs/slider_crank/slider_crank.py -> mbs/slider_crank/SliderCrank.py; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3517 | pychrono_simbench_reasoning_v1_3_000040_multiturn_shaft_coupling_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3518 | pychrono_simbench_reasoning_v1_3_000040_multiturn_shaft_coupling_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3519 | pychrono_simbench_reasoning_v1_3_000040_multiturn_shaft_coupling_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3520 | pychrono_simbench_reasoning_v1_3_000041_modify_shaft_coupling | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3521 | pychrono_simbench_reasoning_v1_3_000042_repair_shaft_coupling | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3522 | pychrono_simbench_reasoning_v1_3_000043_multiturn_contact_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3523 | pychrono_simbench_reasoning_v1_3_000043_multiturn_contact_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3524 | pychrono_simbench_reasoning_v1_3_000043_multiturn_contact_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3525 | pychrono_simbench_reasoning_v1_3_000044_modify_contact | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3526 | pychrono_simbench_reasoning_v1_3_000045_repair_contact | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3527 | pychrono_simbench_reasoning_v1_3_000046_multiturn_vibration_isolation_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3528 | pychrono_simbench_reasoning_v1_3_000046_multiturn_vibration_isolation_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3529 | pychrono_simbench_reasoning_v1_3_000046_multiturn_vibration_isolation_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3530 | pychrono_simbench_reasoning_v1_3_000047_modify_vibration_isolation | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3531 | pychrono_simbench_reasoning_v1_3_000048_repair_vibration_isolation | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3532 | pychrono_simbench_reasoning_v1_3_000049_multiturn_vibration_control_turn01 | assistant: removed RECORD_VARIANT assignment; user: removed simbench variant sentence |
| 3533 | pychrono_simbench_reasoning_v1_3_000049_multiturn_vibration_control_turn02 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment |
| 3534 | pychrono_simbench_reasoning_v1_3_000049_multiturn_vibration_control_turn03 | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3535 | pychrono_simbench_reasoning_v1_3_000050_modify_vibration_control | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3536 | pychrono_simbench_reasoning_v1_3_000051_repair_vibration_control | assistant: removed RECORD_VARIANT assignment; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3537 | pychrono_simbench_reasoning_v1_3_000052_multiturn_spring_damper_turn01 | assistant: removed RECORD_VARIANT assignment; fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py; user: removed simbench variant sentence |
| 3538 | pychrono_simbench_reasoning_v1_3_000052_multiturn_spring_damper_turn02 | assistant: removed RECORD_VARIANT assignment; fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py; user: removed RECORD_VARIANT assignment |
| 3539 | pychrono_simbench_reasoning_v1_3_000052_multiturn_spring_damper_turn03 | assistant: removed RECORD_VARIANT assignment; fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3540 | pychrono_simbench_reasoning_v1_3_000053_modify_spring_damper | assistant: removed RECORD_VARIANT assignment; fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3541 | pychrono_simbench_reasoning_v1_3_000054_repair_spring_damper | assistant: removed RECORD_VARIANT assignment; fixed source_file ports/constrained_spring_with_x_load.py -> codex/sft_data/gold_rewrite/scripts/000021_nl2code_constrained_spring_x_load.py; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3542 | pychrono_simbench_reasoning_v1_3_000055_multiturn_distance_constraint_pendulum_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed simbench variant sentence |
| 3543 | pychrono_simbench_reasoning_v1_3_000055_multiturn_distance_constraint_pendulum_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3544 | pychrono_simbench_reasoning_v1_3_000055_multiturn_distance_constraint_pendulum_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3545 | pychrono_simbench_reasoning_v1_3_000056_modify_distance_constraint_pendulum | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3546 | pychrono_simbench_reasoning_v1_3_000057_repair_distance_constraint_pendulum | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3547 | pychrono_simbench_reasoning_v1_3_000058_multiturn_tiny_constant_force_mass_point_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3548 | pychrono_simbench_reasoning_v1_3_000058_multiturn_tiny_constant_force_mass_point_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3549 | pychrono_simbench_reasoning_v1_3_000058_multiturn_tiny_constant_force_mass_point_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3550 | pychrono_simbench_reasoning_v1_3_000059_modify_tiny_constant_force_mass_point | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3551 | pychrono_simbench_reasoning_v1_3_000060_repair_tiny_constant_force_mass_point | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3552 | pychrono_simbench_reasoning_v1_3_000061_multiturn_cartesian_bushing_spring_damper_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3553 | pychrono_simbench_reasoning_v1_3_000061_multiturn_cartesian_bushing_spring_damper_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3554 | pychrono_simbench_reasoning_v1_3_000061_multiturn_cartesian_bushing_spring_damper_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3555 | pychrono_simbench_reasoning_v1_3_000062_modify_cartesian_bushing_spring_damper | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3556 | pychrono_simbench_reasoning_v1_3_000063_repair_cartesian_bushing_spring_damper | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3557 | pychrono_simbench_reasoning_v1_3_000064_multiturn_coordinate_motor_offset_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3558 | pychrono_simbench_reasoning_v1_3_000064_multiturn_coordinate_motor_offset_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3559 | pychrono_simbench_reasoning_v1_3_000064_multiturn_coordinate_motor_offset_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3560 | pychrono_simbench_reasoning_v1_3_000065_modify_coordinate_motor_offset | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3561 | pychrono_simbench_reasoning_v1_3_000066_repair_coordinate_motor_offset | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3562 | pychrono_simbench_reasoning_v1_3_000067_multiturn_nonlinear_coordinate_spring_damper_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3563 | pychrono_simbench_reasoning_v1_3_000067_multiturn_nonlinear_coordinate_spring_damper_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3564 | pychrono_simbench_reasoning_v1_3_000067_multiturn_nonlinear_coordinate_spring_damper_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3565 | pychrono_simbench_reasoning_v1_3_000068_modify_nonlinear_coordinate_spring_damper | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3566 | pychrono_simbench_reasoning_v1_3_000069_repair_nonlinear_coordinate_spring_damper | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3567 | pychrono_simbench_reasoning_v1_3_000070_multiturn_distance_constraint_mass_turn01 | expanded ports source_file |
| 3568 | pychrono_simbench_reasoning_v1_3_000070_multiturn_distance_constraint_mass_turn02 | expanded ports source_file |
| 3569 | pychrono_simbench_reasoning_v1_3_000070_multiturn_distance_constraint_mass_turn03 | expanded ports source_file; user: replaced 'SimBench-style regression' |
| 3570 | pychrono_simbench_reasoning_v1_3_000071_modify_distance_constraint_mass | expanded ports source_file; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3571 | pychrono_simbench_reasoning_v1_3_000072_repair_distance_constraint_mass | expanded ports source_file; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3572 | pychrono_simbench_reasoning_v1_3_000073_multiturn_prismatic_linear_spring_damper_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3573 | pychrono_simbench_reasoning_v1_3_000073_multiturn_prismatic_linear_spring_damper_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3574 | pychrono_simbench_reasoning_v1_3_000073_multiturn_prismatic_linear_spring_damper_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3575 | pychrono_simbench_reasoning_v1_3_000074_modify_prismatic_linear_spring_damper | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3576 | pychrono_simbench_reasoning_v1_3_000075_repair_prismatic_linear_spring_damper | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3577 | pychrono_simbench_reasoning_v1_3_000076_multiturn_mass_proportional_gravity_load_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3578 | pychrono_simbench_reasoning_v1_3_000076_multiturn_mass_proportional_gravity_load_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3579 | pychrono_simbench_reasoning_v1_3_000076_multiturn_mass_proportional_gravity_load_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3580 | pychrono_simbench_reasoning_v1_3_000077_modify_mass_proportional_gravity_load | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3581 | pychrono_simbench_reasoning_v1_3_000078_repair_mass_proportional_gravity_load | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3582 | pychrono_simbench_reasoning_v1_3_000079_multiturn_prismatic_mass_1d_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed simbench variant sentence |
| 3583 | pychrono_simbench_reasoning_v1_3_000079_multiturn_prismatic_mass_1d_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3584 | pychrono_simbench_reasoning_v1_3_000079_multiturn_prismatic_mass_1d_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3585 | pychrono_simbench_reasoning_v1_3_000080_modify_prismatic_mass_1d | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3586 | pychrono_simbench_reasoning_v1_3_000081_repair_prismatic_mass_1d | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3587 | pychrono_simbench_reasoning_v1_3_000082_multiturn_free_mass_point_constant_velocity_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3588 | pychrono_simbench_reasoning_v1_3_000082_multiturn_free_mass_point_constant_velocity_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3589 | pychrono_simbench_reasoning_v1_3_000082_multiturn_free_mass_point_constant_velocity_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3590 | pychrono_simbench_reasoning_v1_3_000083_modify_free_mass_point_constant_velocity | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3591 | pychrono_simbench_reasoning_v1_3_000084_repair_free_mass_point_constant_velocity | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3592 | pychrono_simbench_reasoning_v1_3_000085_multiturn_planar_mass_point_2d_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3593 | pychrono_simbench_reasoning_v1_3_000085_multiturn_planar_mass_point_2d_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3594 | pychrono_simbench_reasoning_v1_3_000085_multiturn_planar_mass_point_2d_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3595 | pychrono_simbench_reasoning_v1_3_000086_modify_planar_mass_point_2d | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3596 | pychrono_simbench_reasoning_v1_3_000087_repair_planar_mass_point_2d | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3597 | pychrono_simbench_reasoning_v1_3_000088_multiturn_revolute_z_torque_turn01 | expanded ports source_file; user: removed simbench variant sentence |
| 3598 | pychrono_simbench_reasoning_v1_3_000088_multiturn_revolute_z_torque_turn02 | expanded ports source_file |
| 3599 | pychrono_simbench_reasoning_v1_3_000088_multiturn_revolute_z_torque_turn03 | expanded ports source_file; user: replaced 'SimBench-style regression' |
| 3600 | pychrono_simbench_reasoning_v1_3_000089_modify_revolute_z_torque | expanded ports source_file; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3601 | pychrono_simbench_reasoning_v1_3_000090_repair_revolute_z_torque | expanded ports source_file; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3602 | pychrono_simbench_reasoning_v1_3_000091_multiturn_planar_rigid_body_2d_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3603 | pychrono_simbench_reasoning_v1_3_000091_multiturn_planar_rigid_body_2d_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3604 | pychrono_simbench_reasoning_v1_3_000091_multiturn_planar_rigid_body_2d_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3605 | pychrono_simbench_reasoning_v1_3_000092_modify_planar_rigid_body_2d | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3606 | pychrono_simbench_reasoning_v1_3_000093_repair_planar_rigid_body_2d | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3607 | pychrono_simbench_reasoning_v1_3_000094_multiturn_rigid_body_bushing_launch_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed simbench variant sentence |
| 3608 | pychrono_simbench_reasoning_v1_3_000094_multiturn_rigid_body_bushing_launch_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3609 | pychrono_simbench_reasoning_v1_3_000094_multiturn_rigid_body_bushing_launch_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3610 | pychrono_simbench_reasoning_v1_3_000095_modify_rigid_body_bushing_launch | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3611 | pychrono_simbench_reasoning_v1_3_000096_repair_rigid_body_bushing_launch | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3612 | pychrono_simbench_reasoning_v1_3_000097_multiturn_shaft_rotational_mass_1d_turn01 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file |
| 3613 | pychrono_simbench_reasoning_v1_3_000097_multiturn_shaft_rotational_mass_1d_turn02 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment |
| 3614 | pychrono_simbench_reasoning_v1_3_000097_multiturn_shaft_rotational_mass_1d_turn03 | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'SimBench-style regression' |
| 3615 | pychrono_simbench_reasoning_v1_3_000098_modify_shaft_rotational_mass_1d | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3616 | pychrono_simbench_reasoning_v1_3_000099_repair_shaft_rotational_mass_1d | assistant: removed RECORD_VARIANT assignment; expanded ports source_file; user: removed RECORD_VARIANT assignment; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
| 3617 | pychrono_simbench_reasoning_v1_3_000100_multiturn_linear_tsda_spring_mass_turn01 | expanded ports source_file |
| 3618 | pychrono_simbench_reasoning_v1_3_000100_multiturn_linear_tsda_spring_mass_turn02 | expanded ports source_file |
| 3619 | pychrono_simbench_reasoning_v1_3_000100_multiturn_linear_tsda_spring_mass_turn03 | expanded ports source_file; user: replaced 'SimBench-style regression' |
| 3620 | pychrono_simbench_reasoning_v1_3_000101_modify_linear_tsda_spring_mass | expanded ports source_file; user: replaced 'You are training for a SimBench-style second turn. ' |
| 3621 | pychrono_simbench_reasoning_v1_3_000102_repair_linear_tsda_spring_mass | expanded ports source_file; user: replaced 'This is a focused PyChrono repair example for SimBench-style scoring. ' |
