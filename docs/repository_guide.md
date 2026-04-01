# Repository Guide

This document explains how the original research workspace was curated into this GitHub-ready package.

## Curation Principles

- Keep canonical code, thesis artifacts, and presentation material together.
- Separate actively used workflows from legacy troubleshooting history.
- Preserve reproducibility logs (CSV/JSON) and chart outputs.
- Avoid transient solver/runtime files that are large and not source-of-truth.

## Canonical Starting Points

- CLT workflow: `code/clt_screening/Analysis2.py`
- CLT-only + failure checks: `code/clt_screening/Analysis2_CLT_Only.py`
- MAPDL optimization workflow: `code/mapdl_optimization/Automate.py`
- Thesis source: `papers/thesis/thesis.tex`
- Artifact regeneration: `papers/thesis/scripts/make_paper_artifacts.py`

## Data of Record

- Raw optimization log: `papers/thesis/results/raw/run_Nelder-Mead_seed42.json`
- Per-evaluation trace: `papers/thesis/results/optimization_results_Nelder-Mead_seed42.csv`
- Final metric summary: `papers/thesis/results/final_metrics.csv`

## Legacy Section

The folder `legacy/workbench_debug` contains archived scripts and writeups from troubleshooting stages (for example Workbench plies-collection fixes). These are preserved for transparency but are not the default execution path.
