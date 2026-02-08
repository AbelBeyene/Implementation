#!/usr/bin/env python3
"""
Generate simple geometric STL files for testing the converter.
"""
import trimesh
import os

# Create test_files directory
os.makedirs('test_files', exist_ok=True)

# 1. Simple Cube
cube = trimesh.creation.box(extents=[10, 10, 10])
cube.export('test_files/cube_10x10x10.stl')
print("✓ Created cube_10x10x10.stl")

# 2. Cylinder
cylinder = trimesh.creation.cylinder(radius=5, height=20, sections=32)
cylinder.export('test_files/cylinder_r5_h20.stl')
print("✓ Created cylinder_r5_h20.stl")

# 3. Sphere
sphere = trimesh.creation.icosphere(subdivisions=3, radius=7)
sphere.export('test_files/sphere_r7.stl')
print("✓ Created sphere_r7.stl")

# 4. Cone
cone = trimesh.creation.cone(radius=6, height=15, sections=32)
cone.export('test_files/cone_r6_h15.stl')
print("✓ Created cone_r6_h15.stl")

# 5. Torus
torus = trimesh.creation.torus(major_radius=8, minor_radius=2, sections=32)
torus.export('test_files/torus_r8_r2.stl')
print("✓ Created torus_r8_r2.stl")

print("\n✅ All test files generated in test_files/")
print("You can now upload these to test the converter!")
