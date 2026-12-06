# Inclusive Evacuation Shelter Allocation System (IESAS)

**DS 170 — Introduction to Artificial Intelligence**  
**Final project | IEBS-12 v3.0.0 — Localized Magdum evacuation benchmark**

IESAS is a Python decision-support prototype that combines a custom forward-chaining expert system and heuristic branch-and-bound to allocate indivisible households to compatible shelters. The objective is lexicographic: maximize the accommodated population, then minimize person-weighted travel distance among maximum-coverage allocations. A nearest-eligible-first (NEF) greedy baseline and complete standard brute-force search provide independent comparison methods. The three solvers share inputs, not solutions or warm starts.

## Repository contents

| File | Purpose |
| --- | --- |
| `DS170_IESAS_Final_Project.ipynb` | Single master notebook, with saved Colab outputs; all implementation, tests, experiments and figures |
| `IEBS-12_v3.json` | Frozen 12-scenario benchmark |
| `expected_conditions_v3.json` | Verification fixtures only; not solver inputs |
| `registration_orders.json` | Canonical order and 20 seeded household permutations |
| `requirements.txt` | Compatible dependency ranges for local Jupyter |
| `.gitignore` | Excludes generated runtime copies, results and environments |
| [`dataset/`](dataset/) | Data dictionary, assumptions, source registry, generator and validation records |

## Dataset and assumptions

The benchmark models 12 synthetic household groups (41 people), three hypothetical receiving sections in Barangay Magdum, Tagum City, and 12 scenarios. It is grounded in community context, not a historical reconstruction or a sample of identifiable real households. Five groups have deliberately represented specialized needs. Baseline available spaces are 22, 12 and 12. The actual facility capacities, accessibility, health support and routes were not field-verified. Distances are straight-line Haversine proxies; they are not road-network distances. The expert rules are policy-informed computational interpretations, not legal or clinical certification. See [dataset documentation](dataset/DATASET.md), [data dictionary](dataset/data_dictionary.md) and [source registry](dataset/source_registry.csv).

## Run in Google Colab (recommended)

1. Download the repository contents using **Code → Download ZIP** on GitHub, and extract the ZIP. Alternatively, download the notebook and the three JSON files individually.
2. Open [Google Colab](https://colab.research.google.com/). Choose **File → Upload notebook** and select `DS170_IESAS_Final_Project.ipynb` from the extracted folder. Use a Python CPU runtime (GPU not required).
3. Choose **Runtime → Run all**. In Section 4, when prompted, select all three JSON files from the extracted folder: `IEBS-12_v3.json`, `expected_conditions_v3.json`, `registration_orders.json`. If using a previous runtime, ensure its data copies are the correct v3 files. The notebook verifies all three SHA-256 hashes before continuing.
4. Let all nonempty code cells finish. The exhaustive search intentionally examines 16,777,216 complete assignment vectors per case, with **no time or candidate limit**. Do not interrupt or substitute the earlier v2 input files. Main branch-and-bound runs to completion as well; limits apply only to the supplementary memoization ablation.
5. Section 24 exports `/content/IESAS_v3/IESAS_v3_Final_Evaluation_Results.zip`. Open the Files sidebar, expand `IESAS_v3`, and download that archive. Alternatively, set `DOWNLOAD_RESULTS = True` in the export cell and rerun that cell after the full execution. Save/download the executed notebook as evidence.

Opening the notebook directly from the GitHub tab in Colab is also possible, but the three JSON inputs must still be supplied to the runtime. Viewing saved notebook outputs on GitHub alone is not a fresh reproduction.

## Run locally (optional)

The supplied notebook's saved execution reports Python 3.13.18 on Linux x86_64. Use Python 3.13 where possible. Only Matplotlib is a third-party runtime analysis dependency; the algorithms and data processing use the standard library. Colab's upload/download helper is optional. The dependency ranges below are not an exact lock of the Colab environment.

On Windows PowerShell, open the extracted repository folder (or clone it with Git), then run:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m notebook
```

On macOS/Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m notebook
```

Open `DS170_IESAS_Final_Project.ipynb` from the repository root and run all cells. The setup copies the root JSON files into the local `data/` directory and creates `results/`. The final ZIP is written to the repository root. Run from the repository root; the local notebook uses the current working directory for input and output paths.

## Reproduce the evaluation

The default configuration uses seed `1702026`, five greedy repetitions (median runtime), and memoization capacity 100,000. Do not use the verification fixtures or the brute-force optimum to initialize branch-and-bound. The notebook executes:

- 12 main scenarios × 3 independent solvers (36 validated results); exhaustive brute force and main B&B run without stopping limits.
- 432 compatibility decisions and trace replays; 17,520 truth-table and gate checks, 200 exact small-instance search comparisons.
- 84 registration-order evaluations: canonical plus 20 frozen permutations for each of two scenarios, using greedy and B&B; brute force is the exact comparison reference, not rerun for every permutation.
- Six memoization ablations (three cases, memo on/off; 25,000-node cap and 10-second safety limit) and three derived demonstrations, including a changed raw shelter fact.
- Disaggregated inclusion, shelter utilization, unassigned-household diagnostics, exact objective gaps, search effort and runtime comparisons. The export contains 22 data/metadata files and 14 figures.

### Expected checks and reference results

| Measure | Expected result with frozen inputs |
| --- | ---: |
| Brute-force complete vectors per scenario | 16,777,216 |
| Total complete vectors | 201,326,592 |
| B&B exact lexicographic matches | 12/12 |
| Valid main allocations | 36/36 |
| Greedy accommodated person-scenarios | 374/492 (76.02%) |
| B&B and brute-force accommodated person-scenarios | 407/492 (82.72%) |
| B&B vs greedy lexicographic outcomes | 11 better, 1 equal |
| Specialized-needs coverage, greedy → B&B | 56.37% → 68.63% |

These are benchmark outcomes, not counts of distinct people across the scenarios. Need categories overlap. Two assignments can have identical optimal objectives without being the same household mapping. Equity is assessed, not explicitly optimized. In the saved Colab execution included in this repository, total reported brute-force solver time was 182.872 seconds and B&B time was 32.425 milliseconds (approximately 5,640× ratio). These are **observed solver-only** measurements from that run; do not expect identical runtime on another machine. Inference is measured separately. Use the new run's `run_metadata.json` and result tables to report timing.

## Optional: regenerate the dataset

The generator is separate from the master notebook. To reproduce the synthetic inputs without overwriting the frozen copies, run:

```bash
python dataset/generate_dataset_v3.py regenerated_data
```

Compare the three generated JSON hashes with [`dataset/SHA256SUMS.txt`](dataset/SHA256SUMS.txt). The final evaluation normally uses the committed root JSON files directly. The generator does not execute the allocation solvers.

## Limitations

IESAS is a classroom prototype, not an operational evacuation plan. Its community-grounded data are synthetic, the cohort is small to enable complete exhaustive comparison, and rules have been checked against the modeled contract rather than externally validated by disaster-response professionals. The objectives do not directly prioritize equity. Runtime depends on hardware, workload and software environment. See Sections 2, 3, 12 and 23 of the notebook and the dataset documentation for further details.
