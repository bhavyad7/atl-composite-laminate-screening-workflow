# Automated Tape Laying (ATL) Composite Laminate Research Package

This repository is a cleaned, GitHub-ready curation of my ATL laminate research work. It combines:

- CLT-based laminate screening scripts
- PyMAPDL/PyACP optimization and solver workflows
- Reproducible thesis artifacts (LaTeX source, scripts, CSV/JSON outputs, charts)
- Presentation material for reporting and defense
- Legacy debugging notes kept in a separate archive section

## Project Scope

The work focuses on rapid early-stage screening of composite laminate stacking sequences for Automated Tape Laying (ATL), with optional high-fidelity checks in ANSYS MAPDL.

Core benchmark context:

- Trapezoidal panel geometry
- 8-ply symmetric baseline layup
- CLT stiffness screening for fast candidate ranking
- Optional MAPDL optimization trace and validation artifacts

## Repository Structure

```text
atl-composite-laminate-screening-workflow/
├── code/
│   ├── clt_screening/           # Main CLT and visualization scripts
│   ├── mapdl_optimization/      # MAPDL optimization workflow + input CDB
│   └── pyansys_examples/        # PyACP/PyMAPDL/PyMechanical example workflows
├── data/
│   └── results/                 # Convenient mirror of CSV/JSON result artifacts
├── docs/                        # Curated repository and workflow documentation
├── papers/
│   └── thesis/                  # Thesis source, scripts, results, figures, and archive drafts
├── presentations/               # Final presentation outputs (HTML/PDF)
└── legacy/
    └── workbench_debug/         # Archived troubleshooting/fix history
```

## Quick Start

### 1. Install dependencies

```powershell
pip install -r requirements.txt
```

### 2. Run CLT screening workflow

```powershell
cd code/clt_screening
python Analysis2.py
python Analysis2_CLT_Only.py
python visualization.py
```

### 3. Regenerate paper artifacts from raw run logs

```powershell
python papers/thesis/scripts/make_paper_artifacts.py --raw papers/thesis/results/raw --out papers/thesis --include-benchmarking
```

## Main Results Snapshot

From `papers/thesis/results/final_metrics.csv` and related logs:

- Algorithm: Nelder-Mead
- Seed: 42
- Best objective: 0.1775962708
- Logged evaluations: 201 (0 to 200)

## Expanded Thesis Context

To retain complete research traceability, this package also includes:

- Compiled thesis PDF (`papers/thesis/thesis.pdf`)
- Historical thesis drafts and patch notes (`papers/thesis/archive/`)
- Cited-source index CSV (`papers/thesis/Research Paper Sources - cited.csv`)

## What Was Intentionally Excluded

To keep this repository pushable and readable, this package avoids transient/generated clutter such as:

- Local virtual environments (`.venv`)
- Ansys cache/project-runtime folders (`*_files`, temp/session folders)
- Duplicate iterative backup folders outside this curated package

## Notes for ANSYS Workflows

- Scripts in `code/mapdl_optimization` and `code/pyansys_examples` require a local ANSYS installation and licensed products.
- Environment variables (for example `AWP_ROOT252`) may need adaptation on your machine.
- MAPDL input CDB files are included where required.

## Legacy Archive

`legacy/workbench_debug` preserves earlier debugging and troubleshooting work (including Workbench plies-collection fixes) for traceability. It is not the recommended starting point for new users.

## Third-Party Material

Some workflow scripts are adapted from ANSYS example code and retain their original copyright/license headers. See `THIRD_PARTY_NOTICES.md`.
