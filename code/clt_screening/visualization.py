"""
Composite Laminate Visualization and Parametric Study
======================================================

This script demonstrates:
1. Visualizing laminate stackup
2. Comparing different configurations
3. Parametric studies
4. Exporting results
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import Analysis2

# Import from Analysis 2
from stackup_configs import *


def visualize_stackup(angles, thickness_per_ply=0.125, title="Laminate Stackup"):
    """
    Visualize laminate stackup with color-coded angles
    
    Parameters:
    -----------
    angles : list
        Ply angles from bottom to top
    thickness_per_ply : float
        Thickness of each ply (mm)
    title : str
        Plot title
    """
    n_plies = len(angles)
    
    # Create figure
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
    
    # Color map for angles
    angle_colors = {
        -75: '#8B0000', -60: '#B22222', -45: '#DC143C', -30: '#FF6347',
        -15: '#FFA07A', 0: '#4169E1', 15: '#87CEEB', 30: '#00BFFF',
        45: '#1E90FF', 60: '#0000FF', 75: '#00008B', 90: '#4B0082'
    }
    
    # Plot 1: Side view (thickness vs position)
    z_coords = np.zeros(n_plies + 1)
    for i in range(n_plies):
        z_coords[i+1] = z_coords[i] + thickness_per_ply
    z_coords -= z_coords[-1] / 2  # Center
    
    for i, angle in enumerate(angles):
        color = angle_colors.get(angle, '#808080')
        ax1.barh(i, 10, left=0, height=0.8, 
                 color=color, edgecolor='black', linewidth=0.5)
        ax1.text(5, i, f"{angle}°", ha='center', va='center', 
                fontsize=10, fontweight='bold', color='white')
    
    ax1.set_ylabel('Ply Number (bottom to top)', fontsize=12)
    ax1.set_xlabel('Width', fontsize=12)
    ax1.set_title('Stackup Side View', fontsize=14, fontweight='bold')
    ax1.set_yticks(range(n_plies))
    ax1.set_yticklabels([f"Ply {i+1}" for i in range(n_plies)])
    ax1.set_xlim(0, 10)
    ax1.grid(axis='y', alpha=0.3)
    
    # Plot 2: Angle distribution
    unique_angles = sorted(set(angles))
    angle_counts = [angles.count(a) for a in unique_angles]
    
    bars = ax2.bar(range(len(unique_angles)), angle_counts, 
                   color=[angle_colors.get(a, '#808080') for a in unique_angles],
                   edgecolor='black', linewidth=1.5)
    ax2.set_xlabel('Ply Angle (degrees)', fontsize=12)
    ax2.set_ylabel('Number of Plies', fontsize=12)
    ax2.set_title('Angle Distribution', fontsize=14, fontweight='bold')
    ax2.set_xticks(range(len(unique_angles)))
    ax2.set_xticklabels([f"{a}°" for a in unique_angles], rotation=45)
    ax2.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    plt.suptitle(title, fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    
    return fig


def compare_stackups(stackup_dict):
    """
    Compare multiple stackup configurations
    
    Parameters:
    -----------
    stackup_dict : dict
        Dictionary of {name: angles_list}
    """
    from Analysis2 import (CompositeLaminate, MaterialProperties, ClassicalLaminateTheory)
    
    results = {}
    material = MaterialProperties()
    
    print("\n" + "="*80)
    print("STACKUP COMPARISON")
    print("="*80 + "\n")
    
    for name, angles in stackup_dict.items():
        laminate = CompositeLaminate(angles)
        clt = ClassicalLaminateTheory(laminate, material)
        clt.calculate_ABD_matrix()
        
        # Calculate equivalent properties
        Ex = 1 / (clt.abd[0, 0] * laminate.total_thickness)
        Ey = 1 / (clt.abd[1, 1] * laminate.total_thickness)
        Gxy = 1 / (clt.abd[2, 2] * laminate.total_thickness)
        nu_xy = -clt.abd[0, 1] / clt.abd[0, 0]
        
        # Check symmetry
        B_norm = np.linalg.norm(clt.ABD[0:3, 3:6])
        is_symmetric = B_norm < 1e-6
        
        results[name] = {
            'Ex': Ex,
            'Ey': Ey,
            'Gxy': Gxy,
            'nu_xy': nu_xy,
            'symmetric': is_symmetric,
            'angles': angles
        }
        
        print(f"{name}:")
        print(f"  Stackup: {laminate.get_stackup_string()}")
        print(f"  Ex = {Ex:.2f} GPa, Ey = {Ey:.2f} GPa, Gxy = {Gxy:.2f} GPa")
        print(f"  Symmetric: {is_symmetric}")
        print()
    
    # Create comparison plot
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    names = list(results.keys())
    Ex_vals = [results[n]['Ex'] for n in names]
    Ey_vals = [results[n]['Ey'] for n in names]
    Gxy_vals = [results[n]['Gxy'] for n in names]
    nu_vals = [results[n]['nu_xy'] for n in names]
    
    # Ex comparison
    axes[0, 0].bar(range(len(names)), Ex_vals, color='steelblue', edgecolor='black')
    axes[0, 0].set_ylabel('Ex (GPa)', fontsize=12)
    axes[0, 0].set_title('Longitudinal Modulus', fontsize=14, fontweight='bold')
    axes[0, 0].set_xticks(range(len(names)))
    axes[0, 0].set_xticklabels(names, rotation=45, ha='right')
    axes[0, 0].grid(axis='y', alpha=0.3)
    
    # Ey comparison
    axes[0, 1].bar(range(len(names)), Ey_vals, color='coral', edgecolor='black')
    axes[0, 1].set_ylabel('Ey (GPa)', fontsize=12)
    axes[0, 1].set_title('Transverse Modulus', fontsize=14, fontweight='bold')
    axes[0, 1].set_xticks(range(len(names)))
    axes[0, 1].set_xticklabels(names, rotation=45, ha='right')
    axes[0, 1].grid(axis='y', alpha=0.3)
    
    # Gxy comparison
    axes[1, 0].bar(range(len(names)), Gxy_vals, color='mediumseagreen', edgecolor='black')
    axes[1, 0].set_ylabel('Gxy (GPa)', fontsize=12)
    axes[1, 0].set_title('Shear Modulus', fontsize=14, fontweight='bold')
    axes[1, 0].set_xticks(range(len(names)))
    axes[1, 0].set_xticklabels(names, rotation=45, ha='right')
    axes[1, 0].grid(axis='y', alpha=0.3)
    
    # Poisson's ratio comparison
    axes[1, 1].bar(range(len(names)), nu_vals, color='mediumpurple', edgecolor='black')
    axes[1, 1].set_ylabel('νxy', fontsize=12)
    axes[1, 1].set_title("Poisson's Ratio", fontsize=14, fontweight='bold')
    axes[1, 1].set_xticks(range(len(names)))
    axes[1, 1].set_xticklabels(names, rotation=45, ha='right')
    axes[1, 1].grid(axis='y', alpha=0.3)
    
    plt.suptitle('Stackup Configuration Comparison', fontsize=16, fontweight='bold')
    plt.tight_layout()
    
    return results, fig


def angle_sweep_study(base_angle_sets, sweep_range=range(-90, 91, 15)):
    """
    Parametric study: sweep angles and find optimal configuration
    
    Parameters:
    -----------
    base_angle_sets : List of base stackup configurations
    sweep_range : Range of angles to sweep
    """
    from Analysis2 import (CompositeLaminate, MaterialProperties, 
                            ClassicalLaminateTheory)
    
    print("\n" + "="*80)
    print("ANGLE SWEEP PARAMETRIC STUDY")
    print("="*80 + "\n")
    
    material = MaterialProperties()
    results = []
    
    # For simplicity, modify first angle in each base set
    for base_angles in base_angle_sets:
        for angle in sweep_range:
            test_angles = base_angles.copy()
            test_angles[0] = angle
            
            laminate = CompositeLaminate(test_angles)
            clt = ClassicalLaminateTheory(laminate, material)
            clt.calculate_ABD_matrix()
            
            Ex = 1 / (clt.abd[0, 0] * laminate.total_thickness)
            Ey = 1 / (clt.abd[1, 1] * laminate.total_thickness)
            
            results.append({
                'angle': angle,
                'Ex': Ex,
                'Ey': Ey,
                'stackup': test_angles
            })
    
    # Find optimal for maximum Ex
    best_Ex = max(results, key=lambda x: x['Ex'])
    print(f"Maximum Ex configuration:")
    print(f"  Angle: {best_Ex['angle']}°")
    print(f"  Ex: {best_Ex['Ex']:.2f} GPa")
    print(f"  Stackup: {best_Ex['stackup']}\n")
    
    return results


def export_to_csv(results_dict, filename="laminate_comparison.csv"):
    """Export comparison results to CSV"""
    import csv
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Configuration', 'Ex (GPa)', 'Ey (GPa)', 
                        'Gxy (GPa)', 'nu_xy', 'Symmetric', 'Stackup'])
        
        for name, data in results_dict.items():
            stackup_str = '[' + '/'.join([str(a) for a in data['angles']]) + ']'
            writer.writerow([
                name,
                f"{data['Ex']:.2f}",
                f"{data['Ey']:.2f}",
                f"{data['Gxy']:.2f}",
                f"{data['nu_xy']:.3f}",
                data['symmetric'],
                stackup_str
            ])
    
    print(f"Results exported to: {filename}")


def main():
    """Main demonstration"""
    
    # Example 1: Visualize a single stackup
    print("Example 1: Visualizing stackup...")
    fig1 = visualize_stackup(QUASI_ISOTROPIC_SYM, 
                             title="Quasi-Isotropic Symmetric [0/45/-45/90]s")
    plt.savefig('stackup_visualization.png', dpi=300, bbox_inches='tight')
    print("Saved: stackup_visualization.png\n")
    
    # Example 2: Compare multiple configurations
    print("Example 2: Comparing stackups...")
    comparison_configs = {
        'Quasi-Isotropic': QUASI_ISOTROPIC_SYM,
        'Cross-Ply': CROSS_PLY,
        'Angle-Ply 45°': ANGLE_PLY_45,
        'Balanced': BALANCED_SYM
    }
    
    results, fig2 = compare_stackups(comparison_configs)
    plt.savefig('stackup_comparison.png', dpi=300, bbox_inches='tight')
    print("Saved: stackup_comparison.png\n")
    
    # Export results
    export_to_csv(results, "laminate_comparison.csv")
    
    # Show plots
    plt.show()


if __name__ == "__main__":
    main()
