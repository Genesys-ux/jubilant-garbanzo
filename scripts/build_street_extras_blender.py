"""
Builds secondary Victorian beveled Bakery townhouse + chamfered granite curbstones + sculpted snow drifts + forged sledgehammer.
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_blender_assets import (
    OUT_DIR,
    TEX_DIR,
    clear_scene,
    make_mat,
    set_smooth_and_uv,
    add_bevel,
    add_box,
    add_cyl,
    export_glb,
)


def build_victorian_bakery():
    clear_scene()
    m_teal = make_mat(
        "BakeryTealWood",
        color=(0.03, 0.16, 0.13, 1.0),
        roughness=0.36,
        coat=0.68,
        img_nor=os.path.join(TEX_DIR, "polyhaven-black_painted_planks", "black_painted_planks_nor_gl_1k.jpg"),
        uv_scale=(1.2, 1.2),
    )
    m_teal_dark = make_mat("BakeryDarkTrim", color=(0.015, 0.09, 0.075, 1.0), roughness=0.35, coat=0.72)
    m_plaster = make_mat(
        "BakeryWarmPlaster",
        color=(0.76, 0.56, 0.36, 1.0),
        roughness=0.88,
        img_diff=os.path.join(TEX_DIR, "polyhaven-cracked_concrete_wall", "cracked_concrete_wall_diff_1k.jpg"),
        img_nor=os.path.join(TEX_DIR, "polyhaven-cracked_concrete_wall", "cracked_concrete_wall_nor_gl_1k.jpg"),
        uv_scale=(0.85, 0.85),
    )
    m_stone = make_mat("BakeryStone", color=(0.68, 0.64, 0.58, 1.0), roughness=0.85)
    m_cream = make_mat("BakeryCream", color=(0.90, 0.87, 0.80, 1.0), roughness=0.45, coat=0.35)
    m_shutter = make_mat("BakeryAmberShutter", color=(0.82, 0.42, 0.04, 1.0), roughness=0.52, coat=0.25)
    m_bread = make_mat("BakeryBreadLoaf", color=(0.72, 0.36, 0.10, 1.0), roughness=0.78, emission=(0.45, 0.20, 0.04, 1.0), emission_strength=0.35)
    m_int_warm = make_mat("BakeryIntWarm", color=(0.32, 0.15, 0.05, 1.0), roughness=0.75, emission=(0.48, 0.22, 0.05, 1.0), emission_strength=0.42)
    m_win_dark = make_mat("BakeryWinDark", color=(0.06, 0.09, 0.14, 1.0), roughness=0.08, metallic=0.25, coat=0.9)
    m_snow = make_mat("BakerySnow", color=(0.93, 0.96, 1.0, 1.0), roughness=0.62)
    m_iron = make_mat("BakeryIron", color=(0.06, 0.065, 0.075, 1.0), roughness=0.42, metallic=0.85)

    # Ground floor recessed bakery bay
    add_box("Bak_Back", (1.6, 6.4, 3.35), (-1.95, 0, 1.675), mat=m_teal, bevel=0.03)
    add_box("Bak_Stall", (1.15, 6.4, 0.68), (-0.56, 0, 0.34), mat=m_teal, bevel=0.025)
    add_box("Bak_Transom", (1.15, 6.4, 0.88), (-0.56, 0, 2.90), mat=m_teal, bevel=0.025)
    add_box("Bak_Fascia", (0.28, 6.46, 0.68), (0.14, 0, 2.98), mat=m_teal_dark, bevel=0.025)
    add_box("Bak_Cornice", (0.44, 6.56, 0.14), (0.22, 0, 3.38), mat=m_teal, bevel=0.028)

    # Interior warm bakery shelves + crusty bread loaves
    add_box("Bak_IntBack", (0.10, 5.6, 1.95), (-0.82, 0, 1.60), mat=m_int_warm, bevel=0.01)
    for s_idx, sz in enumerate([0.95, 1.45, 1.95]):
        add_box(f"Bak_Shelf_{s_idx}", (0.42, 5.4, 0.045), (-0.34, 0, sz), mat=m_int_warm, bevel=0.008)
        for bi in range(9):
            by = -2.2 + bi * 0.55
            bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.12, location=(-0.28, by, sz + 0.09))
            loaf = bpy.context.active_object
            loaf.scale = (0.75, 1.45, 0.65)
            bpy.ops.object.transform_apply(scale=True)
            set_smooth_and_uv(loaf)
            loaf.data.materials.append(m_bread)

    # Pilasters & window mullions
    for py in (-3.05, -1.55, 0.0, 1.55, 3.05):
        add_box(f"Bak_Pil_{py:.2f}", (0.16, 0.16 if abs(py) < 2.8 else 0.24, 2.75), (0.06, py, 1.48), mat=m_teal_dark, bevel=0.018)

    # Upper Warm Plaster Facade + Shuttered Georgian Sash Windows
    add_box("Bak_Upper", (2.8, 6.4, 5.95), (-1.40, 0, 6.32), mat=m_plaster, bevel=0.035, uv_scale=1.5)
    add_box("Bak_RoofCornice", (0.44, 6.56, 0.26), (0.20, 0, 9.32), mat=m_stone, bevel=0.035)
    add_box("Bak_RoofSnow", (0.40, 6.46, 0.10), (0.20, 0, 9.50), mat=m_snow, bevel=0.038)

    for f_idx, wz in enumerate([4.85, 7.38]):
        for w_idx, wy in enumerate([-1.95, 0.05, 2.02]):
            shuttered = (f_idx == 0 and w_idx == 2) or (f_idx == 1 and w_idx == 0)
            add_box(f"BW_Glass_{f_idx}_{w_idx}", (0.04, 1.00, 1.48), (0.01, wy, wz), mat=m_shutter if shuttered else m_win_dark, bevel=0.006)
            add_box(f"BW_FT_{f_idx}_{w_idx}", (0.12, 1.14, 0.09), (0.06, wy, wz + 0.74), mat=m_cream, bevel=0.015)
            add_box(f"BW_FB_{f_idx}_{w_idx}", (0.12, 1.14, 0.09), (0.06, wy, wz - 0.74), mat=m_cream, bevel=0.015)
            for sgn in (-1, 1):
                add_box(f"BW_FS_{f_idx}_{w_idx}_{sgn}", (0.12, 0.09, 1.56), (0.06, wy + sgn * 0.52, wz), mat=m_cream, bevel=0.015)
            if not shuttered:
                add_box(f"BW_MH_{f_idx}_{w_idx}", (0.07, 1.00, 0.05), (0.06, wy, wz), mat=m_cream, bevel=0.01)
                add_box(f"BW_MV_{f_idx}_{w_idx}", (0.06, 0.04, 1.44), (0.05, wy, wz), mat=m_cream, bevel=0.008)
            add_box(f"BW_Lin_{f_idx}_{w_idx}", (0.20, 1.30, 0.16), (0.10, wy, wz + 0.86), mat=m_stone, bevel=0.025)
            add_box(f"BW_Sill_{f_idx}_{w_idx}", (0.26, 1.26, 0.11), (0.12, wy, wz - 0.83), mat=m_stone, bevel=0.022)
            add_box(f"BW_Snow_{f_idx}_{w_idx}", (0.18, 1.16, 0.08), (0.14, wy, wz - 0.74), mat=m_snow, bevel=0.03)

    # Wrought-iron bracket for hanging BAKERY sign
    add_cyl("Bak_BracketBar", 0.025, 1.15, (0.58, -1.80, 3.82), rot=(0, math.pi / 2, 0), verts=12, mat=m_iron, bevel=0.004)
    add_cyl("Bak_BracketBrace", 0.018, 0.72, (0.35, -1.80, 3.55), rot=(0, 0.78, 0), verts=10, mat=m_iron, bevel=0.003)

    export_glb("victorian_bakery.glb")


def build_curb_and_rubble():
    clear_scene()
    m_curb = make_mat(
        "GraniteCurb",
        color=(0.56, 0.53, 0.50, 1.0),
        roughness=0.78,
        img_diff=os.path.join(TEX_DIR, "polyhaven-cracked_concrete_wall", "cracked_concrete_wall_diff_1k.jpg"),
        img_nor=os.path.join(TEX_DIR, "polyhaven-cracked_concrete_wall", "cracked_concrete_wall_nor_gl_1k.jpg"),
        uv_scale=(0.8, 0.8),
    )
    m_snow = make_mat(
        "GutterSnow",
        color=(0.91, 0.94, 0.98, 1.0),
        roughness=0.58,
        img_nor=os.path.join(TEX_DIR, "polyhaven-snow_02", "snow_02_nor_gl_1k.jpg"),
        uv_scale=(1.5, 1.5),
    )

    # 28 individual chamfered granite curbstones with subtle organic irregularity along sidewalk edge!
    # Blender Y spans -6..+24 (Three.js Z = +6..-24)
    for i in range(30):
        cy = -5.5 + i * 1.02
        jitter_z = noise.noise(Vector((i * 1.3, 0.5, 0.2))) * 0.008
        add_box(f"CurbBlock_{i}", (0.20, 0.99, 0.16), (-0.09, cy, 0.078 + jitter_z), mat=m_curb, bevel=0.022, segs=3)

    # Continuous organic wind-blown slush/snow bank ribbon nestled tightly into the curb gutter (no pancake blobs!)
    bm = bmesh.new()
    segs_y = 90
    segs_x = 8
    verts_grid = []
    for iy in range(segs_y + 1):
        y = -5.8 + (iy / segs_y) * 30.5
        row = []
        # Natural wavering width (0.18..0.44m) along road gutter
        w_n = abs(noise.noise(Vector((0.7, y * 0.42, 0.2))))
        bank_w = 0.20 + w_n * 0.26
        for ix in range(segs_x + 1):
            u = ix / segs_x  # 0 right against curb face (x=0.0) -> 1 feathered into cobblestone road
            x = -0.01 + u * bank_w
            # Sloped cross-section highest against curb, smoothly feathering to 0 onto road!
            slope_profile = math.pow(1.0 - u, 1.65)
            h_n = noise.noise(Vector((x * 4.5, y * 1.1, 0.9))) * 0.025
            z = max(0.001, slope_profile * (0.075 + w_n * 0.045) + h_n * slope_profile)
            if ix == segs_x:
                z = 0.001
            row.append(bm.verts.new((x, y, z)))
        verts_grid.append(row)
    for iy in range(segs_y):
        for ix in range(segs_x):
            v1 = verts_grid[iy][ix]
            v2 = verts_grid[iy][ix + 1]
            v3 = verts_grid[iy + 1][ix + 1]
            v4 = verts_grid[iy + 1][ix]
            bm.faces.new((v1, v2, v3, v4))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    smesh = bpy.data.meshes.new("GutterSnowRibbonMesh")
    bm.to_mesh(smesh)
    bm.free()
    ribbon = bpy.data.objects.new("GutterSnowRibbon", smesh)
    bpy.context.collection.objects.link(ribbon)
    set_smooth_and_uv(ribbon, 1.2)
    # Slightly weathered matte winter snow (no glowing white!)
    m_snow_matte = make_mat(
        "GutterSnowMatte",
        color=(0.76, 0.81, 0.88, 1.0),
        roughness=0.82,
        img_nor=os.path.join(TEX_DIR, "polyhaven-snow_02", "snow_02_nor_gl_1k.jpg"),
        uv_scale=(1.5, 1.5),
    )
    ribbon.data.materials.append(m_snow_matte)

    export_glb("curb_and_snow.glb")


if __name__ == "__main__":
    build_victorian_bakery()
    build_curb_and_rubble()
    print("=== STREET EXTRAS BUILT ===")
