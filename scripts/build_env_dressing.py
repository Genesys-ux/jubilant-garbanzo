"""
Builds:
  1. public/models/studio/iceberg_sculpt.glb (V2: Sharp craggy asymmetric glacier peak + terraced crystalline underwater cliff body matching ref_05_iceberg.png!)
  2. public/models/studio/street_set_dressing.glb (Realistic Victorian T-junction background terrace + clock spire, branching bare winter trees, cast-iron storm-drain grates, British red pillar postbox, wooden market produce crates, Victorian trash bin, winter evergreen hanging baskets!)
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix, noise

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


def build_realistic_iceberg():
    clear_scene()
    m_tip = make_mat(
        "IcebergSnowCrisp",
        color=(0.86, 0.91, 0.96, 1.0),
        roughness=0.62,
        coat=0.12,
        img_nor=os.path.join(TEX_DIR, "polyhaven-snow_02", "snow_02_nor_gl_1k.jpg"),
        uv_scale=(2.5, 2.5),
    )
    m_sub = make_mat(
        "IcebergDeepGlacier",
        color=(0.14, 0.78, 0.95, 1.0),
        roughness=0.38,
        coat=0.15,
        emission=(0.04, 0.42, 0.58, 1.0),
        emission_strength=0.38,
    )

    # 1. SHARP ASYMMETRIC CRAGGY ALPINE PEAK (above waterline, narrower so open sky & sea frame both sides!)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0, location=(0, 0, 0))
    tip = bpy.context.active_object
    tip.name = "Iceberg_Tip"
    for v in tip.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Map sphere into asymmetric craggy ridge peak sitting on wide snowy skirt (z = -0.18..+1.78)
        if z < 0:
            # Flat submerged transition skirt below waterline
            z = z * 0.22
            x *= 1.58
            y *= 1.22
        else:
            # Sharp tapering glacier peak with secondary shoulder ridge on the left!
            t = z  # 0..1
            taper = math.pow(1.0 - t * 0.86, 1.15)
            x = x * 1.58 * taper + t * 0.16  # slight asymmetric lean like ref_05!
            y = y * 1.18 * taper
            # Add sharp pyramidal spine ridges
            ang = math.atan2(y, x)
            spine = 1.0 + 0.24 * abs(math.cos(ang * 1.5 - 0.3)) + 0.14 * math.sin(ang * 4.0)
            x *= spine
            y *= spine
            z = math.pow(t, 1.25) * 1.72
            # Secondary left shoulder peak
            shoulder = math.exp(-(((x + 0.65) / 0.55) ** 2 + (y / 0.55) ** 2))
            z += shoulder * 0.42 * (1.0 - t * 0.5)

        p = Vector((x, y, z))
        # Sharp planar fractured snow/ice facets (ridged multifractal!)
        f1 = 1.0 - abs(noise.noise(p * 1.65 + Vector((1.2, 3.7, 0.5))))
        f2 = 1.0 - abs(noise.noise(p * 3.8 + Vector((4.1, 0.8, 2.9))))
        f3 = noise.noise(p * 7.5 + Vector((2.2, 5.1, 1.1)))
        disp = (f1 ** 2.2) * 0.32 + (f2 ** 2.4) * 0.13 + f3 * 0.045
        radial = Vector((x, y, 0))
        if radial.length > 0.02:
            radial.normalize()
            x += radial.x * disp * 0.65
            y += radial.y * disp * 0.65
        if z > 0.05:
            z += disp * 0.42
        v.co = Vector((x, y, z))

    # Crisp glacial rock/ice shading (preserve faceted edges via edge-split feel while keeping smooth detail)
    set_smooth_and_uv(tip, 1.8)
    tip.data.materials.append(m_tip)

    # 2. TERRACED CRYSTALLINE UNDERWATER ICE MASS (taller than wide, ~62% frame width, sculpted vertical ledges!)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0, location=(0, 0, 0))
    sub = bpy.context.active_object
    sub.name = "Iceberg_Submerged"
    for v in sub.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Map z (-1..+1) -> underwater depth (-4.85..+0.02)
        u = (z + 1.0) * 0.5  # 0 = deep keel -> 1 = waterline
        depth_z = -4.85 + u * 4.87

        # Classic iceberg underwater profile: broad overhanging upper shelf -> dramatic pinched waist -> lower knob -> deep keel!
        if u > 0.94:
            # Flat top cap just under waterline
            r_prof = 1.72 * ((1.0 - u) / 0.06 * 0.25 + 0.75)
        else:
            waist_pinch = 1.0 - 0.18 * math.exp(-(((u - 0.36) / 0.12) ** 2))
            lower_bulge = 1.0 + 0.14 * math.exp(-(((u - 0.22) / 0.11) ** 2))
            r_prof = (0.34 + 1.48 * math.pow(u, 0.52)) * waist_pinch * lower_bulge

        ang = math.atan2(y, x)
        # Angular faceted ice cliff lobes
        cliff_lobe = 1.0 + 0.16 * math.cos(ang * 3.0 + 0.6) + 0.12 * math.sin(ang * 5.0 - u * 3.0)
        x = x * r_prof * cliff_lobe * 0.96 + (1.0 - u) * 0.18
        y = y * r_prof * cliff_lobe * 0.78

        p = Vector((x, y, depth_z))
        # Deep vertical ice fluting + horizontal terraced fractures (matches sculpted underwater cliffs in ref_05!)
        flute = 1.0 - abs(noise.noise(Vector((x * 1.4, y * 1.4, depth_z * 0.48)) + Vector((3.1, 1.7, 5.2))))
        terrace = 1.0 - abs(noise.noise(p * 2.1 + Vector((6.2, 2.4, 1.3))))
        micro = noise.noise(p * 4.8 + Vector((0.8, 7.1, 3.3)))
        carve = (flute ** 1.8) * 0.44 + (terrace ** 2.2) * 0.22 + micro * 0.07
        radial = Vector((x, y, 0))
        if radial.length > 0.02:
            radial.normalize()
            x += radial.x * carve * 0.68
            y += radial.y * carve * 0.68
        v.co = Vector((x, y, depth_z))

    set_smooth_and_uv(sub, 2.6)
    sub.data.materials.append(m_sub)

    export_glb("iceberg_sculpt.glb")


def add_branching_tree(base_loc, seed_offset, mat_bark, mat_snow):
    """Build a realistic branching bare winter deciduous tree using tapered bmesh cylinders."""
    parts = []
    # Main trunk slightly leaning
    trunk_h = 3.2 + (seed_offset % 3) * 0.35
    trunk = add_cyl(
        f"Tree_Trunk_{seed_offset}", 0.11, trunk_h,
        (base_loc[0], base_loc[1], base_loc[2] + trunk_h * 0.5),
        rot=(0.04 * math.sin(seed_offset), 0.05 * math.cos(seed_offset), 0),
        verts=10, mat=mat_bark, bevel=0.005
    )
    parts.append(trunk)

    # Primary & secondary limbs fanning organically upward into winter crown
    top_z = base_loc[2] + trunk_h * 0.85
    for bi in range(6):
        ang = (bi / 6.0) * math.tau + seed_offset * 0.7
        tilt = 0.42 + (bi % 3) * 0.18
        blen = 1.45 + (bi % 2) * 0.45
        bx = base_loc[0] + math.cos(ang) * blen * 0.38
        by = base_loc[1] + math.sin(ang) * blen * 0.38
        bz = top_z + blen * 0.40 - (bi % 2) * 0.35
        br = add_cyl(
            f"Tree_Br_{seed_offset}_{bi}", 0.042, blen,
            (bx, by, bz),
            rot=(-math.sin(ang) * tilt, math.cos(ang) * tilt, 0),
            verts=8, mat=mat_bark, bevel=0.002
        )
        parts.append(br)
        # Twigs sprouting off primary limbs
        for ti in range(2):
            tang = ang + (0.55 if ti == 0 else -0.55)
            tlen = 0.85 + ti * 0.2
            tx = bx + math.cos(tang) * tlen * 0.42
            ty = by + math.sin(tang) * tlen * 0.42
            tz = bz + tlen * 0.45
            tw = add_cyl(
                f"Tree_Twig_{seed_offset}_{bi}_{ti}", 0.018, tlen,
                (tx, ty, tz),
                rot=(-math.sin(tang) * 0.58, math.cos(tang) * 0.58, 0),
                verts=6, mat=mat_bark, bevel=0.0
            )
            parts.append(tw)

    # Small snow mound around tree base grate
    add_box(f"Tree_Grate_{seed_offset}", (0.72, 0.72, 0.04), (base_loc[0], base_loc[1], base_loc[2] + 0.02), mat=mat_bark, bevel=0.01)
    add_box(f"Tree_Snow_{seed_offset}", (0.52, 0.52, 0.06), (base_loc[0] + 0.05, base_loc[1], base_loc[2] + 0.05), mat=mat_snow, bevel=0.025)
    return parts


def build_street_set_dressing():
    """
    Rich Victorian high-street set dressing & realistic distant T-junction background architecture!
    Note: Blender (X, Y, Z) -> Three.js (X, Z, -Y), so Three.js Z = -Blender Y!
    """
    clear_scene()

    m_brick1 = make_mat(
        "BgBrickWarm", color=(0.74, 0.30, 0.16, 1.0), roughness=0.88,
        img_diff=os.path.join(TEX_DIR, "polyhaven-red_brick", "red_brick_diff_1k.jpg"),
        img_nor=os.path.join(TEX_DIR, "polyhaven-red_brick", "red_brick_nor_gl_1k.jpg"),
        uv_scale=(1.2, 1.2),
    )
    m_sandstone = make_mat(
        "BgSandstone", color=(0.78, 0.65, 0.50, 1.0), roughness=0.86,
        img_diff=os.path.join(TEX_DIR, "polyhaven-cracked_concrete_wall", "cracked_concrete_wall_diff_1k.jpg"),
        uv_scale=(1.0, 1.0),
    )
    m_stone = make_mat("BgStoneTrim", color=(0.72, 0.68, 0.62, 1.0), roughness=0.85)
    m_slate = make_mat("BgRoofSlate", color=(0.18, 0.21, 0.28, 1.0), roughness=0.78)
    m_snow = make_mat("BgSnow", color=(0.90, 0.94, 0.98, 1.0), roughness=0.68)
    m_win_lit = make_mat("BgWinLit", color=(0.98, 0.78, 0.38, 1.0), roughness=0.25, emission=(0.96, 0.68, 0.22, 1.0), emission_strength=0.68)
    m_win_dark = make_mat("BgWinDark", color=(0.12, 0.17, 0.26, 1.0), roughness=0.14, coat=0.8)
    m_cream = make_mat("BgCreamFrame", color=(0.90, 0.87, 0.80, 1.0), roughness=0.52)
    m_iron = make_mat("SetCastIron", color=(0.06, 0.068, 0.08, 1.0), roughness=0.42, metallic=0.86)
    m_bark = make_mat("WinterTreeBark", color=(0.14, 0.10, 0.08, 1.0), roughness=0.92)
    m_postred = make_mat("RoyalMailRed", color=(0.68, 0.035, 0.035, 1.0), roughness=0.28, coat=0.78)
    m_crate = make_mat("MarketCrateWood", color=(0.48, 0.30, 0.14, 1.0), roughness=0.82)
    m_apple = make_mat("CrateAppleRed", color=(0.76, 0.06, 0.05, 1.0), roughness=0.28, coat=0.7)
    m_orange = make_mat("CrateOrange", color=(0.92, 0.34, 0.02, 1.0), roughness=0.35, coat=0.5)
    m_ivy = make_mat("WinterEvergreen", color=(0.06, 0.22, 0.08, 1.0), roughness=0.76)

    # =========================================================================
    # 1. REALISTIC DISTANT VICTORIAN T-JUNCTION TERRACE + CLOCK SPIRE (Three.js Z = -36..-39 -> Blender Y = +36..+39!)
    # =========================================================================
    terrace_specs = [
        # (centerX, widthX, heightZ, mat_wall, shop_col)
        (-6.2, 7.6, 10.2, m_brick1, (0.06, 0.20, 0.14, 1.0)),
        (1.6, 8.2, 11.4, m_sandstone, (0.28, 0.10, 0.10, 1.0)),
        (9.4, 7.6, 9.8, m_brick1, (0.08, 0.16, 0.26, 1.0)),
    ]
    for tidx, (bx, bw, bh, wall_mat, shop_rgba) in enumerate(terrace_specs):
        by = 37.8  # Blender +Y = 37.8 => Three.js Z = -37.8 (faces -Y / Three.js +Z toward camera!)
        m_sh = make_mat(f"BgShop_{tidx}", color=shop_rgba, roughness=0.45, coat=0.4)
        # Ground shopfront + cornice
        add_box(f"BgBld_Shop_{tidx}", (bw - 0.06, 3.6, 3.2), (bx, by, 1.6), mat=m_sh, bevel=0.04)
        add_box(f"BgBld_ShopCorn_{tidx}", (bw + 0.1, 3.9, 0.24), (bx, by - 0.15, 3.25), mat=m_stone, bevel=0.03)
        # Upper textured facade
        add_box(f"BgBld_Upper_{tidx}", (bw - 0.06, 3.6, bh - 3.2), (bx, by, 3.2 + (bh - 3.2) * 0.5), mat=wall_mat, bevel=0.04, uv_scale=2.2)
        # Roof cornice + pitched slate roof + snow blanket + brick chimney!
        add_box(f"BgBld_Cornice_{tidx}", (bw + 0.2, 4.1, 0.34), (bx, by - 0.15, bh + 0.12), mat=m_stone, bevel=0.04)
        add_box(f"BgBld_Roof_{tidx}", (bw + 0.1, 4.4, 0.35), (bx, by + 0.2, bh + 1.15), rot=(0.42, 0, 0), mat=m_slate, bevel=0.04)
        add_box(f"BgBld_RoofSnow_{tidx}", (bw, 4.1, 0.18), (bx, by + 0.1, bh + 1.35), rot=(0.42, 0, 0), mat=m_snow, bevel=0.05)
        add_box(f"BgBld_Chim_{tidx}", (1.05, 0.9, 2.2), (bx + 1.8, by + 0.8, bh + 2.1), mat=m_brick1, bevel=0.04)
        # Recessed beveled sash windows across 2nd & 3rd floors (facing -Y toward street!)
        for fz in (5.0, 7.8):
            for wi in range(3):
                wx = bx - bw * 0.32 + wi * (bw * 0.32)
                lit = (tidx + wi + int(fz)) % 2 == 0
                add_box(f"BgW_Pane_{tidx}_{fz}_{wi}", (1.15, 0.06, 1.65), (wx, by - 1.82, fz), mat=m_win_lit if lit else m_win_dark, bevel=0.01)
                add_box(f"BgW_FrameT_{tidx}_{fz}_{wi}", (1.36, 0.18, 0.18), (wx, by - 1.86, fz + 0.90), mat=m_stone, bevel=0.025)
                add_box(f"BgW_FrameB_{tidx}_{fz}_{wi}", (1.34, 0.24, 0.14), (wx, by - 1.88, fz - 0.88), mat=m_stone, bevel=0.025)
                add_box(f"BgW_Snow_{tidx}_{fz}_{wi}", (1.22, 0.18, 0.09), (wx, by - 1.90, fz - 0.78), mat=m_snow, bevel=0.03)
                # Window cross muntins
                add_box(f"BgW_MH_{tidx}_{fz}_{wi}", (1.16, 0.09, 0.06), (wx, by - 1.84, fz), mat=m_cream, bevel=0.01)
                add_box(f"BgW_MV_{tidx}_{fz}_{wi}", (0.06, 0.09, 1.64), (wx, by - 1.84, fz), mat=m_cream, bevel=0.01)
        # Ground-floor glowing arched shop windows
        for wi in (-1, 1):
            add_box(f"BgShopW_{tidx}_{wi}", (2.1, 0.08, 1.75), (bx + wi * 1.85, by - 1.82, 1.62), mat=m_win_lit, bevel=0.015)

    # Charming Distant Victorian Stone Clock Tower Spire rising above center terrace!
    add_box("Spire_Tower", (3.2, 3.2, 6.2), (1.6, 40.5, 13.8), mat=m_sandstone, bevel=0.06)
    add_cyl("Spire_ClockFace", 0.82, 0.12, (1.6, 38.86, 15.2), rot=(math.pi / 2, 0, 0), verts=24, mat=m_win_lit, bevel=0.02)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.4, radius2=0.08, depth=4.6, location=(1.6, 40.5, 19.2), rotation=(0, 0, math.pi / 4))
    spire_roof = bpy.context.active_object
    spire_roof.name = "Spire_Roof"
    set_smooth_and_uv(spire_roof)
    spire_roof.data.materials.append(m_slate)

    # =========================================================================
    # 2. SCULPTED BARE WINTER DECIDUOUS TREES (framing midground & distant high street like ref_02!)
    # =========================================================================
    # Placed safely on sidewalk / distant plaza so ZERO clipping with bollards or truck!
    add_branching_tree((-1.85, 11.2, 0.14), 1, m_bark, m_snow)   # Three.js Z = -11.2 (behind Bakery!)
    add_branching_tree((-1.95, 22.8, 0.14), 2, m_bark, m_snow)   # Three.js Z = -22.8
    add_branching_tree((5.75, 14.5, 0.14), 3, m_bark, m_snow)    # Three.js Z = -14.5 (opposite side)
    add_branching_tree((5.65, 27.5, 0.14), 4, m_bark, m_snow)    # Three.js Z = -27.5

    # =========================================================================
    # 3. FOREGROUND & MIDGROUND STREET SET DRESSING (ANTI-CLIPPING COORDINATES!)
    # =========================================================================
    # a) Classic British Red Cast-Iron Pillar Postbox (seated cleanly at Bakery corner, x=-2.75, Three.js Z=-4.2 => Blender Y=+4.2)
    pb_x, pb_y = -2.72, 4.15
    add_cyl("Postbox_Base", 0.24, 0.22, (pb_x, pb_y, 0.14 + 0.11), verts=24, mat=m_iron, bevel=0.015)
    add_cyl("Postbox_Body", 0.21, 1.12, (pb_x, pb_y, 0.14 + 0.72), verts=24, mat=m_postred, bevel=0.015)
    add_cyl("Postbox_Collar", 0.25, 0.08, (pb_x, pb_y, 0.14 + 1.28), verts=24, mat=m_postred, bevel=0.015)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.225, location=(pb_x, pb_y, 0.14 + 1.32))
    cap = bpy.context.active_object
    cap.scale = (1.0, 1.0, 0.55)
    bpy.ops.object.transform_apply(scale=True)
    set_smooth_and_uv(cap)
    cap.data.materials.append(m_postred)
    add_box("Postbox_Slot", (0.06, 0.18, 0.045), (pb_x + 0.20, pb_y, 0.14 + 1.08), mat=m_iron, bevel=0.008)
    add_box("Postbox_Snow", (0.28, 0.28, 0.06), (pb_x, pb_y, 0.14 + 1.44), mat=m_snow, bevel=0.028)

    # b) Cast-Iron Street Storm-Drain Grates seated flush in cobblestone gutter (x = +0.58, Three.js Z = +3.2, -3.6, -10.2)
    for gi, gy in enumerate([-3.2, 3.6, 10.2]):
        add_box(f"Drain_Frame_{gi}", (0.44, 0.62, 0.025), (0.58, gy, 0.006), mat=m_iron, bevel=0.005)
        for si in range(6):
            sy = gy - 0.22 + si * 0.088
            add_box(f"Drain_Bar_{gi}_{si}", (0.36, 0.026, 0.032), (0.58, sy, 0.010), mat=m_iron, bevel=0.004)

    # c) Cast-Iron Victorian Trash Bin tucked beside shop wall (x = -2.85, Three.js Z = -8.6 => Blender Y = +8.6)
    add_cyl("Bin_Body", 0.22, 0.86, (-2.85, 8.6, 0.14 + 0.43), verts=12, mat=m_iron, bevel=0.015)
    add_cyl("Bin_Cap", 0.24, 0.12, (-2.85, 8.6, 0.14 + 0.90), verts=12, mat=m_iron, bevel=0.02)

    # d) Wooden Market Produce Crates stacked outside Bakery & FreshMart (colorful winter oranges & red apples!)
    crate_spots = [(-2.78, 5.4, 0.14, 0.18), (-2.74, 5.95, 0.14, -0.12), (5.82, 1.4, 0.14, 0.22)]
    for ci, (cx, cy, cz, croy) in enumerate(crate_spots):
        add_box(f"Crate_{ci}", (0.52, 0.44, 0.34), (cx, cy, cz + 0.17), rot=(0, 0, croy), mat=m_crate, bevel=0.012)
        m_fruit = m_apple if ci % 2 == 0 else m_orange
        for fi in range(6):
            fx = cx + ((fi % 3) - 1) * 0.12
            fy = cy + (0.08 if fi < 3 else -0.08)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.055, location=(fx, fy, cz + 0.36))
            bpy.context.active_object.data.materials.append(m_fruit)

    # e) Hanging Wrought-Iron Winter Evergreen Planter Baskets along shop pilasters (y = 2.85m up!)
    for hi, hy in enumerate([-2.95, 3.05, 9.4]):
        add_cyl(f"Basket_Arm_{hi}", 0.015, 0.48, (-3.15, hy, 2.85), rot=(0, math.pi / 2, 0), verts=8, mat=m_iron, bevel=0.002)
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.08, radius2=0.22, depth=0.20, location=(-2.95, hy, 2.66))
        bk = bpy.context.active_object
        bk.data.materials.append(m_iron)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.22, location=(-2.95, hy, 2.78))
        fol = bpy.context.active_object
        fol.scale = (1.0, 1.0, 0.65)
        bpy.ops.object.transform_apply(scale=True)
        set_smooth_and_uv(fol)
        fol.data.materials.append(m_ivy)

    export_glb("street_set_dressing.glb")


if __name__ == "__main__":
    build_realistic_iceberg()
    build_street_set_dressing()
    print("=== REALISTIC ICEBERG & STREET SET DRESSING BUILT ===")
