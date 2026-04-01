# Composite Laminate Analysis System - Complete Guide

**Version 2.0** | Comprehensive Documentation for 8-Layer Composite Analysis

---

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [Installation](#installation)
3. [Features Overview](#features-overview)
4. [System Architecture](#system-architecture)
5. [Complete Code Explanation](#complete-code-explanation)
6. [Configuration Guide](#configuration-guide)
7. [Usage Examples](#usage-examples)
8. [Theory Background](#theory-background)
9. [Advanced Features](#advanced-features)
10. [Troubleshooting](#troubleshooting)

---

## 🚀 Quick Start

### Fastest Way to Get Started

```powershell
# 1. Run the main analysis
python "Analysis2.py"
```

This will:
- ✅ Create 8-layer symmetric stackup: [0/30/45/90/90/45/30/0]
- ✅ Calculate CLT properties (Ex = 48.45 GPa, Ey = 44.63 GPa)
- ✅ Generate mesh with 511 nodes and 1024 elements
- ✅ Perform stress analysis (if Ansys available)

### Your First Custom Stackup

Edit line 360 in `Analysis2.py`:

```python
# Change from default to quasi-isotropic
stackup_angles = [0, 45, -45, 90, 90, -45, 45, 0]
```

### Visualize Results

```powershell
python visualization.py
```

Creates:
- `stackup_visualization.png` - Visual diagram
- `stackup_comparison.png` - Property comparison
- `laminate_comparison.csv` - Numerical results

---

## 📦 Installation

### Required Packages

```powershell
pip install numpy gmsh matplotlib scipy
```

### Optional (for FEM Analysis)

```powershell
pip install ansys-mapdl-core ansys-acp-core
```

Or install all at once:

```powershell
pip install -r requirements.txt
```

### Verify Installation

```powershell
python -c "import gmsh; print(f'Gmsh version: {gmsh.__version__}')"
```

---

## ✨ Features Overview

### What You Have

✅ **8-Layer Composite Stackup** - Configurable ply angles from -75° to 90°
✅ **Classical Laminate Theory (CLT)** - ABD matrix calculations
✅ **Gmsh Integration** - Automatic geometry and mesh generation
✅ **PyAnsys MAPDL** - Automated FEM analysis with SHELL181 elements
✅ **Stress Analysis** - Von Mises and layer-wise stress calculations
✅ **10 Preset Configurations** - Ready-to-use stackup patterns
✅ **Material Library** - Carbon/Epoxy, Glass/Epoxy presets
✅ **Visualization Tools** - Compare and visualize laminates

### Available Angles

Choose from: **-75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75, 90 degrees**

---

## 🏗️ System Architecture

### Complete Data Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER INPUT                                  │
│  • 8 Ply Angles: [0, 30, 45, 90, 90, 45, 30, 0]              │
│  • Ply Thickness: 0.125 mm each                               │
│  • Material: Carbon/Epoxy                                      │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│           CLASS 1: CompositeLaminate                            │
│  • Stores stackup configuration                                │
│  • Calculates total thickness = 1.0 mm                         │
│  • Computes z-coordinates for each ply interface               │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│           CLASS 2: MaterialProperties                           │
│  • E1 = 141 GPa (fiber direction)                             │
│  • E2 = 9.8 GPa (transverse)                                   │
│  • G12 = 6.0 GPa (shear)                                       │
│  • Strength limits (Xt, Xc, Yt, Yc, S)                        │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│        CLASS 3: ClassicalLaminateTheory (CLT)                   │
│  Calculate ABD Matrix:                                         │
│  ┌───────┬───────┐                                             │
│  │   A   │   B   │  A = Extensional stiffness [N/mm]         │
│  │ (3×3) │ (3×3) │  B = Coupling stiffness [N]               │
│  ├───────┼───────┤  D = Bending stiffness [N·mm]             │
│  │   B   │   D   │                                             │
│  │ (3×3) │ (3×3) │  For symmetric: B ≈ 0                     │
│  └───────┴───────┘                                             │
│  Equivalent Properties:                                        │
│    • Ex  = 48.45 GPa   (stiffness in x)                       │
│    • Ey  = 44.63 GPa   (stiffness in y)                       │
│    • Gxy = 22.87 GPa   (shear stiffness)                      │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│        CLASS 4: GmshGeometryGenerator                           │
│  Create Geometry:                                              │
│    • 100 mm × 100 mm rectangular plate                         │
│    • OR plate with central hole (optional)                     │
│  Generate Mesh:                                                │
│    • Element size = 5 mm                                       │
│    • Output: 511 nodes, 1024 elements                          │
│  Save: composite_plate_mesh.msh                                │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│        CLASS 5: PyAnsysAnalysis (Optional)                      │
│  STEP 1: Setup MAPDL                                           │
│  STEP 2: Define Material                                       │
│  STEP 3: Create SHELL181 Model (8 layers)                     │
│  STEP 4: Apply Boundary Conditions                             │
│  STEP 5: Solve FEM Equations                                   │
│  STEP 6: Post-process (Von Mises, layer stresses)             │
└─────────────────────────────────────────────────────────────────┘
```

### Big Picture Workflow

```
1. Define Laminate → 2. Calculate CLT → 3. Generate Mesh → 4. FEM Analysis → 5. Results
      (8 layers)        (ABD matrices)      (Gmsh)         (Ansys MAPDL)    (Stresses)
```

---

## 📄 Complete Code Explanation

### File Structure

```
2/
├── Analysis2.py              # Main analysis engine (668 lines)
├── Analysis2_CLT_Only.py     # CLT-only version (no MAPDL)
├── stackup_configs.py        # Pre-configured laminate stackups
├── visualization.py          # Plotting and comparison tools
├── composite_plate_mesh.msh  # Generated mesh (output)
├── laminate_comparison.csv   # Generated results (output)
└── COMPLETE_GUIDE.md        # This file
```

---

### Class 1: CompositeLaminate

**Purpose:** Represents the physical laminate structure

```python
class CompositeLaminate:
    def __init__(self, angles, thickness_per_ply=0.125):
        self.angles = np.array(angles)
        self.n_plies = len(angles)
        self.thickness_per_ply = thickness_per_ply
        self.total_thickness = self.n_plies * thickness_per_ply
```

**What it does:**
- Stores ply angles (e.g., [0, 30, 45, 90, 90, 45, 30, 0])
- Each ply thickness = 0.125 mm (default)
- Total thickness = 8 plies × 0.125 = 1.0 mm
- Calculates z-coordinates of each ply interface

**Key Methods:**
- `get_stackup_string()`: Returns notation like "[0/30/45/90]s"
- `calculate_z_coordinates()`: Gets vertical position of each layer

**Example:**
```python
laminate = CompositeLaminate([0, 45, -45, 90, 90, -45, 45, 0])
print(laminate.get_stackup_string())  # [0/45/-45/90]s
print(f"Total thickness: {laminate.total_thickness} mm")  # 1.0 mm
```

---

### Class 2: MaterialProperties

**Purpose:** Stores material constants for Carbon/Epoxy composite

```python
class MaterialProperties:
    def __init__(self):
        self.E1 = 141.0      # Longitudinal modulus (GPa)
        self.E2 = 9.8        # Transverse modulus (GPa)
        self.G12 = 6.0       # Shear modulus (GPa)
        self.nu12 = 0.3      # Poisson's ratio
```

**What it stores:**

1. **Elastic Properties:**
   - E1 = 141 GPa (along fibers - VERY STIFF)
   - E2 = 9.8 GPa (across fibers - much weaker)
   - G12 = 6.0 GPa (shear stiffness)
   - ν12 = 0.3 (Poisson's ratio)

2. **Strength Properties:**
   - Xt = 2280 MPa (tension strength along fibers)
   - Xc = 1440 MPa (compression strength along fibers)
   - Yt = 57 MPa (tension strength across fibers - WEAK!)
   - Yc = 228 MPa (compression across fibers)
   - S = 76 MPa (shear strength)

3. **Physical Properties:**
   - ρ = 1600 kg/m³ (density)

**Key Methods:**
- `get_Q_matrix()`: Calculates the Q matrix (2D stiffness matrix)
- `get_Qbar_matrix(theta)`: Transforms Q to angle θ

**Why this matters:**
Fibers are 14× stiffer than matrix (E1/E2 = 14.4). This anisotropy is why ply angle matters so much!

---

### Class 3: ClassicalLaminateTheory

**Purpose:** Performs CLT calculations - the theoretical heart of composite analysis

**The ABD Matrix - The Core of CLT:**

```
┌─────┬─────┐
│  A  │  B  │  6×6 matrix
├─────┼─────┤
│  B  │  D  │
└─────┴─────┘
```

Where:
- **A (3×3)**: Extensional stiffness - resistance to stretching [N/mm]
- **B (3×3)**: Coupling stiffness - connects bending and stretching [N]
  - B ≈ 0 for symmetric laminates (GOOD!)
  - B ≠ 0 causes twisting when you stretch (BAD!)
- **D (3×3)**: Bending stiffness - resistance to bending [N·mm]

**How ABD is Calculated:**

```python
def calculate_ABD_matrix(self):
    for each ply k:
        1. Get Qbar at ply angle θ
        2. Get ply thickness h and position z
        3. Accumulate:
           A += Qbar × h                    (extensional)
           B += Qbar × h × z_mid           (coupling)
           D += Qbar × (h³/12 + h×z²)      (bending)
```

**Example Output:**
```
A Matrix (Extensional Stiffness):
[[69.49  17.60  38.04]
 [17.60  52.99  23.55]
 [19.02  11.78  35.28]]

B Matrix: ≈ 0 (symmetric!)

Ex = 48.45 GPa  (effective stiffness in x)
Ey = 44.63 GPa  (effective stiffness in y)
Gxy = 22.87 GPa (shear stiffness)
```

---

### Class 4: GmshGeometryGenerator

**Purpose:** Creates geometry and generates finite element mesh using Gmsh

**Two Geometry Options:**

1. **Rectangular Plate:**
   ```python
   create_rectangular_plate(mesh_size=5.0)
   ```
   - Creates 100mm × 100mm rectangle
   - Mesh size = 5mm (element characteristic length)
   - Result: ~511 nodes, ~1024 triangular elements

2. **Plate with Hole:**
   ```python
   create_plate_with_hole(hole_radius=10.0, mesh_size=3.0)
   ```
   - Creates plate with circular hole at center
   - Useful for stress concentration studies
   - Finer mesh near hole

**Output:** `composite_plate_mesh.msh` (can be imported into Ansys, Abaqus, etc.)

---

### Class 5: PyAnsysAnalysis

**Purpose:** Runs finite element stress analysis using Ansys MAPDL

**The FEM Analysis Pipeline:**

1. **Setup MAPDL** - Launch Ansys solver
2. **Define Material** - Set material properties
3. **Create Shell Model** - SHELL181 elements with 8 composite layers
4. **Apply Boundary Conditions** - Tension or bending test
5. **Solve** - Compute displacements and stresses
6. **Post-process** - Extract Von Mises and layer stresses

**What is SHELL181?**
- 4-node quadrilateral shell element
- Can model composite layers
- Each element represents all 8 plies
- Calculates stresses in each layer

**Output Example:**
```
Max Von Mises Stress: 42.35 MPa
Layer 1 (0°) Stresses:
  σx:  38.2 MPa
  σy:  12.5 MPa
  τxy: 8.3 MPa
```

---

## ⚙️ Configuration Guide

### Stackup Definition

**Laminate Notation:**
The stackup `[0/30/45/90/90/45/30/0]` means:
- Layer 1 (bottom): 0°
- Layer 2: 30°
- Layer 3: 45°
- Layer 4: 90°
- Layer 5: 90°
- Layer 6: 45°
- Layer 7: 30°
- Layer 8 (top): 0°

Can be written as: **[0/30/45/90]s** (symmetric)

### Preset Configurations

Available in `stackup_configs.py`:

1. **QUASI_ISOTROPIC_SYM** = [0, 45, -45, 90, 90, -45, 45, 0]
   - Equal properties in all directions
   - Ex ≈ Ey ≈ 50 GPa

2. **BALANCED_SYM** = [0, 30, 45, 90, 90, 45, 30, 0]
   - Smooth angle distribution
   - Minimizes coupling

3. **CROSS_PLY** = [0, 0, 45, -45, -45, 45, 0, 0]
   - High stiffness in x-direction
   - Ex > Ey

4. **ANGLE_PLY_45** = [45, -45, 45, -45, -45, 45, -45, 45]
   - Excellent shear resistance
   - Good for torsion loads

5. **LONGITUDINAL_STIFF** = [0, 0, 0, 0, 45, 45, -45, -45]
   - Maximum stiffness in x-direction
   - Ex ≈ 80-90 GPa

6. **PROGRESSIVE** = [0, 15, 30, 45, 60, 75, 90, 90]
   - Gradual angle increase
   - Wide angle coverage

**Usage:**
```python
from stackup_configs import QUASI_ISOTROPIC_SYM
stackup_angles = QUASI_ISOTROPIC_SYM
```

### Material Modification

Edit `MaterialProperties` class (line 74):

```python
class MaterialProperties:
    def __init__(self):
        self.E1 = 172.0      # Use intermediate modulus carbon
        self.E2 = 9.1
        self.G12 = 7.0
```

Or use presets:
- **CARBON_EPOXY**: High modulus carbon (E1 = 141 GPa)
- **GLASS_EPOXY**: E-glass (E1 = 45 GPa, cheaper)
- **CARBON_EPOXY_IM**: Intermediate modulus (E1 = 172 GPa)

### Geometry Options

**Rectangular Plate** (default):
```python
geom.create_rectangular_plate(mesh_size=5.0)
```

**Plate with Hole**:
```python
use_hole = True  # Set at line 397
geom.create_plate_with_hole(hole_radius=10.0, mesh_size=3.0)
```

**Plate Dimensions:**
```python
geom = GmshGeometryGenerator(length=200.0, width=150.0)
```

### Mesh Density

| Application | Mesh Size (mm) | Elements |
|------------|---------------|----------|
| Quick analysis | 5-10 | ~200-500 |
| Standard | 2-5 | ~500-2000 |
| High accuracy | 1-2 | ~2000-10000 |
| Stress concentration | 0.5-1 | ~10000+ |

---

## 💻 Usage Examples

### Example 1: Basic Analysis

```python
# Run with default settings
python "Analysis2.py"
```

### Example 2: Custom Stackup

```python
# Edit Analysis2.py line 360
stackup_angles = [0, 15, 30, 45, 60, 75, 90, 90]

# Then run
python "Analysis2.py"
```

### Example 3: Compare Multiple Designs

```python
# Create new file: my_comparison.py
from visualization import compare_stackups
from stackup_configs import *

configs = {
    'Design A': QUASI_ISOTROPIC_SYM,
    'Design B': CROSS_PLY,
    'Design C': LONGITUDINAL_STIFF
}

results, fig = compare_stackups(configs)

# Find best design
best = max(results.items(), key=lambda x: x[1]['Ex'])
print(f"Best design: {best[0]} with Ex = {best[1]['Ex']:.2f} GPa")
```

### Example 4: Parametric Study

```python
# Test different angles for first ply
from Analysis2 import *

material = MaterialProperties()
best_Ex = 0
best_angle = 0

for angle in [-75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75, 90]:
    stackup = [angle, 30, 45, 90, 90, 45, 30, 0]
    laminate = CompositeLaminate(stackup)
    clt = ClassicalLaminateTheory(laminate, material)
    clt.calculate_ABD_matrix()
    
    Ex = 1 / (clt.abd[0, 0] * laminate.total_thickness)
    
    if Ex > best_Ex:
        best_Ex = Ex
        best_angle = angle

print(f"Optimal angle: {best_angle}° gives Ex = {best_Ex:.2f} GPa")
```

### Example 5: Plate with Hole

```python
# Set in Analysis2.py
use_hole = True  # Line 397
geom.create_plate_with_hole(hole_radius=10.0, mesh_size=2.0)
```

---

## 📚 Theory Background

### Classical Laminate Theory

CLT relates forces/moments to strains/curvatures through the ABD matrix:

```
[N]   [A  B] [ε⁰]
[M] = [B  D] [κ ]
```

### ABD Matrix Calculation

**A Matrix (Extensional):**
```
A_ij = Σ (Q̅_ij)_k × (z_k+1 - z_k)
```

**B Matrix (Coupling):**
```
B_ij = (1/2) Σ (Q̅_ij)_k × (z²_k+1 - z²_k)
```

**D Matrix (Bending):**
```
D_ij = (1/3) Σ (Q̅_ij)_k × (z³_k+1 - z³_k)
```

### Equivalent Properties

From compliance matrix `[abd] = [ABD]⁻¹`:

```python
Ex = 1 / (abd[0,0] × h)      # Longitudinal modulus
Ey = 1 / (abd[1,1] × h)      # Transverse modulus
Gxy = 1 / (abd[2,2] × h)     # Shear modulus
νxy = -abd[0,1] / abd[0,0]   # Poisson's ratio
```

### The Q Matrix (Single Ply)

```
Q = | Q11  Q12   0  |
    | Q12  Q22   0  |
    |  0    0   Q66 |

Where:
Q11 = E1/(1-ν12·ν21) ≈ 142.2 GPa
Q22 = E2/(1-ν12·ν21) ≈ 9.88 GPa
Q12 = ν12·E2/(1-ν12·ν21) ≈ 2.96 GPa
Q66 = G12 = 6.0 GPa
```

### Transformation to Angle θ

```
Q̄ = T⁻¹ · Q · T

At θ = 45°:
Q̄ = | 39.5  26.2  32.1 |
    | 26.2  39.5  32.1 |
    | 32.1  32.1  26.2 |
```

---

## 🚀 Advanced Features

### 1. Sublaminate Analysis

For thick laminates:

```python
# In create_shell_model():
self.mapdl.keyopt(1, 8, 2)  # Enable sublaminate output
```

### 2. Progressive Failure

Implement Hashin failure criterion:

```python
def hashin_fiber_tension(sx, sxy, Xt, S):
    """Hashin fiber tension failure criterion"""
    return (sx/Xt)**2 + (sxy/S)**2

# Check if > 1.0 for failure
```

### 3. Thermal Effects

Add thermal expansion:

```python
self.mapdl.mp("ALPX", 1, 0.02e-6)   # /°C
self.mapdl.mp("ALPY", 1, 22.5e-6)   # /°C
```

### 4. Import to Ansys Workbench

1. Open Ansys Workbench
2. Insert → Static Structural
3. Right-click Mesh → Import Mesh File
4. Select `composite_plate_mesh.msh`
5. Define layup in ACP
6. Apply loads and solve

### 5. Optimization

Use PyACP optimization:

```python
from ansys.acp.core import launch_acp
# See: https://acp.docs.pyansys.com/version/stable/examples/use_cases/01-optimizing-ply-angles.html
```

---

## 🔍 Decision Tree for Stackup Design

```
START: Need composite laminate
        │
        ▼
   What's the loading?
        │
        ├─── Uniaxial tension (one direction)
        │    → Use [0/0/0/0/45/45/-45/-45]
        │    → Ex maximized
        │
        ├─── Biaxial (both directions)
        │    → Use [0/90/90/0/45/45/-45/-45]
        │    → Ex ≈ Ey
        │
        ├─── Shear/torsion dominant
        │    → Use [45/-45/45/-45/-45/45/-45/45]
        │    → Gxy maximized
        │
        ├─── Unknown/general purpose
        │    → Use [0/45/-45/90]s
        │    → Quasi-isotropic
        │
        └─── Specific optimization needed
             → Run parametric study
             → Use visualization.py to compare
             
        ▼
   Run Analysis2.py
        │
        ▼
   Check Results:
   • Ex, Ey acceptable? ───NO──→ Modify angles, rerun
   • B ≈ 0 (symmetric)? ───NO──→ Make symmetric, rerun  
   • σ < allowable?     ───NO──→ Add layers or change material
        │
        │ YES to all
        ▼
   Design ACCEPTED! 🎉
```

---

## 📊 Typical Results

For Carbon/Epoxy laminates:

| Stackup Type   | Ex (GPa) | Ey (GPa) | Best For         |
| -------------- | -------- | -------- | ---------------- |
| [0/0/0/0]      | ~140     | ~10      | Uniaxial tension |
| [±45/±45]    | ~15      | ~15      | Shear            |
| [0/90/90/0]    | ~75      | ~75      | Biaxial          |
| [0/45/-45/90]s | ~50      | ~50      | Quasi-isotropic  |

---

## 🐛 Troubleshooting

### Error: "gmsh not found" or Architecture Mismatch

**Solution:**
```powershell
pip uninstall gmsh -y
pip install --upgrade gmsh
```

Ensure Python and gmsh are both 64-bit.

### Error: "MAPDL not available"

**Cause:** PyAnsys not installed or Ansys not found

**Solution:** PyAnsys is optional. CLT analysis works without it.

To install:
```powershell
pip install ansys-mapdl-core
```

### Warning: "B matrix not zero"

**Meaning:** Laminate is not symmetric → may warp during curing

**Solution:** Use symmetric stackup (e.g., [0/45/-45/90]s)

### Mesh File Not Created

**Check:**
1. Gmsh installed correctly
2. Write permissions in directory
3. No syntax errors in stackup definition

### Memory Issues

**Solution:** Reduce mesh density:
```python
geom.create_rectangular_plate(mesh_size=10.0)  # Larger = coarser
```

---

## 🎓 Design Guidelines

### ✓ Symmetric Laminates
- Use symmetric stackups to avoid warping
- Format: [θ₁/θ₂/.../θₙ/θₙ/.../θ₂/θ₁]

### ✓ Balanced Laminates
- For every +θ ply, include a -θ ply
- Prevents shear-extension coupling

### ✓ Quasi-Isotropic
- Use angles with 45° spacing: [0/45/-45/90]
- Good for unknown loading directions

### ✓ High Stiffness
- Align more plies with load direction
- Example: [0/0/0/90] for uniaxial tension in x

### ✓ Damage Tolerance
- Avoid clustering same angles
- Distribute angles throughout thickness

---

## 📈 Performance Tips

- **Large meshes**: Increase `mesh_size` for faster analysis
- **Many configurations**: Use CLT-only mode (skip FEM)
- **Detailed results**: Decrease `mesh_size` for accuracy

**Memory Usage:**
- CLT calculations: < 1 MB
- Mesh generation: 10-100 MB
- MAPDL analysis: 500 MB - 2 GB

---

## 🔗 References

- [CLT Calculator](https://isfk.unileoben.ac.at/en/interactive-calculating-tools/translate-to-english-clt-classical-laminate-theory)
- [Ansys ACP User Guide](https://ansyshelp.ansys.com/public/Views/Secured/corp/v251/en/pdf/ACP_Users_Guide.pdf)
- [PyAnsys MAPDL Examples](https://mapdl.docs.pyansys.com/version/stable/examples/gallery_examples/00-mapdl-examples/index.html)
- [PyAnsys Gmsh Integration](https://mapdl.docs.pyansys.com/version/stable/examples/extended_examples/ex_01-gmsh_example/ex_01-gmsh_example.html)
- [PyACP Examples](https://acp.docs.pyansys.com/version/stable/examples/index.html)
- [SHELL181 Element](https://www.mm.bme.hu/~gyebro/files/ans_help_v182/ans_elem/Hlp_E_SHELL181.html)

---

## 📜 Mathematical Notation

| Symbol | Meaning |
|--------|---------|
| E₁ | Longitudinal elastic modulus |
| E₂ | Transverse elastic modulus |
| G₁₂ | In-plane shear modulus |
| ν₁₂ | Major Poisson's ratio |
| θ | Ply angle (degrees from x-axis) |
| [Q] | Reduced stiffness matrix |
| [Q̅] | Transformed stiffness matrix |
| [A] | Extensional stiffness matrix |
| [B] | Coupling stiffness matrix |
| [D] | Bending stiffness matrix |
| σ₁, σ₂ | Normal stresses (material axes) |
| τ₁₂ | Shear stress (material axes) |
| Xt, Xc | Longitudinal tensile/compressive strength |
| Yt, Yc | Transverse tensile/compressive strength |
| S | Shear strength |

---

## 🎯 Learning Path

**Level 1: Beginner** ✅
- Run Analysis2.py with default settings
- Understand console output (Ex, Ey, etc.)
- Try different presets from stackup_configs.py

**Level 2: Intermediate** ⭐
- Modify stackup_angles manually
- Run visualization.py to compare designs
- Understand A, B, D matrices meaning

**Level 3: Advanced** 🚀
- Modify material properties
- Create custom stackup configurations
- Interpret FEM stress results layer-by-layer

**Level 4: Expert** 💡
- Implement failure criteria (Hashin, Tsai-Wu)
- Add thermal/hygroscopic effects
- Optimize layup for specific load cases
- Use PyACP for manufacturing constraints

---

## 🎯 Your Next Action

**Recommended workflow:**

1. ✅ Run default analysis: `python "Analysis2.py"`
2. 📝 Modify `stackup_angles` to your desired configuration
3. ▶️ Run again to see how properties change
4. 📊 Use `visualization.py` to compare multiple configs
5. 🎨 Import mesh into Ansys Workbench for detailed FEM

---

## 📧 Support

For questions or issues:
- Check this documentation first
- Review example code in main files
- Verify installation of required packages

---

**END OF COMPLETE GUIDE**

*All files are ready to use! Just modify the stackup and run!* 🚀

---

**Version 2.0** | Last Updated: 2025
