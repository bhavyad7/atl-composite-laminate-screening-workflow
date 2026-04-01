# Workflow Overview

## 1. Define Candidate Laminates

Use discrete ply-angle stacks (for example quasi-isotropic, cross-ply, and angle-ply variants) in:

- `code/clt_screening/stackup_configs.py`

## 2. Fast Screening with CLT

Run CLT-based evaluation to compute laminate stiffness behavior:

- `code/clt_screening/Analysis2.py`
- `code/clt_screening/Analysis2_CLT_Only.py`

Outputs include ABD-related stiffness properties and comparative metrics for different stackups.

## 3. Visualization and Comparison

Generate stackup and parameter-comparison figures:

- `code/clt_screening/visualization.py`

## 4. Optional MAPDL-Based Optimization

For higher-fidelity solver-driven studies:

- `code/mapdl_optimization/Automate.py`

This workflow evaluates objective trends and constraints over optimization iterations.

## 5. Export and Rebuild Paper Artifacts

Regenerate charts/tables directly from raw JSON run logs:

```powershell
python papers/thesis/scripts/make_paper_artifacts.py --raw papers/thesis/results/raw --out papers/thesis --include-benchmarking
```

## 6. Reporting

Use the curated output artifacts in:

- `papers/thesis/`
- `presentations/`

for manuscript and presentation generation.
