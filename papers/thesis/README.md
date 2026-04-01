# Thesis Package

This folder contains the manuscript source and reproducible artifacts used in the thesis workflow.

## Contents

- `thesis.tex`: Main LaTeX manuscript source
- `references.bib`: Bibliography database
- `Draft Thesis.md`: Draft narrative notes
- `Introduction Synopsis.txt`: Introductory concept summary
- `scripts/`: Reproducible artifact-generation scripts
- `results/`: CSV summaries and raw optimization logs
- `charts/`: Generated chart images used in reporting
- `figures/`: Additional figure outputs

## Rebuild Artifacts

From repository root:

```powershell
python papers/thesis/scripts/make_paper_artifacts.py --raw papers/thesis/results/raw --out papers/thesis --include-benchmarking
```

## Script Dependencies

```powershell
pip install -r papers/thesis/scripts/requirements.txt
```
