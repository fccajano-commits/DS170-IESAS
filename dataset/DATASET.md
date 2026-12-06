# IEBS-12 v3.0.0 — Localized Magdum evacuation benchmark

## Scope and runtime inputs
This revision responds to the professor's requirement for fully completed standard brute-force enumeration. Twelve household groups (41 people) and three shelter records are retained in every one of the twelve scenarios. These are synthetic localized arrivals, not the entire barangay, a historical sample, or an exact reconstruction of February 2024. The earlier 95-family/327-person report is background, not the modeled demand. Average group size 41/12 = 3.42, close to the historical aggregate 327/95 = 3.44. All five specialized household profiles are deliberately represented to exercise the rule contract, not to estimate prevalence.

Runtime inputs: `IEBS-12_v3.json`, `expected_conditions_v3.json`, `registration_orders.json`. The fixture file is for verification only; it contains no optimal allocations or exact objective labels. Do not use it to guide search. All other files are optional documentation and reproducibility materials. The final v3 master notebook in the repository root accepts these frozen files. The older v2 notebook is incompatible. The registration file retains its earlier filename but contains twelve-household permutations.

## Master design
- Household-size counts for sizes 1–6: 1, 2, 4, 2, 2, 1. Seven groups (24 people) have no declared special requirement; five (17 people) have one or more. One each of M (4), A (3), P (3), MA (5), MAP (2). M = step-free access, A = accessible sanitation, P = medical power. Overlapping requirement totals: mobility 11, sanitation 10, medical 5, multiple 7 persons in those households, not counts of disabled individuals.
- Four synthetic origin zones retain v2 coordinates, with household counts 4/3/2/3. Haversine integer meters; IEBS-08 rounds to 100 m. Not a road network, real addresses or verified evacuation routes.
- S001/S002/S003 are the same facility identities as v2. Model only designated small receiving sections: assumed areas 105/63/56 m² divided by the inherited 3.5 m²/person planning reference yield 30/18/16 total places. Assumed prior occupancy 8/6/4 leaves 22/12/12, total 46. These are not measured areas or facility capacities; S002 and S003 receiving use remains hypothetical, gym point remains a hall proxy. All operational capability flags are scenario assumptions, not real defects or certification. Baseline S001 supports M/A, S002 M/A/P, S003 M only. No new field audit or external source verification was performed for v3; source registry inherited from v2.

## Scenario design, fixed before running allocation algorithms
| Case | Change from baseline | Intended condition |
|---|---|---|
| 01 | None | Full population feasible; manually checked feasibility witness, not stored as reference answer |
| 02 | Remaining capacity 14/8/7 | General shortage (29 < 41) |
| 03 | Capacity 24/7/12; S001/S003 entrances unavailable | All mobility-dependent groups confined to S002; demand 11 > 7; total 43 > 41; medical-only demand adds 3 |
| 04 | Capacity 22/8/12; S001 toilet unavailable; S003 entrance unavailable but toilet available | Mobility-only and sanitation-only alternatives exist; MA, MAP, P households (10 people) all compete for S002's eight spaces; each individually fits |
| 05 | S001 closed | Only 24 available spaces |
| 06 | Z01–S001 blocked | Four affected household links |
| 07 | Remaining capacity 4/5/5 | Late-arrival severe congestion; exactly one group, H008 (six persons), cannot individually fit in any eligible shelter |
| 08 | Round distances to 100 m | Two households have equal fitting eligible distances; none in baseline |
| 09 | Reorder with seed 17009 | Same data and capacities as normal case, different list order |
| 10 | S002 standby power false | Two medical-requiring groups (five persons) no eligible destination |
| 11 | S001 toilet and S002 equipment compatibility unknown | Four unverified pairings; preserve unknown vs false |
| 12 | Capacity 15/9/7; S001 entrance false; S002 medical compatibility unknown; S003 toilet unknown; Z04–S002 blocked | Compound shortage, three blocked links and three unverified pairings |

`scenario_validation_summary.csv` contains structural upper bounds, not calculated optima. A bound may be unattainable because groups cannot split. `registration_orders.json` retains twenty distinct noncanonical complete permutations (seeds 17009–17028). Case 09 matches the first permutation. No solver was executed to choose or tune the data.

## Validation and reproduction
From the repository root, run `python dataset/generate_dataset_v3.py regenerated_data` (standard library only). It generates the three inputs, master CSVs, configuration, source registry and structural diagnostics. The generator uses fixed profiles rather than random household generation; seed is retained as metadata, and registration orders are seeded. `SHA256SUMS.txt` freezes the three runtime inputs. See `validation_report.json` for checks actually performed. The validation report records dataset-development checks before any allocation experiments. The final notebook independently evaluates the frozen inputs. Complete brute force visits 4^12 = 16,777,216 vectors per main scenario, 201,326,592 across twelve. See the root README for running the final notebook.
