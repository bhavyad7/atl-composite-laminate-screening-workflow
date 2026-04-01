# CLT Screening Module

This folder contains the main Classical Laminate Theory (CLT)-based screening implementation.

## Key Files

- `Analysis2.py`: Main composite laminate analysis workflow (CLT + optional Ansys hooks)
- `Analysis2_CLT_Only.py`: CLT-focused run path and failure-check routines
- `stackup_configs.py`: Candidate stackup definitions and material presets
- `visualization.py`: Stackup visualization and comparison plots

## Existing Example Outputs

- `laminate_comparison.csv`
- `stackup_comparison.png`
- `stackup_visualization.png`

## Run

```powershell
python Analysis2.py
python Analysis2_CLT_Only.py
python visualization.py
```

## Notes

- `Analysis2.py` tries to import PyMAPDL/PyACP, but can still run partial CLT functionality if those APIs are unavailable.
- Ensure Gmsh is installed and available in Python (`pip install gmsh`).
