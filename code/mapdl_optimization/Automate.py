"""
================================================================================
COMPOSITE PLY ANGLE OPTIMIZATION USING ANSYS ACP AND MAPDL
================================================================================

This script optimizes ply angles in a composite laminate structure using:
- ANSYS ACP (Composite Pre/Post) for laminate definition
- ANSYS MAPDL for finite element analysis
- SciPy optimization algorithms for finding optimal configurations

OPTIMIZATION OBJECTIVES:
------------------------
1. Minimize maximum equivalent strain
2. Optionally minimize number of layers

CONSTRAINTS:
------------
- Maximum strain < 2% (0.02)
- Maximum Z-displacement < 0.3 meters

FEATURES:
---------
- Configurable number of plies
- Adjustable angle increment/amplitude
- Multiple angle generation strategies
- Visualization options for results

Author: Research Project
Version: 2.0
Adapted for ANSYS Student Edition (without PyDPF Composites)

================================================================================
"""

# ==============================================================================
# CONFIGURATION SECTION - Modify these parameters to customize the optimization
# ==============================================================================

# ------------------------------------------------------------------------------
# VISUALIZATION OPTIONS - Set True/False to show/hide specific plots
# ------------------------------------------------------------------------------
SHOW_FIBER_DIRECTION_PLOT = True      # Show fiber direction visualization after model creation
SHOW_MESH_PLOT = True                  # Show mesh/node plot with boundary conditions
SHOW_DISPLACEMENT_PLOT = True          # Show nodal displacement plot after each solve
SHOW_OPTIMIZATION_PROGRESS = True       # Show optimization progress chart (objective vs iteration)
SHOW_FINAL_PLY_ORIENTATION = True       # Show final optimized ply orientation polar plot

# ------------------------------------------------------------------------------
# OPTIMIZATION CONSTRAINTS
# ------------------------------------------------------------------------------
MAX_STRAIN_LIMIT = 0.02                 # Maximum allowable strain (2%)
MAX_Z_DISPLACEMENT = 0.3                # Maximum Z-direction displacement (meters)
ENABLE_STRAIN_CONSTRAINT = True         # Enable/disable strain constraint
ENABLE_DISPLACEMENT_CONSTRAINT = True   # Enable/disable displacement constraint

# ------------------------------------------------------------------------------
# PLY CONFIGURATION PARAMETERS
# ------------------------------------------------------------------------------
NUM_PLIES = 16                          # Number of plies in the laminate
PLY_THICKNESS = 0.00013                 # Thickness of each ply (meters)

# ------------------------------------------------------------------------------
# ANGLE GENERATION PARAMETERS
# ------------------------------------------------------------------------------
ANGLE_AMPLITUDE = 90.0                  # Maximum angle range (0 to ANGLE_AMPLITUDE degrees)
ANGLE_INCREMENT = 5.0                   # Angle increment for discrete angle sets (degrees)
ANGLE_GENERATION_MODE = "continuous"    # Options: "continuous", "discrete", "standard", "custom"

# Standard angle sets for composite layups
STANDARD_ANGLES = [0, 45, -45, 90]      # Common angles used in composite design
CUSTOM_ANGLES = [0, 15, 30, 45, 60, 75, 90]  # User-defined custom angle set

# ------------------------------------------------------------------------------
# OPTIMIZATION ALGORITHM PARAMETERS
# ------------------------------------------------------------------------------
MAX_FUNCTION_EVALUATIONS = 200          # Maximum optimization iterations (increase for better results)
ANGLE_TOLERANCE = 0.5                   # Convergence tolerance for angles (degrees)
OBJECTIVE_TOLERANCE = 0.001             # Convergence tolerance for objective function
PENALTY_FACTOR = 1000.0                 # Penalty multiplier for constraint violations
MINIMIZE_LAYERS = False                 # Include layer count in optimization objective

# Advanced optimization settings
USE_MULTI_START = True                  # Try multiple starting points
NUM_RANDOM_STARTS = 3                   # Number of random starting configurations to try
OPTIMIZATION_METHOD = "Nelder-Mead"     # Options: "Nelder-Mead", "Powell", "COBYLA"
USE_BOUNDS = True                       # Constrain angles to valid range
ANGLE_BOUNDS = (-90, 90)                # Min and max angle bounds (degrees)

# Angle diversity settings - encourage use of multiple angle types
ENFORCE_ANGLE_DIVERSITY = True          # Penalize layups with too few unique angles
MIN_UNIQUE_ANGLES = 3                   # Minimum number of distinct angle groups
DIVERSITY_PENALTY_WEIGHT = 0.5          # Weight for diversity penalty
REQUIRE_BALANCED_LAYUP = True           # Require +θ and -θ pairs (e.g., +45 and -45)
BALANCE_PENALTY_WEIGHT = 0.3            # Weight for balance penalty

# ------------------------------------------------------------------------------
# INITIAL GUESS FOR PLY ANGLES
# ------------------------------------------------------------------------------
# Use quasi-isotropic as starting point (typically better than all zeros)
INITIAL_ANGLES = [0, 45, -45, 90] * (NUM_PLIES // 4)  # Quasi-isotropic layup
if len(INITIAL_ANGLES) < NUM_PLIES:
    INITIAL_ANGLES = INITIAL_ANGLES + [0] * (NUM_PLIES - len(INITIAL_ANGLES))
INITIAL_ANGLES = INITIAL_ANGLES[:NUM_PLIES]

# Alternative initial guesses (uncomment to use):
# INITIAL_ANGLES = [0] * NUM_PLIES                      # All zeros
# INITIAL_ANGLES = [0, 90] * (NUM_PLIES // 2)          # Cross-ply
# INITIAL_ANGLES = [45, -45] * (NUM_PLIES // 2)        # Angle-ply

# ------------------------------------------------------------------------------
# FILE PATHS
# ------------------------------------------------------------------------------
INPUT_CDB_FILE = "file.cdb"       # Input mesh file path (relative to this script)

# ==============================================================================
# IMPORT MODULES
# ==============================================================================

# Standard library imports
from functools import partial
import pathlib
import random
import tempfile
import os
import time

# Third-party imports
from matplotlib import patches
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize

# Set ANSYS environment variable (modify path for your installation)
os.environ.setdefault('AWP_ROOT252', r'C:\Program Files\ANSYS Inc\ANSYS Student\v252')

# ANSYS library imports
import ansys.acp.core as pyacp
from ansys.acp.core.extras import ExampleKeys, get_example_file, set_plot_theme
import ansys.mapdl.core as pymapdl

# Apply consistent plot theme
set_plot_theme()

# ==============================================================================
# ANGLE GENERATION FUNCTIONS
# ==============================================================================

def generate_angles(mode: str, num_plies: int, amplitude: float = 90.0, 
                    increment: float = 5.0) -> list:
    """
    Generate initial ply angles based on the specified generation mode.
    
    Parameters
    ----------
    mode : str
        Angle generation mode: "continuous", "discrete", "standard", or "custom"
    num_plies : int
        Number of plies in the laminate
    amplitude : float
        Maximum angle value (for continuous mode)
    increment : float
        Angle step size (for discrete mode)
    
    Returns
    -------
    list
        List of angles for each ply
    """
    if mode == "continuous":
        # Continuous angles from 0 to amplitude
        return [random.uniform(0, amplitude) for _ in range(num_plies)]
    
    elif mode == "discrete":
        # Discrete angles with specified increment
        discrete_angles = np.arange(0, amplitude + increment, increment).tolist()
        return [random.choice(discrete_angles) for _ in range(num_plies)]
    
    elif mode == "standard":
        # Use standard composite angles [0, 45, -45, 90]
        return [random.choice(STANDARD_ANGLES) for _ in range(num_plies)]
    
    elif mode == "custom":
        # Use custom-defined angles
        return [random.choice(CUSTOM_ANGLES) for _ in range(num_plies)]
    
    else:
        raise ValueError(f"Unknown angle generation mode: {mode}")


def generate_initial_simplex(num_plies: int, num_vertices: int = None, 
                             amplitude: float = 90.0, base_point: list = None) -> list:
    """
    Generate initial simplex for Nelder-Mead optimization.
    Uses a smarter strategy that includes known good configurations.
    
    Parameters
    ----------
    num_plies : int
        Number of plies (dimensions)
    num_vertices : int, optional
        Number of simplex vertices (default: num_plies + 1)
    amplitude : float
        Maximum angle value
    base_point : list, optional
        Base configuration to build simplex around
    
    Returns
    -------
    list
        List of angle configurations forming the initial simplex
    """
    if num_vertices is None:
        num_vertices = num_plies + 1
    
    simplex = []
    
    # Include known good configurations as starting points
    known_good_configs = [
        [0, 45, -45, 90] * (num_plies // 4),      # Quasi-isotropic
        [0, 90] * (num_plies // 2),               # Cross-ply
        [45, -45] * (num_plies // 2),             # Angle-ply ±45
        [0, 45, 90, 45] * (num_plies // 4),       # Mixed
        [30, -30] * (num_plies // 2),             # Angle-ply ±30
        [0, 60, -60, 0] * (num_plies // 4),       # Aerospace common
    ]
    
    # Add known configurations (trimmed to correct length)
    for config in known_good_configs:
        if len(simplex) >= num_vertices:
            break
        config = (config + [0] * num_plies)[:num_plies]  # Ensure correct length
        simplex.append(config)
    
    # Add base point if provided
    if base_point is not None and len(simplex) < num_vertices:
        simplex.append(list(base_point))
    
    # Fill remaining with random configurations centered around good values
    while len(simplex) < num_vertices:
        # Generate perturbations around quasi-isotropic
        base = [0, 45, -45, 90] * (num_plies // 4)
        base = (base + [0] * num_plies)[:num_plies]
        perturbed = [b + random.uniform(-20, 20) for b in base]
        # Clip to valid range
        perturbed = [max(-90, min(90, p)) for p in perturbed]
        simplex.append(perturbed)
    
    return simplex[:num_vertices]


def generate_smart_starting_points(num_plies: int, num_points: int = 5) -> list:
    """
    Generate multiple smart starting points for multi-start optimization.
    
    Parameters
    ----------
    num_plies : int
        Number of plies
    num_points : int
        Number of starting points to generate
    
    Returns
    -------
    list
        List of starting angle configurations
    """
    starting_points = []
    
    # Classic layup patterns
    patterns = [
        [0, 45, -45, 90],           # Quasi-isotropic
        [0, 90],                     # Cross-ply
        [45, -45],                   # Angle-ply ±45
        [0, 45, 90, -45],            # Quasi-isotropic variant
        [30, -30, 60, -60],          # Mixed angle-ply
        [0, 30, -30, 90],            # Optimized pattern 1
        [15, -15, 75, -75],          # Optimized pattern 2
        [0, 0, 45, -45, 90, 90, -45, 45],  # Symmetric
    ]
    
    for pattern in patterns:
        if len(starting_points) >= num_points:
            break
        # Repeat pattern to fill all plies
        config = (pattern * ((num_plies // len(pattern)) + 1))[:num_plies]
        starting_points.append(config)
    
    # Add some random perturbations
    while len(starting_points) < num_points:
        base_idx = random.randint(0, len(patterns) - 1)
        base = (patterns[base_idx] * ((num_plies // len(patterns[base_idx])) + 1))[:num_plies]
        perturbed = [b + random.uniform(-15, 15) for b in base]
        perturbed = [max(-90, min(90, p)) for p in perturbed]
        starting_points.append(perturbed)
    
    return starting_points[:num_points]


# ==============================================================================
# SERVER INITIALIZATION
# ==============================================================================

print("=" * 60)
print("COMPOSITE PLY ANGLE OPTIMIZATION")
print("=" * 60)
print(f"\nConfiguration:")
print(f"  Number of plies: {NUM_PLIES}")
print(f"  Ply thickness: {PLY_THICKNESS * 1000:.3f} mm")
print(f"  Angle amplitude: {ANGLE_AMPLITUDE}°")
print(f"  Angle generation mode: {ANGLE_GENERATION_MODE}")
print(f"  Max function evaluations: {MAX_FUNCTION_EVALUATIONS}")
print(f"\nConstraints:")
print(f"  Max strain: {MAX_STRAIN_LIMIT * 100:.1f}% ({'enabled' if ENABLE_STRAIN_CONSTRAINT else 'disabled'})")
print(f"  Max Z-displacement: {MAX_Z_DISPLACEMENT} m ({'enabled' if ENABLE_DISPLACEMENT_CONSTRAINT else 'disabled'})")
print(f"  Minimize layers: {'Yes' if MINIMIZE_LAYERS else 'No'}")
print(f"\nAngle Diversity Settings:")
print(f"  Enforce diversity: {'Yes' if ENFORCE_ANGLE_DIVERSITY else 'No'}")
print(f"  Min unique angles: {MIN_UNIQUE_ANGLES}")
print(f"  Require balanced layup: {'Yes' if REQUIRE_BALANCED_LAYUP else 'No'}")
print("=" * 60)

# Launch the PyACP (ANSYS Composite PrepPost) server
print("\n[1/4] Launching ACP server...")
acp_instance = pyacp.launch_acp()
acp_instance.clear()
print("      ACP server launched successfully.")

# Launch the MAPDL (ANSYS Mechanical) server
print("\n[2/4] Launching MAPDL server...")
mapdl = pymapdl.launch_mapdl()
print("      MAPDL server launched successfully.")

# Create temporary working directory for intermediate files
tmpdir = tempfile.TemporaryDirectory()
workdir = pathlib.Path(tmpdir.name)
print(f"\n[3/4] Working directory created: {workdir}")

# Set input file path
input_file = pathlib.Path(INPUT_CDB_FILE)
print(f"      Input file: {input_file}")


# ==============================================================================
# ACP MODEL PREPARATION FUNCTION
# ==============================================================================

def prepare_acp_model(*, acp, input_file, num_plies: int = NUM_PLIES, 
                      ply_thickness: float = PLY_THICKNESS):
    """
    Import the mesh and create a composite lay-up model in ACP.
    
    This function:
    1. Imports the CDB mesh file
    2. Defines material properties (Carbon/Epoxy Woven Prepreg)
    3. Creates fabric with specified thickness
    4. Sets up coordinate system (rosette)
    5. Creates oriented selection set for ply placement
    6. Generates the specified number of plies
    
    Parameters
    ----------
    acp : pyacp.ACPInstance
        ACP server instance
    input_file : pathlib.Path
        Path to the input CDB mesh file
    num_plies : int
        Number of plies to create in the laminate
    ply_thickness : float
        Thickness of each ply in meters
    
    Returns
    -------
    model : pyacp.Model
        Configured ACP model ready for analysis
    """
    # Import the mesh from CDB file
    model = acp.import_model(
        input_file,
        format="ansys:cdb",
        unit_system="MKS",
    )
    model.name = "optimization_example"

    # Get the element set containing all elements
    element_set = model.element_sets["All_Elements"]
    
    # Define carbon/epoxy woven prepreg material properties
    # Material: Epoxy Carbon Woven 230 GPa Prepreg (typical aerospace grade)
    material = model.create_material(
        name="Epoxy_Carbon_Woven_230GPa_Prepreg",
        ply_type=pyacp.PlyType.WOVEN,
        # Elastic constants (orthotropic material)
        engineering_constants=(
            pyacp.material_property_sets.ConstantEngineeringConstants.from_orthotropic_constants(
                E1=6.134e10,    # Young's modulus in fiber direction 1 (Pa)
                E2=6.134e10,    # Young's modulus in fiber direction 2 (Pa)
                E3=6.9e9,       # Young's modulus in thickness direction (Pa)
                nu12=0.04,      # Poisson's ratio in 1-2 plane
                nu23=0.3,       # Poisson's ratio in 2-3 plane
                nu13=0.3,       # Poisson's ratio in 1-3 plane
                G12=1.95e10,    # Shear modulus in 1-2 plane (Pa)
                G23=2.7e9,      # Shear modulus in 2-3 plane (Pa)
                G31=2.7e9,      # Shear modulus in 3-1 plane (Pa)
            )
        ),
        # Strength limits (for failure analysis)
        stress_limits=(
            pyacp.material_property_sets.ConstantStressLimits.from_orthotropic_constants(
                Xt=8.05e8,      # Tensile strength in direction 1 (Pa)
                Yt=8.05e8,      # Tensile strength in direction 2 (Pa)
                Zt=5.0e7,       # Tensile strength in direction 3 (Pa)
                Xc=-5.09e8,     # Compressive strength in direction 1 (Pa)
                Yc=-5.09e8,     # Compressive strength in direction 2 (Pa)
                Zc=-1.7e8,      # Compressive strength in direction 3 (Pa)
                Sxy=1.25e8,     # Shear strength in 1-2 plane (Pa)
                Syz=6.5e7,      # Shear strength in 2-3 plane (Pa)
                Sxz=6.5e7,      # Shear strength in 1-3 plane (Pa)
            )
        ),
    )
    
    # Create fabric (ply material with thickness)
    fabric = model.create_fabric(
        material=material,
        thickness=ply_thickness,
        name=f"Epoxy_Carbon_Woven_{ply_thickness*1000:.3f}mm",
    )
    
    # Create rosette (local coordinate system for fiber orientation reference)
    rosette = model.create_rosette(
        origin=(0.0, 0.0, 0.0),
        dir1=(0.0, 0.0, -1.0),   # Primary fiber direction
        dir2=(1.0, 0.0, 0.0),    # Secondary fiber direction
    )
    
    # Create oriented selection set (defines where and how plies are oriented)
    oss = model.create_oriented_selection_set(
        element_sets=[element_set],
        orientation_point=(0.0, 0.0, 0.0),
        orientation_direction=(0, -1, 0),
        rosette_selection_method=pyacp.RosetteSelectionMethod.MINIMUM_ANGLE,
        rosettes=[rosette],
    )

    # Create modeling group to contain all plies
    modeling_group = model.create_modeling_group(name="Modeling_Group")

    # Create the specified number of plies
    for i in range(num_plies):
        modeling_group.create_modeling_ply(
            ply_material=fabric,
            oriented_selection_sets=[oss],
            number_of_layers=1,
        )
    
    # Update the model to apply all changes
    model.update()
    
    return model


# ==============================================================================
# CREATE THE ACP MODEL
# ==============================================================================

print("\n[4/4] Creating ACP composite model...")
model = prepare_acp_model(
    acp=acp_instance, 
    input_file=input_file,
    num_plies=NUM_PLIES,
    ply_thickness=PLY_THICKNESS
)
print(f"      Created model with {NUM_PLIES} plies")

# Optional: Visualize fiber direction of first ply
if SHOW_FIBER_DIRECTION_PLOT:
    ply = list(model.modeling_groups["Modeling_Group"].modeling_plies.values())[0]
    pyacp.get_directions_plotter(
        model=model,
        components=[ply.elemental_data.fiber_direction],
        length_factor=5.0,
        culling_factor=5,
    ).show()

# ==============================================================================
# PLY ANGLE UPDATE FUNCTION
# ==============================================================================

def update_ply_angles(*, model, parameters: list):
    """
    Update the ply angles in the ACP model.
    
    Parameters
    ----------
    model : pyacp.Model
        ACP model containing the plies
    parameters : list
        List of angles (in degrees) for each ply
    
    Raises
    ------
    AssertionError
        If number of parameters doesn't match number of plies
    """
    modeling_plies = list(model.modeling_groups["Modeling_Group"].modeling_plies.values())
    assert len(modeling_plies) == len(parameters), \
        f"Number of parameters ({len(parameters)}) must match number of plies ({len(modeling_plies)})"
    
    for angle, modeling_ply in zip(parameters, modeling_plies):
        modeling_ply.ply_angle = angle
    
    model.update()


# ==============================================================================
# MAPDL SOLVER FUNCTION
# ==============================================================================

def solve_cdb(*, mapdl, cdb_file, workdir, show_plots: bool = False):
    """
    Solve the finite element model using MAPDL and extract results.
    
    This function:
    1. Clears the MAPDL database
    2. Loads the CDB file with updated laminate properties
    3. Runs the static structural analysis
    4. Extracts displacement and strain results
    5. Optionally saves the RST file for post-processing
    
    Parameters
    ----------
    mapdl : pymapdl.Mapdl
        MAPDL solver instance
    cdb_file : pathlib.Path
        Path to the CDB file to solve
    workdir : pathlib.Path
        Working directory for output files
    show_plots : bool
        Whether to display result plots
    
    Returns
    -------
    max_disp_z : float
        Maximum displacement in Z-direction (meters)
    max_strain : float
        Maximum equivalent elastic strain
    max_stress : float
        Maximum equivalent stress (Pa)
    solved : bool
        Whether the solve was successful
    """
    try:
        # Clear previous analysis
        mapdl.clear()
        
        # Read the CDB file
        mapdl.input(str(cdb_file))
        
        # Select all entities for analysis
        mapdl.allsel()
        
        # Optional: Show mesh with boundary conditions
        if show_plots and SHOW_MESH_PLOT:
            mapdl.nplot(plot_bc=True)

        # Enter solution processor
        mapdl.slashsolu()
        
        # Configure solution parameters
        mapdl.nsubst(10, 100, 1)  # Number of substeps: initial=10, max=100, min=1
        
        # Solve the model
        mapdl.solve()

        # Enter post-processing
        mapdl.post1()
        mapdl.set("first")  # Select first load step
        
        # Optional: Show displacement plot
        if show_plots and SHOW_DISPLACEMENT_PLOT:
            mapdl.post_processing.plot_nodal_displacement(magnification=1.0)
        
        # Extract results
        disp_z = mapdl.post_processing.nodal_displacement("Z")
        max_disp_z = max(abs(d) for d in disp_z)  # Absolute max displacement
        
        strain = mapdl.post_processing.nodal_elastic_eqv_strain()
        max_strain = max(strain)
        
        stress = mapdl.post_processing.nodal_eqv_stress()
        max_stress = max(stress)

        # Download the RST file for archiving (optional)
        try:
            rstfile_name = f"{mapdl.jobname}.rst"
            rst_file_local_path = workdir / rstfile_name
            mapdl.download(rstfile_name, str(workdir))
        except:
            pass  # Ignore download errors
        
        return max_disp_z, max_strain, max_stress, True
    
    except Exception as e:
        # Solver failed (e.g., excessive distortion, convergence issues)
        error_msg = str(e)[:60].replace('\n', ' ')
        print(f"    ⚠ Solver failed: {error_msg}...")
        
        # Try to recover MAPDL state for next iteration
        try:
            mapdl.finish()  # Exit current processor
            mapdl.clear()   # Clear the database
        except:
            pass  # Ignore recovery errors
        
        # Return high penalty values to discourage this configuration
        return 1.0, 1.0, 1e12, False


# ==============================================================================
# CONSTRAINT EVALUATION FUNCTION
# ==============================================================================

def evaluate_constraints(max_disp_z: float, max_strain: float) -> tuple:
    """
    Evaluate constraint violations and calculate penalty.
    
    Parameters
    ----------
    max_disp_z : float
        Maximum Z-displacement
    max_strain : float
        Maximum equivalent strain
    
    Returns
    -------
    penalty : float
        Total penalty for constraint violations
    violations : dict
        Dictionary of constraint violation details
    """
    penalty = 0.0
    violations = {
        'displacement': {'violated': False, 'value': max_disp_z, 'limit': MAX_Z_DISPLACEMENT},
        'strain': {'violated': False, 'value': max_strain, 'limit': MAX_STRAIN_LIMIT}
    }
    
    # Check displacement constraint
    if ENABLE_DISPLACEMENT_CONSTRAINT and max_disp_z > MAX_Z_DISPLACEMENT:
        violation = (max_disp_z - MAX_Z_DISPLACEMENT) / MAX_Z_DISPLACEMENT
        penalty += PENALTY_FACTOR * violation ** 2
        violations['displacement']['violated'] = True
    
    # Check strain constraint
    if ENABLE_STRAIN_CONSTRAINT and max_strain > MAX_STRAIN_LIMIT:
        violation = (max_strain - MAX_STRAIN_LIMIT) / MAX_STRAIN_LIMIT
        penalty += PENALTY_FACTOR * violation ** 2
        violations['strain']['violated'] = True
    
    return penalty, violations


# ==============================================================================
# OBJECTIVE FUNCTION
# ==============================================================================

def get_objective_for_parameters(parameters, *, model, mapdl, workdir, 
                                  results_history: dict):
    """
    Calculate the objective function value for given ply angle parameters.
    
    The objective function combines:
    1. Normalized strain (primary objective)
    2. Constraint violation penalties
    3. Optional: Layer count penalty (if MINIMIZE_LAYERS is True)
    
    Parameters
    ----------
    parameters : list
        List of ply angles (degrees)
    model : pyacp.Model
        ACP model instance
    mapdl : pymapdl.Mapdl
        MAPDL solver instance
    workdir : pathlib.Path
        Working directory
    results_history : dict
        Dictionary to store optimization history
    
    Returns
    -------
    objective_value : float
        Combined objective function value (to be minimized)
    """
    # Clamp angles to valid bounds to prevent solver issues
    if USE_BOUNDS:
        parameters = [max(ANGLE_BOUNDS[0], min(ANGLE_BOUNDS[1], p)) for p in parameters]
    
    # Update ply angles in the model
    update_ply_angles(model=model, parameters=parameters)
    
    # Export updated model to CDB format
    cdb_file_path = workdir / "optimization_example.cdb"
    model.export_analysis_model(cdb_file_path)
    
    # Solve and get results
    max_disp_z, max_strain, max_stress, solved = solve_cdb(
        mapdl=mapdl, 
        cdb_file=cdb_file_path, 
        workdir=workdir,
        show_plots=False
    )
    
    # If solver failed, return high penalty
    if not solved:
        penalty = PENALTY_FACTOR * 10  # Very high penalty for failed solves
        objective_value = 100.0 + penalty  # Base high value + penalty
        
        # Store results in history (with failure indicators)
        iteration = len(results_history['objective'])
        results_history['objective'].append(objective_value)
        results_history['strain'].append(max_strain)
        results_history['displacement'].append(max_disp_z)
        results_history['stress'].append(max_stress)
        results_history['angles'].append(list(parameters))
        results_history['feasible'].append(False)
        
        print(f"  Iter {iteration:3d}: Obj={objective_value:8.4f} | SOLVER FAILED | ✗ Infeasible")
        return objective_value
    
    # Evaluate constraints
    penalty, violations = evaluate_constraints(max_disp_z, max_strain)
    
    # Calculate base objective (normalized strain)
    base_objective = max_strain * 100  # Scale to percentage-like value
    
    # Add layer penalty if minimizing layers
    layer_penalty = 0.0
    if MINIMIZE_LAYERS:
        # Penalize based on number of non-zero angle plies (encourages simpler layups)
        active_plies = sum(1 for angle in parameters if abs(angle) > 0.1)
        layer_penalty = active_plies * 0.01  # Small weight for layer count
    
    # Add angle diversity penalty - encourage use of multiple angles (0, ±45, 90)
    diversity_penalty = 0.0
    if ENFORCE_ANGLE_DIVERSITY:
        # Round angles to nearest standard angle for grouping
        def classify_angle(angle):
            """Classify angle into standard groups: 0, ±45, 90, or other."""
            angle = angle % 180  # Normalize to 0-180 range
            if angle > 90:
                angle = 180 - angle
            if abs(angle) < 10:
                return 0
            elif abs(angle - 45) < 10:
                return 45
            elif abs(angle - 90) < 10:
                return 90
            elif abs(angle - 30) < 10:
                return 30
            elif abs(angle - 60) < 10:
                return 60
            else:
                return angle
        
        # Count unique angle groups
        angle_groups = set(classify_angle(a) for a in parameters)
        num_unique = len(angle_groups)
        
        # Penalize if fewer than minimum unique angles
        if num_unique < MIN_UNIQUE_ANGLES:
            diversity_penalty = DIVERSITY_PENALTY_WEIGHT * (MIN_UNIQUE_ANGLES - num_unique) ** 2
        
        # Bonus for having ±45° angles (good for shear resistance)
        has_45_type = any(abs(classify_angle(a) - 45) < 10 for a in parameters)
        if not has_45_type:
            diversity_penalty += DIVERSITY_PENALTY_WEIGHT * 0.5  # Extra penalty for no 45° plies
    
    # Add balance penalty - encourage +θ/-θ pairs
    balance_penalty = 0.0
    if REQUIRE_BALANCED_LAYUP:
        # For each angle, check if its negative counterpart exists
        positive_angles = [a for a in parameters if a > 5]
        negative_angles = [a for a in parameters if a < -5]
        
        # Count unbalanced angles (positive without matching negative)
        unbalanced_count = 0
        for pos in positive_angles:
            if not any(abs(neg + pos) < 10 for neg in negative_angles):
                unbalanced_count += 1
        for neg in negative_angles:
            if not any(abs(pos + neg) < 10 for pos in positive_angles):
                unbalanced_count += 1
        
        balance_penalty = BALANCE_PENALTY_WEIGHT * unbalanced_count * 0.1
    
    # Total objective value
    objective_value = base_objective + penalty + layer_penalty + diversity_penalty + balance_penalty
    
    # Store results in history
    iteration = len(results_history['objective'])
    results_history['objective'].append(objective_value)
    results_history['strain'].append(max_strain)
    results_history['displacement'].append(max_disp_z)
    results_history['stress'].append(max_stress)
    results_history['angles'].append(list(parameters))
    results_history['feasible'].append(not any(v['violated'] for v in violations.values()))
    
    # Print iteration summary
    feasibility = "✓ Feasible" if results_history['feasible'][-1] else "✗ Violated"
    div_info = f"Div={diversity_penalty:.2f}" if ENFORCE_ANGLE_DIVERSITY else ""
    print(f"  Iter {iteration:3d}: Obj={objective_value:8.4f} | "
          f"Strain={max_strain*100:6.3f}% | Disp_Z={max_disp_z:6.4f}m | {div_info} | {feasibility}")
    
    return objective_value


# ==============================================================================
# INITIAL ANALYSIS (TEST RUN)
# ==============================================================================

print("\n" + "=" * 60)
print("INITIAL ANALYSIS")
print("=" * 60)

# Set initial test angles - use quasi-isotropic with ±45° for better starting point
test_angles = [0, 45, -45, 90, 0, 45, -45, 90, 0, 45, -45, 90, 0, 45, -45, 90]
if len(test_angles) != NUM_PLIES:
    test_angles = INITIAL_ANGLES.copy()

update_ply_angles(model=model, parameters=test_angles)

# Export and solve initial configuration
cdb_file_path = workdir / "optimization_example.cdb"
model.export_analysis_model(cdb_file_path)

print(f"\nSolving initial configuration...")
print(f"Initial angles: {test_angles}")

max_disp_z, max_strain, max_stress, solved = solve_cdb(
    mapdl=mapdl, 
    cdb_file=cdb_file_path, 
    workdir=workdir,
    show_plots=True
)

print(f"\nInitial Results:")
print(f"  Max Z-Displacement: {max_disp_z:.6f} m (Limit: {MAX_Z_DISPLACEMENT} m)")
print(f"  Max Strain: {max_strain*100:.4f}% (Limit: {MAX_STRAIN_LIMIT*100:.1f}%)")
print(f"  Max Stress: {max_stress/1e6:.2f} MPa")
print(f"  Solve status: {'✓ Success' if solved else '✗ Failed'}")


# ==============================================================================
# OPTIMIZATION SETUP AND EXECUTION
# ==============================================================================

print("\n" + "=" * 60)
print("OPTIMIZATION")
print("=" * 60)

# Initialize results history dictionary
results_history = {
    'objective': [],
    'strain': [],
    'displacement': [],
    'stress': [],
    'angles': [],
    'feasible': []
}

# Create partial function with fixed arguments
optimization_function = partial(
    get_objective_for_parameters,
    model=model,
    mapdl=mapdl,
    workdir=workdir,
    results_history=results_history,
)

# Test the optimization function with a quasi-isotropic layup
print("\nTesting optimization function with quasi-isotropic layup...")
test_quasi_iso = [0, 45, 90, -45] * (NUM_PLIES // 4) if NUM_PLIES >= 4 else INITIAL_ANGLES
if len(test_quasi_iso) < NUM_PLIES:
    test_quasi_iso.extend([0] * (NUM_PLIES - len(test_quasi_iso)))
test_quasi_iso = test_quasi_iso[:NUM_PLIES]
optimization_function(test_quasi_iso)

# Generate initial simplex based on angle generation mode
print(f"\nGenerating initial simplex using '{ANGLE_GENERATION_MODE}' mode...")
random.seed(42)  # For reproducibility

initial_simplex = generate_initial_simplex(
    num_plies=NUM_PLIES,
    num_vertices=NUM_PLIES + 1,
    amplitude=ANGLE_AMPLITUDE,
    base_point=INITIAL_ANGLES
)

print(f"\nStarting optimization with {OPTIMIZATION_METHOD} method...")
print(f"  Max function evaluations: {MAX_FUNCTION_EVALUATIONS}")
print(f"  Angle tolerance: {ANGLE_TOLERANCE}°")
print(f"  Objective tolerance: {OBJECTIVE_TOLERANCE}")
print(f"  Multi-start enabled: {USE_MULTI_START}")
print("-" * 60)

# Store all optimization results for multi-start
all_results = []
best_result = None
best_objective = float('inf')

opt_start = time.perf_counter()

if USE_MULTI_START:
    # Generate multiple starting points
    starting_points = generate_smart_starting_points(NUM_PLIES, NUM_RANDOM_STARTS + 1)
    starting_points[0] = INITIAL_ANGLES  # First one is the configured initial
    
    for start_idx, start_point in enumerate(starting_points):
        print(f"\n>>> Multi-start run {start_idx + 1}/{len(starting_points)} <<<")
        print(f"    Starting angles: [{', '.join(f'{a:.0f}' for a in start_point[:4])}...]")
        
        # Generate simplex around this starting point
        local_simplex = generate_initial_simplex(
            num_plies=NUM_PLIES,
            num_vertices=NUM_PLIES + 1,
            amplitude=ANGLE_AMPLITUDE,
            base_point=start_point
        )
        
        # Run optimization
        res = minimize(
            optimization_function,
            start_point,
            method=OPTIMIZATION_METHOD,
            options={
                "disp": False,
                "initial_simplex": local_simplex,
                "xatol": ANGLE_TOLERANCE,
                "fatol": OBJECTIVE_TOLERANCE,
                "maxfev": MAX_FUNCTION_EVALUATIONS // (NUM_RANDOM_STARTS + 1),
            },
        )
        
        all_results.append(res)
        if res.fun < best_objective:
            best_objective = res.fun
            best_result = res
            print(f"    ★ New best found! Objective: {res.fun:.4f}")
        else:
            print(f"    Objective: {res.fun:.4f}")
    
    res = best_result
    print(f"\n>>> Best result from multi-start: {best_objective:.4f} <<<")
    
else:
    # Single optimization run
    res = minimize(
        optimization_function,
        INITIAL_ANGLES,
        method=OPTIMIZATION_METHOD,
        options={
            "disp": True,
            "initial_simplex": initial_simplex,
            "xatol": ANGLE_TOLERANCE,
            "fatol": OBJECTIVE_TOLERANCE,
            "maxfev": MAX_FUNCTION_EVALUATIONS,
        },
    )

optimization_wall_time_s = time.perf_counter() - opt_start

print("-" * 60)
print("Optimization completed!")
print(f"  Converged: {res.success}")
print(f"  Total function evaluations: {len(results_history['objective'])}")
print(f"  Final objective value: {res.fun:.4f}")

# ==============================================================================
# VISUALIZATION OF RESULTS
# ==============================================================================

print("\n" + "=" * 60)
print("RESULTS VISUALIZATION")
print("=" * 60)

# ------------------------------------------------------------------------------
# Plot 1: Optimization Progress (Objective Function vs Iteration)
# ------------------------------------------------------------------------------
if SHOW_OPTIMIZATION_PROGRESS and len(results_history['objective']) > 0:
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Optimization Progress', fontsize=16, fontweight='bold')
    
    iterations = range(len(results_history['objective']))
    
    # Subplot 1: Objective Function
    ax1 = axes[0, 0]
    colors = ['green' if f else 'red' for f in results_history['feasible']]
    ax1.scatter(iterations, results_history['objective'], c=colors, alpha=0.7, s=50)
    ax1.plot(results_history['objective'], 'b-', alpha=0.3, linewidth=1)
    ax1.axhline(y=min(results_history['objective']), color='g', linestyle='--', 
                label=f'Best: {min(results_history["objective"]):.4f}', alpha=0.7)
    ax1.set_xlabel('Iteration', fontsize=11)
    ax1.set_ylabel('Objective Value', fontsize=11)
    ax1.set_title('Objective Function Evolution', fontsize=12)
    ax1.legend(loc='upper right')
    ax1.grid(True, alpha=0.3)
    
    # Subplot 2: Strain Evolution
    ax2 = axes[0, 1]
    ax2.plot(results_history['strain'], 'b-o', markersize=4, alpha=0.7)
    ax2.axhline(y=MAX_STRAIN_LIMIT, color='r', linestyle='--', 
                label=f'Limit: {MAX_STRAIN_LIMIT*100:.1f}%', linewidth=2)
    ax2.set_xlabel('Iteration', fontsize=11)
    ax2.set_ylabel('Maximum Strain', fontsize=11)
    ax2.set_title('Strain Evolution', fontsize=12)
    ax2.legend(loc='upper right')
    ax2.grid(True, alpha=0.3)
    
    # Subplot 3: Displacement Evolution
    ax3 = axes[1, 0]
    ax3.plot(results_history['displacement'], 'g-o', markersize=4, alpha=0.7)
    ax3.axhline(y=MAX_Z_DISPLACEMENT, color='r', linestyle='--', 
                label=f'Limit: {MAX_Z_DISPLACEMENT} m', linewidth=2)
    ax3.set_xlabel('Iteration', fontsize=11)
    ax3.set_ylabel('Max Z-Displacement (m)', fontsize=11)
    ax3.set_title('Displacement Evolution', fontsize=12)
    ax3.legend(loc='upper right')
    ax3.grid(True, alpha=0.3)
    
    # Subplot 4: Stress Evolution
    ax4 = axes[1, 1]
    stress_mpa = [s / 1e6 for s in results_history['stress']]
    ax4.plot(stress_mpa, 'm-o', markersize=4, alpha=0.7)
    ax4.set_xlabel('Iteration', fontsize=11)
    ax4.set_ylabel('Max Stress (MPa)', fontsize=11)
    ax4.set_title('Stress Evolution', fontsize=12)
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(workdir / 'optimization_progress.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("  Saved: optimization_progress.png")

# ------------------------------------------------------------------------------
# Plot 2: Final Optimized Ply Orientations (Polar Plot)
# ------------------------------------------------------------------------------
if SHOW_FINAL_PLY_ORIENTATION and (res.success or len(results_history['objective']) >= MAX_FUNCTION_EVALUATIONS):
    # Get best angles from optimization or results history
    if res.success:
        angles_degree = res.x
    else:
        # Find best feasible solution, or best overall if none feasible
        best_idx = np.argmin(results_history['objective'])
        angles_degree = results_history['angles'][best_idx]
    
    fig, ax = plt.subplots(figsize=(12, 10))
    fig.subplots_adjust(right=0.60)
    
    # Draw reference circle
    circle = patches.Circle((0, 0), radius=1, edgecolor="black", 
                            facecolor="none", zorder=10, linewidth=2)
    ax.add_patch(circle)
    
    # Color map for plies
    cmap = plt.cm.get_cmap('tab20', NUM_PLIES)
    
    # Plot each ply's fiber directions
    for i, angle_deg in enumerate(angles_degree):
        angle_rad = np.deg2rad(angle_deg)
        x = np.cos(angle_rad)
        y = np.sin(angle_rad)
        color = cmap(i)
        
        # Primary fiber direction (solid line)
        ax.plot([-x, x], [-y, y], color=color, 
                label=f"Ply {i+1}: {angle_deg:.1f}°", linewidth=2.5)
        
        # Secondary fiber direction for woven material (dashed line)
        angle_ortho = angle_rad + np.pi / 2.0
        x_ortho = np.cos(angle_ortho)
        y_ortho = np.sin(angle_ortho)
        ax.plot([-x_ortho, x_ortho], [-y_ortho, y_ortho], 
                color=color, linestyle='--', linewidth=1.5, alpha=0.6)
        
        # Add angle label
        ax.text(x * 1.12, y * 1.12, f"{angle_deg:.1f}°", 
                ha="center", va="center", color=color, 
                fontsize=9, fontweight='bold')
    
    # Add reference angles
    for ref_angle in [0, 45, 90, 135]:
        ref_rad = np.deg2rad(ref_angle)
        ax.plot([0, np.cos(ref_rad)*1.05], [0, np.sin(ref_rad)*1.05], 
                'k-', alpha=0.2, linewidth=1)
        ax.text(np.cos(ref_rad)*1.2, np.sin(ref_rad)*1.2, f"{ref_angle}°",
                ha='center', va='center', fontsize=10, alpha=0.5)
    
    ax.set_aspect("equal")
    ax.legend(title="Ply Orientations", loc="center left", 
              bbox_to_anchor=(1.05, 0.5), fontsize=9)
    ax.axis("off")
    ax.set_title("Optimized Ply Fiber Orientations\n(Solid: Dir 1, Dashed: Dir 2)", 
                 fontsize=14, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig(workdir / 'ply_orientations.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("  Saved: ply_orientations.png")

# ==============================================================================
# FINAL SUMMARY REPORT
# ==============================================================================

print("\n" + "=" * 60)
print("OPTIMIZATION SUMMARY REPORT")
print("=" * 60)

# Find best solution
best_idx = np.argmin(results_history['objective'])
best_angles = results_history['angles'][best_idx]
best_strain = results_history['strain'][best_idx]
best_disp = results_history['displacement'][best_idx]
best_stress = results_history['stress'][best_idx]
best_feasible = results_history['feasible'][best_idx]

print(f"\n{'CONFIGURATION':=<40}")
print(f"  Number of plies:           {NUM_PLIES}")
print(f"  Ply thickness:             {PLY_THICKNESS * 1000:.3f} mm")
print(f"  Total laminate thickness:  {NUM_PLIES * PLY_THICKNESS * 1000:.3f} mm")
print(f"  Angle generation mode:     {ANGLE_GENERATION_MODE}")
print(f"  Angle amplitude:           {ANGLE_AMPLITUDE}°")

print(f"\n{'OPTIMIZATION STATISTICS':=<40}")
print(f"  Total iterations:          {len(results_history['objective'])}")
print(f"  Feasible solutions:        {sum(results_history['feasible'])}")
print(f"  Convergence status:        {'Yes' if res.success else 'No (max iterations reached)'}")

print(f"\n{'CONSTRAINTS':=<40}")
print(f"  Strain limit:              {MAX_STRAIN_LIMIT * 100:.1f}% ({'Enabled' if ENABLE_STRAIN_CONSTRAINT else 'Disabled'})")
print(f"  Displacement limit:        {MAX_Z_DISPLACEMENT} m ({'Enabled' if ENABLE_DISPLACEMENT_CONSTRAINT else 'Disabled'})")

print(f"\n{'BEST SOLUTION FOUND':=<40}")
print(f"  Iteration:                 {best_idx}")
print(f"  Objective value:           {results_history['objective'][best_idx]:.6f}")
print(f"  Maximum strain:            {best_strain * 100:.4f}% {'✓' if best_strain <= MAX_STRAIN_LIMIT else '✗ VIOLATED'}")
print(f"  Maximum Z-displacement:    {best_disp:.6f} m {'✓' if best_disp <= MAX_Z_DISPLACEMENT else '✗ VIOLATED'}")
print(f"  Maximum stress:            {best_stress / 1e6:.2f} MPa")
print(f"  Feasibility status:        {'✓ All constraints satisfied' if best_feasible else '✗ Constraints violated'}")

print(f"\n{'OPTIMAL PLY ANGLES':=<40}")
for i, angle in enumerate(best_angles):
    print(f"  Ply {i+1:2d}:  {angle:7.2f}°")

print(f"\n{'IMPROVEMENT':=<40}")
# Calculate improvement from worst to best (more meaningful)
initial_obj = results_history['objective'][0]
worst_obj = max(results_history['objective'])
best_obj = min(results_history['objective'])

# Find the initial strain for comparison
initial_strain = results_history['strain'][0]
best_strain_overall = min(results_history['strain'])

# Multiple improvement metrics
improvement_from_initial = (initial_obj - best_obj) / initial_obj * 100 if initial_obj != 0 else 0
improvement_from_worst = (worst_obj - best_obj) / worst_obj * 100 if worst_obj != 0 else 0
strain_improvement = (initial_strain - best_strain_overall) / initial_strain * 100 if initial_strain != 0 else 0

print(f"  Initial objective:         {initial_obj:.4f}")
print(f"  Worst objective:           {worst_obj:.4f}")
print(f"  Best objective:            {best_obj:.4f}")
print(f"  Improvement (from initial): {improvement_from_initial:.1f}%")
print(f"  Improvement (from worst):   {improvement_from_worst:.1f}%")
print(f"  Strain improvement:        {strain_improvement:.1f}%")
print(f"  Initial strain:            {initial_strain*100:.4f}%")
print(f"  Best strain achieved:      {best_strain_overall*100:.4f}%")

# Export results to CSV
results_csv_path = workdir / 'optimization_results.csv'
with open(results_csv_path, 'w') as f:
    f.write("Iteration,Objective,Strain,Displacement_Z,Stress_MPa,Feasible\n")
    for i in range(len(results_history['objective'])):
        f.write(f"{i},{results_history['objective'][i]:.6f},"
                f"{results_history['strain'][i]:.8f},"
                f"{results_history['displacement'][i]:.6f},"
                f"{results_history['stress'][i]/1e6:.2f},"
                f"{results_history['feasible'][i]}\n")
print(f"\n  Results exported to: {results_csv_path}")

# Persist key artifacts to the thesis folder (workdir is temporary and may be deleted).
try:
    from pathlib import Path
    import shutil

    thesis_root = Path(__file__).resolve().parents[1] / "thesis"
    thesis_fig_dir = thesis_root / "figures"
    thesis_results_dir = thesis_root / "results"
    thesis_raw_dir = thesis_results_dir / "raw"

    thesis_fig_dir.mkdir(parents=True, exist_ok=True)
    thesis_results_dir.mkdir(parents=True, exist_ok=True)
    thesis_raw_dir.mkdir(parents=True, exist_ok=True)

    # Copy CSV (useful for debugging and external plotting).
    stable_csv = thesis_results_dir / f"optimization_results_{OPTIMIZATION_METHOD}_seed42.csv"
    shutil.copy2(results_csv_path, stable_csv)
    print(f"  Copied results CSV to: {stable_csv}")

    # Copy any plots that were generated.
    for src_name, dst_name in [
        ("optimization_progress.png", f"fig_mapdl_optimization_progress_{OPTIMIZATION_METHOD}_seed42.png"),
        ("ply_orientations.png", f"fig_mapdl_ply_orientations_{OPTIMIZATION_METHOD}_seed42.png"),
    ]:
        src = Path(workdir) / src_name
        if src.exists():
            dst = thesis_fig_dir / dst_name
            shutil.copy2(src, dst)
            print(f"  Copied figure to: {dst}")
except Exception as e:
    print(f"  (Note) Could not copy thesis artifacts: {e}")

# Optional: export a schema-v1 JSON run log for the paper artifact pipeline.
# This is safe to ignore if you do not use the thesis plotting scripts.
try:
    import json
    from pathlib import Path

    best_so_far = []
    current = float('inf')
    for v in results_history['objective']:
        current = min(current, float(v))
        best_so_far.append(current)

    feasible_rate = []
    feasible_flags = results_history.get("feasible", [])
    if feasible_flags:
        feasible_count = 0
        for i, is_feasible in enumerate(feasible_flags, start=1):
            if is_feasible:
                feasible_count += 1
            feasible_rate.append(feasible_count / i)

    runlog = {
        "schema_version": "v1",
        "meta": {
            "algorithm": str(OPTIMIZATION_METHOD),
            "seed": 42,
            "population": None,
            "g_max": len(best_so_far) - 1,
            "k_validate": None,
            "q_validate": None,
            "wall_time_s": float(optimization_wall_time_s) if optimization_wall_time_s is not None else None,
        },
        "history": {
            "iteration": list(range(len(best_so_far))),
            "best_objective": best_so_far,
            "feasible_rate": feasible_rate,
        },
        "final": {
            "best_objective": float(min(results_history['objective'])) if results_history['objective'] else None,
        },
    }

    runlog_path = Path(workdir) / "runlog_schema_v1.json"
    runlog_path.write_text(json.dumps(runlog, indent=2), encoding="utf-8")
    print(f"  Run log exported to: {runlog_path}")

    thesis_raw_dir = Path(__file__).resolve().parents[1] / "thesis" / "results" / "raw"
    thesis_raw_dir.mkdir(parents=True, exist_ok=True)
    target = thesis_raw_dir / f"run_{OPTIMIZATION_METHOD}_seed42.json"
    target.write_text(json.dumps(runlog, indent=2), encoding="utf-8")
    print(f"  Copied run log to: {target}")
except Exception as e:
    print(f"  (Note) JSON run-log export skipped: {e}")

print("=" * 60)


# ==============================================================================
# CLEANUP
# ==============================================================================

print("\nCleaning up...")
print("  Closing MAPDL server...")
mapdl.exit()
print("  Removing temporary files...")
tmpdir.cleanup()
print("\n✓ Optimization complete!")
print("=" * 60)