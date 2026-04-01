# Results export → plots/tables pipeline

This folder contains a reproducible pipeline to turn optimization run logs into:
- publication-ready figures in `thesis/Charts/*.{pdf,png}`
- derived CSV summaries in `thesis/results/*.csv`

## Folder conventions

- `thesis/results/raw/`:
  - Place one JSON file per run here.
  - Filename convention (recommended): `run_<algorithm>_seed<seed>.json`

- `thesis/results/`:
  - Derived CSVs produced by the pipeline.

- `thesis/Charts/`:
  - Figures produced by the pipeline.

## Minimal dependencies

Install plotting deps (any Python 3.10+ works):

```powershell
python -m pip install -r thesis/scripts/requirements.txt
```

## Run the pipeline

```powershell
python thesis/scripts/make_paper_artifacts.py --raw thesis/results/raw --out thesis
```

This will:
- generate `Charts/fig_trapezium_geometry.pdf`
- generate feasibility / manufacturability / trade-off / validation plots if the required data exists in the raw logs
- write CSV summaries under `results/`

By default, benchmarking figures (convergence + final-objective boxplot) are disabled. Enable them with `--include-benchmarking`.

## Raw JSON schema (v1)

Each run JSON should look like:

```json
{
  "schema_version": "v1",
  "meta": {
    "algorithm": "GA",
    "seed": 1,
    "population": 50,
    "g_max": 200,
    "k_validate": 20,
    "q_validate": 0.10,
    "wall_time_s": 123.4
  },
  "history": {
    "iteration": [0, 1, 2],
    "best_objective": [1.2, 1.0, 0.9],
    "feasible_rate": [0.10, 0.25, 0.40]
  },
  "final": {
    "best_objective": 0.9,
    "stiffness_loss_pct": 4.7,
    "manufacturability": {
      "max_curvature_mm_inv": 0.012,
      "min_tape_length_mm": 120.0,
      "overlap_frac": 0.01,
      "gap_frac": 0.00,
      "coverage_frac": 1.00
    }
  },
  "validation": {
    "clt_pred": [0.95, 0.90],
    "fea_value": [0.98, 0.92]
  }
}
```

Notes:
- If `validation` is missing, the pipeline will skip CLT-vs-FEA metrics/plot.
- If `feasible_rate` is missing, feasibility plots/tables are skipped.

## Adapters

If your current optimizer writes a different format, add a small adapter that converts your logs to schema v1 and drops them into `thesis/results/raw/`.
