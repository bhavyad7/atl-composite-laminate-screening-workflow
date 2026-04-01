# Quick Workbench Import Guide

## 🚀 Fast Track: Import CDB and Run Stress Analysis

### Prerequisites
✅ Run `python Analysis.py` first to generate `composite_plate_mesh.cdb`  
✅ Ansys Workbench 2024 R2 or later installed  
✅ Valid Ansys license  

---

## Step-by-Step Visual Guide

### 1️⃣ Add External Model System
```
Toolbox → Component Systems → External Model System
→ Drag to Project Schematic
```

### 2️⃣ Import CDB File
```
Right-click "Setup" cell → Browse...
→ Navigate to folder with composite_plate_mesh.cdb
→ Select file → Open
→ Cell turns GREEN ✅
```

### 3️⃣ Add Static Structural
```
Toolbox → Analysis Systems → Static Structural
→ Drag to Project Schematic
```

### 4️⃣ Connect Model Cells
```
External Model System "Model" cell
→ Click small square on right side of cell
→ Drag line to "Model" cell of Static Structural
→ Drop to connect
→ Connection line appears 🔗
```

**IMPORTANT**: Connect "Model" to "Model", NOT "Setup" to "Model"!

### 5️⃣ Open Mechanical
```
Static Structural → Double-click "Solution" cell
→ Mechanical window opens
→ Your 50mm × 50mm composite plate appears with mesh
```

### 6️⃣ Add Stress Result
```
In Solution tree (left panel):
→ Right-click "Solution" branch
→ Insert → Stress → Equivalent (von-Mises)
→ "Equivalent Stress" appears in tree
```

### 7️⃣ Solve
```
Toolbar → Click "Solve" button (⚡ green lightning bolt)
→ Wait for solution to complete
→ Equivalent Stress updates with results
```

### 8️⃣ View Results
```
Click "Equivalent Stress" in tree
→ Stress contour plot appears in viewport
→ Color scale shows stress distribution (MPa)
→ Maximum stress value shown in Details panel
```

---

## Expected Results

### Boundary Conditions (Pre-Applied)
- **Left edge (X=0)**: Fixed in all directions
- **Right edge (X=50mm)**: 0.05mm displacement in X

### Loads (Pre-Applied)
- **Displacement**: 0.05mm tension (right edge)
- **Pressure**: 1 MPa (top surface)

### Typical Stress Values
- **Max von-Mises stress**: ~50-200 MPa (depends on layup)
- **Location**: Near fixed edge or high strain regions
- **Units**: MPa (megapascals)

---

## Verifying Your Setup

### ✅ Check External Model Import
1. Right-click External Model "Model" cell → Edit
2. Should see 50mm × 50mm plate geometry
3. Mesh should be visible (quad elements)
4. Status should show "Up to date"

### ✅ Check Static Structural Connection
1. Static Structural "Model" cell should be connected (line from External Model)
2. Cell should be GREEN after connection
3. No warning/error icons

### ✅ Check Boundary Conditions
1. In Mechanical, expand "Model" tree
2. Should see:
   - External Model (with mesh)
   - Solution branch
3. Boundary conditions and loads are embedded in CDB file

### ✅ Check Solution
1. After solving, "Equivalent Stress" should have values
2. Contour plot should show color gradients (not all one color)
3. Maximum stress should be reasonable (not zero, not infinite)

---

## Troubleshooting

### ❌ CDB File Not Found
**Problem**: Workbench can't find the file  
**Solution**: 
- Run `python Analysis.py` first to create the file
- Check file path is correct
- Copy CDB file to a simple path (no spaces)

### ❌ Import Fails
**Problem**: "Unable to import external model"  
**Solution**:
- Ensure Ansys 2024 R2 or later
- Try: File → Import → External Model → MAPDL Input File
- Regenerate CDB file with latest PyAnsys version

### ❌ Connection Won't Work
**Problem**: Can't connect Model cells  
**Solution**:
- Make sure both systems are in same Project Schematic
- Connect "Model" to "Model" (not Setup to Model)
- Try deleting Static Structural and re-adding

### ❌ Mesh Not Visible
**Problem**: No mesh appears in Mechanical  
**Solution**:
- Right-click External Model in tree → Generate
- Check External Model cell is GREEN before connecting
- Verify CDB file has mesh data (check file size > 10KB)

### ❌ All Stress Values Are Zero
**Problem**: Solution completes but stress = 0  
**Solution**:
- Check boundary conditions are applied
- Verify loads are present
- Right-click Setup in Static Structural → Update
- Regenerate CDB file with updated script

### ❌ "Excessive Distortion" Error
**Problem**: Solution fails with distortion warning  
**Solution**:
- Displacement (0.05mm) is very small - this shouldn't happen
- Check units in Workbench (should be mm, MPa)
- Try linear analysis (not nonlinear)

---

## Advanced Options

### View Boundary Conditions
In Mechanical:
- External Model should embed BC automatically
- If needed, right-click Model → Insert → Fixed Support
- Select left edge nodes manually

### View Loads
- Loads are embedded in CDB file
- Should apply automatically
- If needed: Insert → Displacement → Select right edge

### Add More Results
Right-click Solution → Insert → Stress:
- **Normal Stress**: X, Y, Z components
- **Shear Stress**: XY, YZ, XZ components
- **Principal Stress**: Maximum, Middle, Minimum
- **Safety Factor**: Based on material strength

### Export Results
Right-click stress result → Export:
- Image file (PNG, JPEG)
- Animation (AVI, WMV)
- Data table (CSV, TXT)

### Parametric Study
- Add "Parameter Set" to Project Schematic
- Vary ply angles, thickness, loads
- Run multiple scenarios automatically

---

## Next Steps

### ✅ Basic Stress Analysis (You Are Here!)
- Import CDB
- View von-Mises stress

### 🎯 Intermediate Analysis
- Add strain results
- View ply-by-ply stresses
- Export stress contours

### 🚀 Advanced Analysis
- Progressive failure analysis
- Thermal/moisture effects
- Optimization of ply angles
- Sublaminate modeling

---

## Quick Command Reference

### Keyboard Shortcuts in Mechanical
- **F5**: Refresh/Update
- **Ctrl + S**: Save project
- **Ctrl + Shift + S**: Solve
- **Ctrl + H**: Fit all in window
- **Ctrl + Mouse**: Rotate view
- **Shift + Mouse**: Pan view
- **Scroll**: Zoom

### Useful Right-Click Options
- **Generate**: Update mesh/model
- **Update**: Refresh results
- **Rename**: Change object name
- **Duplicate**: Copy result probe
- **Clear Generated Data**: Reset solution

---

**Created**: 2025-10-28  
**For**: Composite Laminate Analysis with PyAnsys MAPDL  
**CDB File**: composite_plate_mesh.cdb (50mm × 50mm, 8-layer composite)
