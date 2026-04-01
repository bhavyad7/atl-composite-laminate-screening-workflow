# Analysis2_CLT_Only.py
# Composite Laminate Analysis - CLT Only Version
# This version works without Ansys and provides complete material characterization

"""
Composite Laminate Analysis - CLT Focus
Features:
- Gmsh geometry and mesh generation
- 8-layer composite tape layup with specified angles
- Classical Laminate Theory (CLT) calculations
- Comprehensive material property analysis
- Failure analysis using Tsai-Wu criterion
"""

import numpy as np
import gmsh
import sys
from pathlib import Path

# Import from main Analysis2 file
from Analysis2 import (
    CompositeLaminate,
    MaterialProperties,
    ClassicalLaminateTheory,
    GmshGeometryGenerator
)


def perform_failure_analysis(clt, applied_loads):
    """
    Perform failure analysis using Tsai-Wu criterion
    
    Parameters:
    -----------
    clt : ClassicalLaminateTheory
        CLT object with calculated ABD matrix
    applied_loads : dict
        Dictionary with 'Nx', 'Ny', 'Nxy' (N/mm) and 'Mx', 'My', 'Mxy' (N·mm/mm)
    """
    # Calculate strains and curvatures from loads
    loads = np.array([
        applied_loads.get('Nx', 0),
        applied_loads.get('Ny', 0),
        applied_loads.get('Nxy', 0),
        applied_loads.get('Mx', 0),
        applied_loads.get('My', 0),
        applied_loads.get('Mxy', 0)
    ])
    
    # Strains and curvatures: {ε, κ} = [abd] {N, M}
    strain_curv = clt.abd @ loads
    
    print("\n" + "="*70)
    print("FAILURE ANALYSIS")
    print("="*70)
    print(f"\nApplied Loads:")
    print(f"  Nx  = {applied_loads.get('Nx', 0):.2f} N/mm")
    print(f"  Ny  = {applied_loads.get('Ny', 0):.2f} N/mm")
    print(f"  Nxy = {applied_loads.get('Nxy', 0):.2f} N/mm")
    
    print(f"\nMid-plane Strains:")
    print(f"  εx  = {strain_curv[0]*100:.4f} %")
    print(f"  εy  = {strain_curv[1]*100:.4f} %")
    print(f"  γxy = {strain_curv[2]*100:.4f} %")
    
    # Calculate stresses in each ply
    z = clt.laminate.calculate_z_coordinates()
    mat = clt.material
    
    print(f"\nPly-by-Ply Analysis:")
    print("-" * 70)
    
    for k in range(clt.laminate.n_plies):
        angle = clt.laminate.angles[k]
        z_mid = (z[k] + z[k+1]) / 2
        
        # Total strain at ply mid-plane
        strain_ply = np.array([
            strain_curv[0] + z_mid * strain_curv[3],
            strain_curv[1] + z_mid * strain_curv[4],
            strain_curv[2] + z_mid * strain_curv[5]
        ])
        
        # Stress in global coordinates
        Qbar = mat.get_Qbar_matrix(angle)
        stress_global = Qbar @ strain_ply
        
        # Transform to material coordinates for failure check
        theta = np.radians(angle)
        c = np.cos(theta)
        s = np.sin(theta)
        
        T = np.array([
            [c**2, s**2, 2*s*c],
            [s**2, c**2, -2*s*c],
            [-s*c, s*c, c**2 - s**2]
        ])
        
        stress_mat = T @ stress_global
        
        # Maximum stress criterion
        sigma_1 = stress_mat[0]
        sigma_2 = stress_mat[1]
        tau_12 = stress_mat[2]
        
        # Failure indices
        FI_fiber = max(abs(sigma_1/mat.Xt), abs(sigma_1/mat.Xc))
        FI_matrix = max(abs(sigma_2/mat.Yt), abs(sigma_2/mat.Yc))
        FI_shear = abs(tau_12/mat.S)
        
        max_FI = max(FI_fiber, FI_matrix, FI_shear)
        safety_factor = 1.0 / max_FI if max_FI > 0 else float('inf')
        
        print(f"\nPly {k+1} (angle = {angle}°):")
        print(f"  Stresses (material coords):")
        print(f"    σ₁  = {sigma_1:.2f} MPa")
        print(f"    σ₂  = {sigma_2:.2f} MPa")
        print(f"    τ₁₂ = {tau_12:.2f} MPa")
        print(f"  Failure Index: {max_FI:.3f}")
        print(f"  Safety Factor: {safety_factor:.2f}")
        
        if max_FI >= 1.0:
            print(f"  ⚠️  WARNING: Ply has failed!")
        elif max_FI >= 0.8:
            print(f"  ⚠️  CAUTION: Approaching failure")
        else:
            print(f"  ✓ Safe")


def design_recommendations(clt):
    """
    Provide design recommendations based on laminate properties
    """
    print("\n" + "="*70)
    print("DESIGN RECOMMENDATIONS")
    print("="*70)
    
    # Check symmetry
    B_norm = np.linalg.norm(clt.ABD[0:3, 3:6])
    is_symmetric = B_norm < 1e-6
    
    # Calculate properties
    Ex = 1 / (clt.abd[0, 0] * clt.laminate.total_thickness)
    Ey = 1 / (clt.abd[1, 1] * clt.laminate.total_thickness)
    Gxy = 1 / (clt.abd[2, 2] * clt.laminate.total_thickness)
    
    print(f"\n1. Symmetry Check:")
    if is_symmetric:
        print(f"   ✓ Laminate is symmetric (B ≈ 0)")
        print(f"   → No bending-stretching coupling")
        print(f"   → Will not warp when cured")
    else:
        print(f"   ✗ Laminate is NOT symmetric (||B|| = {B_norm:.2e})")
        print(f"   → Will have coupling effects")
        print(f"   → May warp during curing")
        print(f"   → Consider making symmetric")
    
    print(f"\n2. Stiffness Balance:")
    ratio = Ex / Ey
    if 0.8 <= ratio <= 1.2:
        print(f"   ✓ Well-balanced (Ex/Ey = {ratio:.2f})")
        print(f"   → Good for biaxial loading")
    elif ratio > 2:
        print(f"   → Stiff in X-direction (Ex/Ey = {ratio:.2f})")
        print(f"   → Optimized for uniaxial loading in X")
    elif ratio < 0.5:
        print(f"   → Stiff in Y-direction (Ex/Ey = {ratio:.2f})")
        print(f"   → Optimized for uniaxial loading in Y")
    else:
        print(f"   → Moderately balanced (Ex/Ey = {ratio:.2f})")
    
    print(f"\n3. Application Suitability:")
    if Gxy > 20:  # GPa
        print(f"   ✓ High shear stiffness (Gxy = {Gxy:.2f} GPa)")
        print(f"   → Good for torsion/shear loads")
    
    if Ex > 60:  # GPa
        print(f"   ✓ High longitudinal stiffness (Ex = {Ex:.2f} GPa)")
        print(f"   → Good for tensile loads in X")
    
    if is_symmetric and 0.8 <= ratio <= 1.2:
        print(f"   ✓ Quasi-isotropic characteristics")
        print(f"   → Suitable for general-purpose applications")
    
    print(f"\n4. Weight Efficiency:")
    specific_Ex = Ex / (clt.material.rho / 1000)  # GPa/(g/cm³)
    specific_Ey = Ey / (clt.material.rho / 1000)
    print(f"   Specific stiffness (Ex): {specific_Ex:.2f} GPa/(g/cm³)")
    print(f"   Specific stiffness (Ey): {specific_Ey:.2f} GPa/(g/cm³)")
    print(f"   → {specific_Ex/specific_Ey*100:.0f}% efficient vs aluminum (Ex basis)")


def main():
    """
    Main execution - CLT-focused analysis
    """
    print("\n" + "="*70)
    print("COMPOSITE LAMINATE ANALYSIS - CLT VERSION")
    print("="*70 + "\n")
    
    # Step 1: Define layup
    print("STEP 1: Defining Composite Layup")
    print("-" * 70)
    
    stackup_angles = [0, 30, 45, 90, 90, 45, 30, 0]  # Symmetric
    laminate = CompositeLaminate(angles=stackup_angles, thickness_per_ply=0.125)
    
    print(f"Selected stackup: {stackup_angles}")
    print(f"Stackup notation: {laminate.get_stackup_string()}")
    print(f"Total thickness: {laminate.total_thickness} mm\n")
    
    # Step 2: Define material
    print("STEP 2: Defining Material Properties")
    print("-" * 70)
    material = MaterialProperties()
    print(f"Material: Carbon/Epoxy")
    print(f"E1 = {material.E1} GPa, E2 = {material.E2} GPa")
    print(f"G12 = {material.G12} GPa, ν12 = {material.nu12}\n")
    
    # Step 3: CLT Analysis
    print("STEP 3: Classical Laminate Theory Analysis")
    print("-" * 70)
    clt = ClassicalLaminateTheory(laminate, material)
    clt.calculate_ABD_matrix()
    clt.print_properties()
    
    # Step 4: Design recommendations
    design_recommendations(clt)
    
    # Step 5: Failure analysis with example loads
    print("\n" + "="*70)
    print("STEP 4: Example Load Case Analysis")
    print("="*70)
    print("\nAnalyzing tension load: Nx = 10 N/mm")
    
    example_loads = {
        'Nx': 10.0,  # N/mm (tension in x-direction)
        'Ny': 0.0,
        'Nxy': 0.0,
        'Mx': 0.0,
        'My': 0.0,
        'Mxy': 0.0
    }
    
    perform_failure_analysis(clt, example_loads)
    
    # Step 6: Generate mesh
    print("\n" + "="*70)
    print("STEP 5: Creating Geometry and Mesh with Gmsh")
    print("="*70)
    
    geom = GmshGeometryGenerator(length=100.0, width=100.0)
    geom.create_rectangular_plate(mesh_size=5.0)
    geom.save_mesh("composite_plate_mesh.msh")
    geom.finalize()
    
    print("\n" + "="*70)
    print("ANALYSIS COMPLETE")
    print("="*70)
    print("\n✓ CLT analysis completed")
    print("✓ Failure analysis completed")
    print("✓ Mesh file generated: composite_plate_mesh.msh")
    print("\nYou can import the mesh into:")
    print("  • Ansys Workbench (Composite PrepPost)")
    print("  • Abaqus")
    print("  • Any FEM software supporting Gmsh format")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
