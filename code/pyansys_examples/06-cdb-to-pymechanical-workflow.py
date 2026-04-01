# Copyright (C) 2022 - 2025 ANSYS, Inc. and/or its affiliates.
# SPDX-License-Identifier: MIT

"""
CDB to PyMechanical shell workflow (Student Version - Without DPF Composites)
==============================================================================

This example shows how to define a composite lay-up in PyACP based on a mesh
from a CDB file, import the model into PyMechanical for defining the load and
boundary conditions. DPF Composites functionality has been removed as it's not
available in ANSYS Student version.
"""

# Import modules
from concurrent.futures import ThreadPoolExecutor
import pathlib
import tempfile
import textwrap
import os

# Set ANSYS environment variables
os.environ.setdefault('AWP_ROOT252', r'C:\Program Files\ANSYS Inc\ANSYS Student\v252')

# Import PyACP, PyMechanical, and PyMAPDL
import ansys.acp.core as pyacp
from ansys.acp.core.extras import set_plot_theme
from ansys.acp.core.extras import example_helpers
import ansys.mechanical.core as pymechanical
import ansys.mapdl.core as pymapdl

# Set plot theme
set_plot_theme()

# Start the ACP, Mechanical, and MAPDL servers in parallel
print("Starting ANSYS services...")
with ThreadPoolExecutor() as executor:
    futures = [
        executor.submit(pyacp.launch_acp),
        executor.submit(pymechanical.launch_mechanical, batch=True),
        executor.submit(pymapdl.launch_mapdl),
    ]
    acp, mechanical, mapdl = (fut.result() for fut in futures)

print(f"ACP initialized: {acp}")
print(f"Mechanical initialized: {mechanical}")
print(f"MAPDL initialized: {mapdl}")

# Get example input files
print("\nSetting up working directory...")
working_dir = tempfile.TemporaryDirectory()
working_dir_path = pathlib.Path(working_dir.name)
input_file_dat = example_helpers.get_example_file(
    example_helpers.ExampleKeys.BASIC_FLAT_PLATE_DAT, working_dir_path
)

# Convert the DAT file to a CDB file
print("Converting DAT to CDB format...")
mapdl.clear()
mapdl.input(str(input_file_dat))
input_file_cdb = working_dir_path / "model.cdb"
mapdl.cdwrite(fname="model", ext="cdb")
mapdl.download("model.cdb", working_dir_path)
mapdl.exit()

# Set up the ACP model
print("\nImporting model into ACP...")
model = acp.import_model(path=input_file_cdb, format="ansys:cdb", unit_system="MKS")
print(f"Model unit system: {model.unit_system}")

# Visualize the loaded mesh
print("Visualizing mesh...")
mesh = model.mesh.to_pyvista()
mesh.plot(show_edges=True)

# Define the composite lay-up
print("\nDefining composite materials...")
engineering_constants = (
    pyacp.material_property_sets.ConstantEngineeringConstants.from_orthotropic_constants(
        E1=5e10, E2=1e10, E3=1e10, nu12=0.28, nu13=0.28, nu23=0.3, G12=5e9, G23=4e9, G31=4e9
    )
)

strain_limit = 0.01
strain_limits = pyacp.material_property_sets.ConstantStrainLimits.from_orthotropic_constants(
    eXc=-strain_limit,
    eYc=-strain_limit,
    eZc=-strain_limit,
    eXt=strain_limit,
    eYt=strain_limit,
    eZt=strain_limit,
    eSxy=strain_limit,
    eSyz=strain_limit,
    eSxz=strain_limit,
)

ud_material = model.create_material(
    name="UD",
    ply_type=pyacp.PlyType.REGULAR,
    engineering_constants=engineering_constants,
    strain_limits=strain_limits,
)

fabric = model.create_fabric(name="UD", material=ud_material, thickness=1e-4)

# Define a rosette and oriented selection set
print("Setting up orientation...")
rosette = model.create_rosette(origin=(0.0, 0.0, 0.0), dir1=(1.0, 0.0, 0.0), dir2=(0.0, 0.0, 1.0))

oss = model.create_oriented_selection_set(
    name="oss",
    orientation_point=(0.0, 0.0, 0.0),
    orientation_direction=(0.0, 1.0, 0),
    element_sets=[model.element_sets["All_Elements"]],
    rosettes=[rosette],
)

model.update()

# Plot the orientation
plotter = pyacp.get_directions_plotter(model=model, components=[oss.elemental_data.orientation])
plotter.show()

# Create various plies with different angles
print("Creating composite plies...")
modeling_group = model.create_modeling_group(name="modeling_group")
angles = [0, 45, -45, 45, -45, 0]
for idx, angle in enumerate(angles):
    modeling_group.create_modeling_ply(
        name=f"ply_{idx}_{angle}_{fabric.name}",
        ply_angle=angle,
        ply_material=fabric,
        oriented_selection_sets=[oss],
    )

model.update()

# Show the fiber directions of a specific ply
print("Visualizing fiber directions...")
modeling_ply = model.modeling_groups["modeling_group"].modeling_plies["ply_4_-45_UD"]

fiber_direction = modeling_ply.elemental_data.fiber_direction
assert fiber_direction is not None
plotter = pyacp.get_directions_plotter(
    model=model,
    components=[fiber_direction],
)
plotter.show()

# Print the model tree
print("\nModel tree:")
pyacp.print_model(model)

# Save the ACP model
print("\nExporting ACP model files...")
cdb_filename = "model.cdb"
composite_definitions_h5_filename = "ACPCompositeDefinitions.h5"
matml_filename = "materials.xml"

model.export_analysis_model(working_dir_path / cdb_filename)
model.export_shell_composite_definitions(working_dir_path / composite_definitions_h5_filename)
model.export_materials(working_dir_path / matml_filename)

# Import mesh, materials and plies into Mechanical
print("\nImporting data into Mechanical...")
pyacp.mechanical_integration_helpers.import_acp_mesh_from_cdb(
    mechanical=mechanical, cdb_path=working_dir_path / cdb_filename
)

# Import materials into Mechanical
mechanical.run_python_script(f"Model.Materials.Import({str(working_dir_path / matml_filename)!r})")

# Import plies into Mechanical
pyacp.mechanical_integration_helpers.import_acp_composite_definitions(
    mechanical=mechanical, path=working_dir_path / composite_definitions_h5_filename
)

# Set boundary condition and solve
print("\nSetting up analysis in Mechanical...")
mechanical.run_python_script(
    textwrap.dedent(
        """\
        front_edge = Model.AddNamedSelection()
        front_edge.Name = "Front Edge"
        front_edge.ScopingMethod = GeometryDefineByType.Worksheet

        front_edge.GenerationCriteria.Add(None)
        front_edge.GenerationCriteria[0].EntityType = SelectionType.GeoEdge
        front_edge.GenerationCriteria[0].Criterion = SelectionCriterionType.LocationX
        front_edge.GenerationCriteria[0].Operator = SelectionOperatorType.Largest
        front_edge.Generate()

        back_edge = Model.AddNamedSelection()
        back_edge.Name = "Back Edge"
        back_edge.ScopingMethod = GeometryDefineByType.Worksheet

        back_edge.GenerationCriteria.Add(None)
        back_edge.GenerationCriteria[0].EntityType = SelectionType.GeoEdge
        back_edge.GenerationCriteria[0].Criterion = SelectionCriterionType.LocationX
        back_edge.GenerationCriteria[0].Operator = SelectionOperatorType.Smallest
        back_edge.Generate()

        analysis = Model.AddStaticStructuralAnalysis()

        fixed_support = analysis.AddFixedSupport()
        fixed_support.Location = back_edge

        force = analysis.AddForce()
        force.DefineBy = LoadDefineBy.Components
        force.XComponent.Output.SetDiscreteValue(0, Quantity(100, "N"))
        force.Location = front_edge

        analysis.Solution.Solve(True)
        """
    )
)

print("\nAnalysis complete!")
print("Results can be viewed in Mechanical.")

# Get result files
rst_file = [filename for filename in mechanical.list_files() if filename.endswith(".rst")][0]
print(f"\nResult file: {rst_file}")

print("\nNote: Post-processing with PyDPF Composites is not available in ANSYS Student version.")
print("View results directly in Mechanical for stress, strain, and deformation analysis.")

# Cleanup
print("\nCleaning up...")
working_dir.cleanup()
print("Done!")