"""
Composite Laminate Stackup Configurations
==========================================

This file contains various 8-layer stackup configurations
using angles from: -75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75, 90

Modify Analysis 2.py to use these configurations
"""

# ============================================================================
# STACKUP EXAMPLES (8 layers, bottom to top)
# ============================================================================

# 1. Symmetric quasi-isotropic
QUASI_ISOTROPIC_SYM = [0, 45, -45, 90, 90, -45, 45, 0]

# 2. Symmetric balanced (CLT optimized)
BALANCED_SYM = [0, 30, 45, 90, 90, 45, 30, 0]

# 3. Cross-ply dominant
CROSS_PLY = [0, 0, 45, -45, -45, 45, 0, 0]

# 4. Angle-ply balanced
ANGLE_PLY_45 = [45, -45, 45, -45, -45, 45, -45, 45]

# 5. Transverse dominant (for loading perpendicular to 0°)
TRANSVERSE_DOMINANT = [90, 45, 0, -45, -45, 0, 45, 90]

# 6. Progressive angle increase
PROGRESSIVE = [0, 15, 30, 45, 60, 75, 90, 90]

# 7. High stiffness in 0° direction
LONGITUDINAL_STIFF = [0, 0, 0, 0, 45, 45, -45, -45]

# 8. Shear optimized
SHEAR_OPTIMIZED = [45, -45, 45, -45, 45, -45, 45, -45]

# 9. Custom multi-angle symmetric
MULTI_ANGLE_SYM = [-45, -30, 30, 45, 45, 30, -30, -45]

# 10. Wide angle distribution
WIDE_DISTRIBUTION = [-60, -30, 0, 30, 60, 90, 45, -45]

# ============================================================================
# MATERIAL PROPERTY PRESETS
# ============================================================================

CARBON_EPOXY = {
    'name': 'Carbon/Epoxy (High Modulus)',
    'E1': 141.0,    # GPa
    'E2': 9.8,      # GPa
    'G12': 6.0,     # GPa
    'nu12': 0.3,
    'Xt': 2280.0,   # MPa
    'Xc': 1440.0,   # MPa
    'Yt': 57.0,     # MPa
    'Yc': 228.0,    # MPa
    'S': 76.0,      # MPa
    'rho': 1600.0   # kg/m^3
}

GLASS_EPOXY = {
    'name': 'Glass/Epoxy (E-glass)',
    'E1': 45.0,     # GPa
    'E2': 12.0,     # GPa
    'G12': 5.5,     # GPa
    'nu12': 0.28,
    'Xt': 1280.0,   # MPa
    'Xc': 800.0,    # MPa
    'Yt': 40.0,     # MPa
    'Yc': 145.0,    # MPa
    'S': 73.0,      # MPa
    'rho': 2000.0   # kg/m^3
}

CARBON_EPOXY_IM = {
    'name': 'Carbon/Epoxy (Intermediate Modulus)',
    'E1': 172.0,    # GPa
    'E2': 9.1,      # GPa
    'G12': 5.2,     # GPa
    'nu12': 0.32,
    'Xt': 2860.0,   # MPa
    'Xc': 1630.0,   # MPa
    'Yt': 60.0,     # MPa
    'Yc': 290.0,    # MPa
    'S': 110.0,     # MPa
    'rho': 1580.0   # kg/m^3
}

# ============================================================================
# USAGE INSTRUCTIONS
# ============================================================================

"""
To use these configurations in Analysis 2.py:

1. At line ~360 in Analysis 2.py, replace:
   stackup_angles = [0, 30, 45, 90, 90, 45, 30, 0]
   
   with one of:
   stackup_angles = QUASI_ISOTROPIC_SYM
   stackup_angles = CROSS_PLY
   stackup_angles = ANGLE_PLY_45
   etc.

2. To customize material properties, modify the MaterialProperties class
   initialization with values from the presets above.

3. For custom stackups, ensure:
   - Total of 8 layers
   - Angles from available set: -75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75, 90
   - Consider symmetry for balanced laminates
   - Balance positive/negative angles for coupling reduction

Example modifications in Analysis 2.py:

# Import configurations
from stackup_configs import QUASI_ISOTROPIC_SYM, CARBON_EPOXY_IM

# Use in main():
stackup_angles = QUASI_ISOTROPIC_SYM
material = MaterialProperties()
material.E1 = CARBON_EPOXY_IM['E1']
material.E2 = CARBON_EPOXY_IM['E2']
# ... etc
"""

# ============================================================================
# SUBLAMINATE ANALYSIS
# ============================================================================

"""
For sublaminate analysis in Ansys:

1. Divide the 8-layer laminate into sublaminates
   Example: [0/30/45/90]s can be divided into:
   - Sublaminate 1: [0/30] (layers 1-2)
   - Sublaminate 2: [45/90] (layers 3-4)
   - Sublaminate 3: [90/45] (layers 5-6)
   - Sublaminate 4: [30/0] (layers 7-8)

2. In MAPDL, use SHELL181 with KEYOPT(8)=2 for sublaminate output

3. In ACP, define sublaminates in the modeling ply setup
"""

SUBLAMINATE_GROUPS = {
    'GROUP_1': [0, 1],      # Layers 1-2
    'GROUP_2': [2, 3],      # Layers 3-4
    'GROUP_3': [4, 5],      # Layers 5-6
    'GROUP_4': [6, 7]       # Layers 7-8
}
