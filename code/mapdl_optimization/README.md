# MAPDL Optimization Module

This folder contains the solver-driven optimization workflow.

## Key Files

- `Automate.py`: Composite ply-angle optimization script using PyACP/PyMAPDL
- `file.cdb`: Input CDB model used by the optimization script

## Execution Notes

- Requires a working ANSYS installation with Python APIs.
- `Automate.py` is configured to read `file.cdb` from this folder.
- If needed, adjust environment setup (for example `AWP_ROOT252`) for your local installation.

## Typical Run

```powershell
python Automate.py
```

## Outputs

The script can generate optimization traces and visualization plots (objective, strain/displacement, and ply orientations), depending on configuration flags inside `Automate.py`.
