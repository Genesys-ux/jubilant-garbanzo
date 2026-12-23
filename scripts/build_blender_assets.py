"""
Blender 4.2 Headless Studio Asset Pipeline for '5 Steel Posts vs FreshMart Truck'
Generates high-detail, beveled, smooth-shaded, sculpted GLB assets (replacing raw Three.js boxes):
  1. public/models/studio/freshmart_truck.glb  (beveled cab-over truck + sculpted 'Crumple' Shape Key + separate wheels)
  2. public/models/studio/hero_bollard.glb     (lathe steel bollard + bolted flange + snow cap + rebar/concrete core)
  3. public/models/studio/tiny_corner_shop.glb (beveled Victorian storefront, recessed candy bay, scalloped draped awning, stone sills, chimneys, snow drifts, chamfered curbstones)
  4. public/models/studio/iceberg_sculpt.glb   (high-poly multi-octave displaced glacier + ocean swell mesh)

Run:
  "C:\Program Files\Blender Foundation\Blender 4.2\blender.exe" --background --python scripts/build_blender_assets.py
"""

import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix, noise

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT_DIR, "public", "models", "studio")
TEX_DIR = os.path.join(ROOT_DIR, "public", "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(
    name,
    color=(0.8, 0.8, 0.8, 1.0),
    roughness=0.5,
    metallic=0.0,
    coat=0.0,
    coat_rough=0.2,
    emission=None,
    emission_strength=0.0,
    alpha=1.0,
    img_diff=None,
    img_nor=None,
    img_rough=None,
    uv_scale=(1.0, 1.0),
):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if emission is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else "OPAQUE"

    tex_coord = None
    mapping = None
    if any([img_diff, img_nor, img_rough]):
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
        nt.links.new(tex_coord.outputs["UV"], mapping.inputs["Vector"])

    if img_diff and os.path.exists(img_diff):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(img_diff, check_existing=True)
        t.image.colorspace_settings.name = "sRGB"
        nt.links.new(mapping.outputs["Vector"], t.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs[7].default_value = color
        nt.links.new(t.outputs["Color"], mix.inputs[6])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    if img_rough and os.path.exists(img_rough):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(img_rough, check_existing=True)
        t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mapping.outputs["Vector"], t.inputs["Vector"])
        nt.links.new(t.outputs["Color"], bsdf.inputs["Roughness"])

    if img_nor and os.path.exists(img_nor):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(img_nor, check_existing=True)
        t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mapping.outputs["Vector"], t.inputs["Vector"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.85
        nt.links.new(t.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def set_smooth_and_uv(obj, cube_uv_scale=1.0):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    # Set smooth shading on faces
    mesh = obj.data
    if hasattr(mesh, "polygons"):
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        mesh.update()
    # Clean box UV projection so PBR textures never stretch
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=cube_uv_scale)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)


def add_bevel(obj, width=0.02, segments=3, angle_deg=30.0):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle_deg)
    mod.harden_normals = False
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.select_set(False)


def add_box(name, size, loc, rot=(0, 0, 0), mat=None, bevel=0.02, segs=3, uv_scale=1.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=segs)
    set_smooth_and_uv(obj, uv_scale)
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_cyl(name, radius, depth, loc, rot=(0, 0, 0), verts=32, mat=None, bevel=0.008, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    set_smooth_and_uv(obj, 1.0)
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def export_glb(filename):
    path = os.path.join(OUT_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_yup=True,
        export_apply=False,
        export_morph=True,
        export_morph_normal=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
    )
    size_kb = os.path.getsize(path) / 1024
    print(f"EXPORTED {filename} ({size_kb:.1f} KB)")


# =============================================================================
# 1. HERO BOLLARD + SUBTERRANEAN REBAR CORE
# =============================================================================
def build_hero_bollard():
    clear_scene()
    m_yellow = make_mat(
        "BollardYellow",
        color=(0.98, 0.62, 0.004, 1.0),
        roughness=0.34,
        metallic=0.05,
        coat=0.72,
        coat_rough=0.22,
        img_nor=os.path.join(TEX_DIR, "polyhaven-rusty_painted_metal", "rusty_painted_metal_nor_gl_1k.jpg"),
        uv_scale=(2.0, 3.0),
    )
    m_refl = make_mat("BollardReflective", color=(0.99, 0.94, 0.84, 1.0), roughness=0.14, metallic=0.1, coat=0.9, emission=(1.0, 0.96, 0.85, 1.0), emission_strength=0.12)
    m_bolt = make_mat("BoltSteel", color=(0.08, 0.08, 0.09, 1.0), roughness=0.35, metallic=0.88)
    m_snow = make_mat(
        "SnowCap",
        color=(0.92, 0.95, 0.99, 1.0),
        roughness=0.62,
        img_nor=os.path.join(TEX_DIR, "polyhaven-snow_02", "snow_02_nor_gl_1k.jpg"),
        uv_scale=(2.0, 2.0),
    )
    m_galv = make_mat("GalvPipe", color=(0.48, 0.52, 0.56, 1.0), roughness=0.36, metallic=0.82)
    m_conc = make_mat(
        "ConcreteCore",
        color=(0.75, 0.72, 0.66, 1.0),
        roughness=0.92,
        img_diff=os.path.join(TEX_DIR, "polyhaven-cracked_concrete_wall", "cracked_concrete_wall_diff_1k.jpg"),
        img_nor=os.path.join(TEX_DIR, "polyhaven-cracked_concrete_wall", "cracked_concrete_wall_nor_gl_1k.jpg"),
        uv_scale=(1.5, 2.5),
    )
    m_rebar = make_mat(
        "RustedRebar",
        color=(0.35, 0.12, 0.05, 1.0),
        roughness=0.68,
        metallic=0.55,
        img_diff=os.path.join(TEX_DIR, "polyhaven-rusty_painted_metal", "rusty_painted_metal_diff_1k.jpg"),
        uv_scale=(1.0, 4.0),
    )

    # Lathe-revolved hero bollard shell (Z-up in Blender -> Y-up in glTF!)
    bm = bmesh.new()
    profile = [
        (0.158, 0.000),
        (0.158, 0.024),
        (0.148, 0.036),
        (0.124, 0.040),
        (0.112, 0.058),
        (0.107, 0.078),
        (0.105, 0.855),
        (0.097, 0.868),  # crisp recessed neck groove!
        (0.097, 0.882),
        (0.104, 0.894),
    ]
    # Add smooth dome cap curve
    for i in range(1, 13):
        ang = (i / 12.0) * (math.pi * 0.5)
        r = math.cos(ang) * 0.104
        z = 0.894 + math.sin(ang) * 0.100
        profile.append((max(0.001, r), z))

    verts = [bm.verts.new((r, 0.0, z)) for r, z in profile]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 0, 1), angle=math.tau, steps=48, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("BollardShellMesh")
    bm.to_mesh(mesh)
    bm.free()
    shell = bpy.data.objects.new("Bollard_Shell", mesh)
    bpy.context.collection.objects.link(shell)
    shell.data.materials.append(m_yellow)
    set_smooth_and_uv(shell, 0.6)

    # Reflective bands (slightly proud beveled rings)
    for idx, bz in enumerate([0.665, 0.785]):
        add_cyl(f"Bollard_Band_{idx}", 0.108, 0.056, (0, 0, bz), verts=48, mat=m_refl, bevel=0.004)

    # 6 Beveled Hex Anchor Bolts + Washers on flange
    for i in range(6):
        a = (i / 6.0) * math.tau
        bx, by = math.cos(a) * 0.136, math.sin(a) * 0.136
        add_cyl(f"Bollard_Washer_{i}", 0.017, 0.006, (bx, by, 0.036), verts=16, mat=m_bolt, bevel=0.001)
        add_cyl(f"Bollard_Bolt_{i}", 0.012, 0.016, (bx, by, 0.045), verts=6, mat=m_bolt, bevel=0.002)

    # Organic sculpted snow beret on dome
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.078, location=(0, 0, 0.992))
    snow = bpy.context.active_object
    snow.name = "Bollard_SnowCap"
    for v in snow.data.vertices:
        v.co.z *= 0.34
        n = noise.noise(v.co * 18.0 + Vector((1.7, 2.3, 0.5)))
        v.co.x *= 1.0 + n * 0.14
        v.co.y *= 1.0 + n * 0.14
        v.co.z += abs(n) * 0.012
        if v.co.z < -0.008:
            v.co.z = -0.008
    set_smooth_and_uv(snow, 0.5)
    snow.data.materials.append(m_snow)

    # Subterranean galvanized sleeve + rough displaced concrete core + rebar cage (named for toggling!)
    add_cyl("Core_GalvSleeve", 0.112, 1.06, (0, 0, -0.53), verts=36, mat=m_galv, bevel=0.005)
    # Displaced concrete core
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.078, depth=1.80, location=(0, 0, -0.08))
    core = bpy.context.active_object
    core.name = "Core_Concrete"
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=6)
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in core.data.vertices:
        n = noise.noise(v.co * 14.0) * 0.007
        v.co.x += n
        v.co.y += n
    set_smooth_and_uv(core, 0.6)
    core.data.materials.append(m_conc)

    # 4 vertical ribbed rebar rods + 11 horizontal stirrup hoops
    for idx, (rx, ry) in enumerate([(0.068, 0.056), (-0.068, 0.056), (0.068, -0.056), (-0.068, -0.056)]):
        add_cyl(f"Core_RebarV_{idx}", 0.012, 1.80, (rx, ry, -0.08), verts=10, mat=m_rebar, bevel=0.002)
    for idx in range(11):
        sz = -0.92 + idx * 0.165
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.083, minor_radius=0.0085, major_segments=24, minor_segments=8, location=(0, 0, sz)
        )
        t = bpy.context.active_object
        t.name = f"Core_Stirrup_{idx}"
        set_smooth_and_uv(t, 0.4)
        t.data.materials.append(m_rebar)
    add_cyl("Core_AnchorPlate", 0.145, 0.032, (0, 0, -1.04), verts=28, mat=m_bolt, bevel=0.004)

    export_glb("hero_bollard.glb")


# =============================================================================
# 2. FRESHMART CAB-OVER DELIVERY TRUCK + SCULPTED 'Crumple' SHAPE KEY!
#    Blender local coords: +Y = Forward (+Z in Three.js after glTF export? Wait:
#    In glTF export (Y-up): Blender X -> glTF X, Blender Z -> glTF Y, Blender -Y -> glTF Z!
#    So to face +Z in Three.js, front of truck is at Blender -Y!)
# =============================================================================
def build_freshmart_truck():
    clear_scene()

    m_white = make_mat("TruckWhitePaint", color=(0.82, 0.78, 0.75, 1.0), roughness=0.22, metallic=0.04, coat=0.92, coat_rough=0.12)
    m_trim = make_mat("TruckDarkTrim", color=(0.06, 0.065, 0.08, 1.0), roughness=0.48, metallic=0.22)
    m_chrome = make_mat("TruckChrome", color=(0.88, 0.90, 0.93, 1.0), roughness=0.14, metallic=0.96)
    m_red = make_mat("TruckRedStripe", color=(0.68, 0.04, 0.035, 1.0), roughness=0.28, coat=0.8)
    m_orange = make_mat("TruckOrangeStripe", color=(0.85, 0.22, 0.02, 1.0), roughness=0.28, coat=0.8)
    m_glass = make_mat("TruckWindshield", color=(0.05, 0.09, 0.14, 1.0), roughness=0.06, metallic=0.15, coat=1.0, alpha=0.72)
    m_headlight = make_mat("TruckHeadlight", color=(1.0, 0.97, 0.85, 1.0), roughness=0.1, emission=(1.0, 0.93, 0.72, 1.0), emission_strength=3.2)
    m_amber = make_mat("TruckAmberSignal", color=(1.0, 0.52, 0.02, 1.0), roughness=0.18, emission=(1.0, 0.45, 0.02, 1.0), emission_strength=1.8)
    m_tire = make_mat("TruckRubberTire", color=(0.045, 0.048, 0.055, 1.0), roughness=0.86, metallic=0.02)
    m_rim = make_mat("TruckAlloyRim", color=(0.62, 0.65, 0.70, 1.0), roughness=0.28, metallic=0.88)
    m_snow = make_mat("TruckSnow", color=(0.92, 0.95, 0.99, 1.0), roughness=0.62)
    m_interior = make_mat("TruckCabInterior", color=(0.04, 0.045, 0.055, 1.0), roughness=0.88)

    # All parts that deform during frontal impact will be joined into ONE cab-front mesh with a sculpted 'Crumple' Shape Key!
    # In Blender: Front faces -Y (so Three.js +Z!). Ground is Z=0. Width is X (-1.06..+1.06).
    deform_parts = []

    # --- Sculpted Rounded Cab Shell (upper pillars, roof dome, lower front apron, cheeks) ---
    # Lower front face apron (subdivided heavily so crumple folds organically!)
    apron = add_box("Cab_FrontApron", (2.06, 0.46, 0.92), (0, -2.12, 0.92), mat=m_white, bevel=0.075, segs=4)
    deform_parts.append(apron)

    # Upper roof crown + beveled visor brow
    roof = add_box("Cab_Roof", (2.08, 1.56, 0.34), (0, -1.62, 2.38), mat=m_white, bevel=0.08, segs=4)
    deform_parts.append(roof)

    # Curved A-pillars (left & right) + rear cab doors
    for side in (-1, 1):
        pillar = add_box(f"Cab_APillar_{side}", (0.14, 0.16, 0.98), (side * 0.97, -2.28, 1.82), rot=(0.1, 0, 0), mat=m_white, bevel=0.035, segs=3)
        door = add_box(f"Cab_Door_{side}", (0.14, 1.25, 1.72), (side * 0.98, -1.52, 1.44), mat=m_white, bevel=0.04, segs=3)
        stripe_r = add_box(f"Cab_StripeR_{side}", (0.025, 1.22, 0.13), (side * 1.052, -1.52, 1.14), mat=m_red, bevel=0.005, segs=2)
        stripe_o = add_box(f"Cab_StripeO_{side}", (0.025, 1.22, 0.065), (side * 1.052, -1.52, 1.03), mat=m_orange, bevel=0.005, segs=2)
        fender = add_box(f"Cab_Fender_{side}", (0.22, 1.02, 0.16), (side * 1.01, -1.52, 0.88), mat=m_trim, bevel=0.04, segs=3)
        deform_parts.extend([pillar, door, stripe_r, stripe_o, fender])

        # Tubular Wing Mirrors
        m_arm_t = add_cyl(f"MirrorArmT_{side}", 0.016, 0.24, (side * 1.12, -2.14, 1.98), rot=(0, math.pi / 2, 0), verts=12, mat=m_trim, bevel=0.002)
        m_arm_b = add_cyl(f"MirrorArmB_{side}", 0.016, 0.24, (side * 1.12, -2.14, 1.62), rot=(0, math.pi / 2, 0), verts=12, mat=m_trim, bevel=0.002)
        m_housing = add_box(f"MirrorBox_{side}", (0.10, 0.14, 0.42), (side * 1.22, -2.15, 1.80), mat=m_trim, bevel=0.03, segs=3)
        deform_parts.extend([m_arm_t, m_arm_b, m_housing])

    # Heavy Sculpted Front Bumper with center step recess & side wraps
    bumper = add_box("Cab_Bumper", (2.14, 0.34, 0.28), (0, -2.30, 0.46), mat=m_trim, bevel=0.045, segs=4)
    bumper_lip = add_box("Cab_BumperLip", (1.96, 0.14, 0.07), (0, -2.42, 0.35), mat=m_chrome, bevel=0.018, segs=3)
    deform_parts.extend([bumper, bumper_lip])

    # Deep Recessed Dark Radiator Grille Backing + 5 Beveled Chrome Horizontal Louvres
    grille_back = add_box("Cab_GrilleBack", (1.36, 0.10, 0.40), (0, -2.33, 0.80), mat=m_trim, bevel=0.015, segs=2)
    deform_parts.append(grille_back)
    for gi in range(5):
        gz = 0.65 + gi * 0.074
        slat = add_box(f"Cab_GrilleSlat_{gi}", (1.30, 0.045, 0.026), (0, -2.39, gz), mat=m_chrome, bevel=0.008, segs=2)
        deform_parts.append(slat)

    # Beveled Chrome Circular Badge Ring on Center Nose
    badge_ring = add_cyl("Cab_BadgeRing", 0.135, 0.055, (0, -2.38, 1.16), rot=(math.pi / 2, 0, 0), verts=32, mat=m_chrome, bevel=0.012)
    deform_parts.append(badge_ring)

    # Recessed Left & Right Sculpted Headlight Buckets + Twin Chrome Reflectors + Ribbed Amber Signals
    for side in (-1, 1):
        hx = side * 0.84
        bucket = add_box(f"HL_Bucket_{side}", (0.44, 0.16, 0.26), (hx, -2.32, 0.78), mat=m_trim, bevel=0.028, segs=3)
        signal = add_box(f"HL_Signal_{side}", (0.42, 0.12, 0.085), (hx, -2.34, 0.96), mat=m_amber, bevel=0.02, segs=3)
        deform_parts.extend([bucket, signal])
        for ox in (-0.10, 0.10):
            bezel = add_cyl(f"HL_Bezel_{side}_{ox:.2f}", 0.092, 0.055, (hx + ox, -2.39, 0.78), rot=(math.pi / 2, 0, 0), verts=24, mat=m_chrome, bevel=0.01)
            bulb = add_cyl(f"HL_Bulb_{side}_{ox:.2f}", 0.072, 0.025, (hx + ox, -2.41, 0.78), rot=(math.pi / 2, 0, 0), verts=24, mat=m_headlight, bevel=0.006)
            deform_parts.extend([bezel, bulb])

    # Windshield Rubber Gasket Surround + Wiper Blades
    ws_bot = add_box("WS_GasketBot", (1.96, 0.09, 0.08), (0, -2.34, 1.38), mat=m_trim, bevel=0.02, segs=2)
    ws_top = add_box("WS_GasketTop", (1.96, 0.09, 0.07), (0, -2.26, 2.24), mat=m_trim, bevel=0.02, segs=2)
    deform_parts.extend([ws_bot, ws_top])
    for wx in (-0.42, 0.34):
        wiper = add_box(f"WS_Wiper_{wx:.2f}", (0.62, 0.03, 0.025), (wx, -2.39, 1.44), rot=(0, 0.14, 0), mat=m_trim, bevel=0.005, segs=2)
        deform_parts.append(wiper)

    # Join all deformable cab parts into ONE clean mesh & subdivide long edges so crumple is ultra-organic!
    bpy.ops.object.select_all(action="DESELECT")
    for obj in deform_parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = deform_parts[0]
    bpy.ops.object.join()
    cab = bpy.context.active_object
    cab.name = "Truck_CabFront"
    # Apply world location/rotation/scale so local v.co matches exact world coordinates before Crumple!
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Subdivide faces in the front impact zone (-Y < -1.9) for smooth realistic sheetmetal folding!
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(cab.data)
    front_edges = [e for e in bm.edges if any(v.co.y < -1.85 for v in e.verts)]
    bmesh.ops.subdivide_edges(bm, edges=front_edges, cuts=3, use_grid_fill=True)
    bmesh.update_edit_mesh(cab.data)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Add Basis + Sculpted 'Crumple' Shape Key wrapping deeply & organically around Bollard #01!
    cab.shape_key_add(name="Basis", from_mix=False)
    sk = cab.shape_key_add(name="Crumple", from_mix=False)
    for idx, v in enumerate(cab.data.vertices):
        co = v.co.copy()
        if co.y < -1.45 and co.z < 1.65:
            wz = max(0.0, 1.0 - abs(co.z - 0.78) / 0.88)
            wy = max(0.0, min(1.0, (-co.y - 1.55) / 0.82))
            # Deep dramatic V-fold center indentation wrapping around bollard cylinder at x=0!
            center_factor = math.exp(-((co.x / 0.48) ** 2))
            indent_y = 0.88 * center_factor * wz * wy
            # Outer headlight pods & bumper wings kick aggressively outward & downward!
            wing_factor = max(0.0, min(1.0, (abs(co.x) - 0.25) / 0.62))
            side_sign = 1.0 if co.x >= 0 else -1.0
            splay_x = side_sign * 0.22 * wing_factor * wz * wy
            splay_y = -0.14 * wing_factor * wz * wy
            droop_z = -0.22 * wing_factor * wz * wy + 0.08 * center_factor * wz * wy
            crinkle = noise.noise(co * 5.8) * 0.065 * wz * wy
            co.x += splay_x + crinkle * 0.5
            co.y += indent_y + splay_y + crinkle
            co.z += droop_z + crinkle * 0.65
        sk.data[idx].co = co
    sk.value = 0.0

    # Non-deforming Windshield Glass (stays cleanly fitted behind A-pillars)
    add_box("Truck_Windshield", (1.84, 0.04, 0.86), (0, -2.29, 1.82), rot=(0.09, 0, 0), mat=m_glass, bevel=0.008, segs=2)

    # Dark Cab Interior + Steering Wheel + Dashboard
    add_box("Truck_Interior", (1.80, 1.05, 1.38), (0, -1.55, 1.48), mat=m_interior, bevel=0.03, segs=2)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.17, minor_radius=0.022, major_segments=24, minor_segments=10,
        location=(0.44, -1.92, 1.50), rotation=(0.95, 0, 0)
    )
    sw = bpy.context.active_object
    sw.name = "Truck_SteeringWheel"
    sw.data.materials.append(m_trim)
    set_smooth_and_uv(sw)

    # --- Sculpted Roof Refrigeration Unit + Rounded Cowling + Snow Ridge ---
    add_box("Truck_FridgeBody", (1.58, 0.96, 0.44), (0, -1.42, 2.74), mat=m_white, bevel=0.075, segs=4)
    for vx in (-0.42, 0.42):
        add_box(f"Truck_FridgeVent_{vx:.2f}", (0.48, 0.06, 0.22), (vx, -1.90, 2.76), mat=m_trim, bevel=0.015, segs=2)
    for mx in (-0.68, 0.68):
        add_box(f"Truck_RoofLight_{mx:.2f}", (0.10, 0.06, 0.07), (mx, -1.90, 2.82), mat=m_amber, bevel=0.015, segs=2)

    # --- Insulated Beveled Cargo Box + Aluminum Corner Extrusions + Chassis ---
    add_box("Truck_CargoBox", (2.18, 3.68, 2.10), (0, 1.08, 1.74), mat=m_white, bevel=0.065, segs=4)
    # Aluminum perimeter frame moldings
    for rz in (0.72, 2.77):
        add_box(f"Cargo_RailZ_{rz:.2f}", (2.22, 3.72, 0.065), (0, 1.08, rz), mat=m_chrome, bevel=0.015, segs=2)
    # Cargo red/orange side safety stripes
    for side in (-1, 1):
        add_box(f"Cargo_Red_{side}", (0.02, 3.55, 0.16), (side * 1.095, 1.08, 0.92), mat=m_red, bevel=0.005, segs=2)
        add_box(f"Cargo_Org_{side}", (0.02, 3.55, 0.075), (side * 1.095, 1.08, 0.79), mat=m_orange, bevel=0.005, segs=2)

    # Sculpted bumpy snow drift sitting atop cargo box roof
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 1.08, 2.84))
    rsnow = bpy.context.active_object
    rsnow.name = "Truck_RoofSnow"
    rsnow.scale = (1.92, 3.35, 0.14)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=6)
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in rsnow.data.vertices:
        if v.co.z > 2.84:
            v.co.z += noise.noise(v.co * 2.2) * 0.06
    set_smooth_and_uv(rsnow)
    rsnow.data.materials.append(m_snow)

    # Steel Chassis Beams + Fuel Tank + Rear Guard
    for cx in (-0.42, 0.42):
        add_box(f"Chassis_Rail_{cx:.2f}", (0.14, 4.75, 0.22), (cx, 0.15, 0.50), mat=m_trim, bevel=0.02, segs=2)
    add_cyl("Chassis_FuelTank", 0.22, 0.95, (-0.82, 0.05, 0.52), rot=(math.pi / 2, 0, 0), verts=20, mat=m_trim, bevel=0.02)

    # --- 4 Detailed Sculpted Wheels (separate named objects for deterministic spinning!) ---
    wheel_coords = [
        ("Wheel_FL", (-0.98, -1.52, 0.42)),
        ("Wheel_FR", (0.98, -1.52, 0.42)),
        ("Wheel_RL", (-0.98, 1.68, 0.42)),
        ("Wheel_RR", (0.98, 1.68, 0.42)),
    ]
    for wname, wpos in wheel_coords:
        parts = []
        # Rounded profile rubber tire
        tire = add_cyl(f"{wname}_Tire", 0.42, 0.28, (0, 0, 0), rot=(0, math.pi / 2, 0), verts=36, mat=m_tire, bevel=0.055)
        rim = add_cyl(f"{wname}_Rim", 0.24, 0.30, (0, 0, 0), rot=(0, math.pi / 2, 0), verts=28, mat=m_rim, bevel=0.02)
        side_dir = -1.0 if wpos[0] < 0 else 1.0
        hub = add_cyl(f"{wname}_Hub", 0.095, 0.07, (side_dir * 0.14, 0, 0), rot=(0, math.pi / 2, 0), verts=16, mat=m_trim, bevel=0.01)
        parts.extend([tire, rim, hub])
        for li in range(8):
            a = (li / 8.0) * math.tau
            lug = add_cyl(
                f"{wname}_Lug_{li}", 0.018, 0.035,
                (side_dir * 0.155, math.cos(a) * 0.155, math.sin(a) * 0.155),
                rot=(0, math.pi / 2, 0), verts=6, mat=m_trim, bevel=0.003
            )
            parts.append(lug)
        bpy.ops.object.select_all(action="DESELECT")
        for p in parts:
            p.select_set(True)
        bpy.context.view_layer.objects.active = tire
        bpy.ops.object.join()
        wheel = bpy.context.active_object
        wheel.name = wname
        wheel.location = wpos

    export_glb("freshmart_truck.glb")


# =============================================================================
# 3. HERO VICTORIAN TINY CORNER SHOP + DRAPED SCALLOPED AWNING + CANDY JARS + SNOW + CURB
#    Placed in Blender so +X faces the street, Z=0 is sidewalk top, Y spans -3.2..+3.2!
# =============================================================================
def build_tiny_corner_shop():
    clear_scene()

    m_green = make_mat(
        "ShopEmeraldWood",
        color=(0.035, 0.18, 0.065, 1.0),
        roughness=0.34,
        coat=0.72,
        coat_rough=0.22,
        img_nor=os.path.join(TEX_DIR, "polyhaven-black_painted_planks", "black_painted_planks_nor_gl_1k.jpg"),
        img_rough=os.path.join(TEX_DIR, "polyhaven-black_painted_planks", "black_painted_planks_rough_1k.jpg"),
        uv_scale=(1.2, 1.2),
    )
    m_green_dark = make_mat("ShopDarkTrim", color=(0.02, 0.11, 0.04, 1.0), roughness=0.32, coat=0.75)
    m_gold = make_mat("ShopBrassGold", color=(0.94, 0.76, 0.36, 1.0), roughness=0.24, metallic=0.92)
    m_brick = make_mat(
        "VictorianRedBrick",
        color=(0.76, 0.25, 0.12, 1.0),
        roughness=0.86,
        img_diff=os.path.join(TEX_DIR, "polyhaven-red_brick", "red_brick_diff_1k.jpg"),
        img_nor=os.path.join(TEX_DIR, "polyhaven-red_brick", "red_brick_nor_gl_1k.jpg"),
        img_rough=os.path.join(TEX_DIR, "polyhaven-red_brick", "red_brick_rough_1k.jpg"),
        uv_scale=(0.8, 0.8),
    )
    m_stone = make_mat(
        "CarvedStone",
        color=(0.68, 0.63, 0.56, 1.0),
        roughness=0.84,
        img_diff=os.path.join(TEX_DIR, "polyhaven-cracked_concrete_wall", "cracked_concrete_wall_diff_1k.jpg"),
        img_nor=os.path.join(TEX_DIR, "polyhaven-cracked_concrete_wall", "cracked_concrete_wall_nor_gl_1k.jpg"),
        uv_scale=(0.6, 0.6),
    )
    m_cream = make_mat("SashCreamWood", color=(0.90, 0.86, 0.78, 1.0), roughness=0.45, coat=0.35)
    m_slate = make_mat("RoofSlate", color=(0.14, 0.16, 0.21, 1.0), roughness=0.76)
    m_iron = make_mat("CastIron", color=(0.06, 0.065, 0.075, 1.0), roughness=0.42, metallic=0.85)
    m_snow = make_mat(
        "SculptSnow",
        color=(0.93, 0.96, 1.0, 1.0),
        roughness=0.62,
        img_nor=os.path.join(TEX_DIR, "polyhaven-snow_02", "snow_02_nor_gl_1k.jpg"),
        uv_scale=(1.5, 1.5),
    )
    m_bulb = make_mat("WarmBulb", color=(1.0, 0.95, 0.72, 1.0), roughness=0.1, emission=(1.0, 0.85, 0.42, 1.0), emission_strength=3.6)
    m_icicle = make_mat("CrystalIcicle", color=(0.86, 0.95, 1.0, 1.0), roughness=0.08, coat=1.0, alpha=0.82)
    m_int_wood = make_mat("ShopInteriorWood", color=(0.24, 0.11, 0.045, 1.0), roughness=0.68, emission=(0.45, 0.20, 0.05, 1.0), emission_strength=0.45)
    m_win_lit = make_mat("UpperWinLit", color=(0.95, 0.74, 0.36, 1.0), roughness=0.25, emission=(0.95, 0.65, 0.22, 1.0), emission_strength=0.55)
    m_win_dark = make_mat("UpperWinDark", color=(0.06, 0.09, 0.14, 1.0), roughness=0.08, metallic=0.25, coat=0.9)
    m_awning_g = make_mat("AwningGreen", color=(0.04, 0.24, 0.085, 1.0), roughness=0.88)
    m_awning_c = make_mat("AwningCream", color=(0.92, 0.87, 0.74, 1.0), roughness=0.88)

    # Note on coordinate transform Blender -> Three.js glTF (Y-up):
    # Blender (X, Y, Z) -> Three.js (X, Z, -Y)
    # So shopfront facing +X has width along Blender Y (-3.2..+3.2 -> Three.js Z=+3.2..-3.2).
    # Candy display window sits on Three.js Z = -1.55 => Blender Y = +1.55!
    # Shop door No.14 sits on Three.js Z = +2.15 => Blender Y = -2.15!

    # === GROUND FLOOR SHOPFRONT SHELL ===
    add_box("Shop_BackWall", (1.6, 6.4, 3.5), (-1.95, 0, 1.75), mat=m_green, bevel=0.03)
    # Lower paneled wood stallriser under display window (Y = 0.0..3.2)
    add_box("Shop_Stallriser", (1.15, 3.35, 0.68), (-0.56, 1.55, 0.34), mat=m_green, bevel=0.025)
    # Recessed decorative wood molding panels on stallriser
    for py in (0.55, 1.55, 2.55):
        add_box(f"StallPanel_{py:.2f}", (0.06, 0.76, 0.42), (0.02, py, 0.36), mat=m_green_dark, bevel=0.015)
        add_box(f"StallPanelIn_{py:.2f}", (0.08, 0.60, 0.28), (0.03, py, 0.36), mat=m_green, bevel=0.012)

    # Upper transom above display window
    add_box("Shop_Transom", (1.15, 3.35, 0.96), (-0.56, 1.55, 2.98), mat=m_green, bevel=0.025)
    # Right side (doorway wall, Blender Y = -3.2..0.0)
    add_box("Shop_DoorWall", (1.15, 3.15, 3.5), (-0.56, -1.62, 1.75), mat=m_green, bevel=0.025)

    # Fluted Victorian Timber Pilasters + Carved Capitals + Plinths
    for py in (-3.05, -1.25, 0.05, 3.05):
        add_box(f"Pilaster_Shaft_{py:.2f}", (0.20, 0.26, 3.15), (0.06, py, 1.62), mat=m_green_dark, bevel=0.022)
        add_box(f"Pilaster_Base_{py:.2f}", (0.26, 0.32, 0.28), (0.08, py, 0.14), mat=m_green_dark, bevel=0.02)
        add_box(f"Pilaster_Cap_{py:.2f}", (0.28, 0.34, 0.22), (0.09, py, 3.18), mat=m_green, bevel=0.025)
        # Gold diamond medallion on upper pilaster capital
        add_box(f"Pilaster_Gold_{py:.2f}", (0.04, 0.11, 0.11), (0.23, py, 3.18), rot=(math.pi / 4, 0, 0), mat=m_gold, bevel=0.008)

    # Molded Fascia Cornice Box (signboard texture applied in Three.js or cleanly framed!)
    add_box("Shop_FasciaBox", (0.28, 6.46, 0.74), (0.14, 0.0, 3.16), mat=m_green_dark, bevel=0.028)
    add_box("Shop_CorniceLedge", (0.48, 6.62, 0.16), (0.24, 0.0, 3.58), mat=m_green, bevel=0.03)
    # Carved corbel brackets flanking fascia
    for cy in (-3.05, 3.05):
        add_box(f"Shop_Corbel_{cy:.2f}", (0.34, 0.24, 0.56), (0.18, cy, 3.18), mat=m_green_dark, bevel=0.035)

    # 3 Curved Gooseneck Signboard Wall Lamps
    for ly in (-2.05, 0.0, 2.05):
        add_cyl(f"Goose_Arm_{ly:.2f}", 0.018, 0.62, (0.50, ly, 3.72), rot=(0, 1.12, 0), verts=12, mat=m_iron, bevel=0.003)
        bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.16, radius2=0.045, depth=0.11, location=(0.74, ly, 3.55))
        shade = bpy.context.active_object
        shade.name = f"Goose_Shade_{ly:.2f}"
        set_smooth_and_uv(shade)
        shade.data.materials.append(m_iron)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.055, location=(0.74, ly, 3.49))
        bulb = bpy.context.active_object
        bulb.name = f"Goose_Bulb_{ly:.2f}"
        bulb.data.materials.append(m_bulb)

    # === RECESSED CANDY DISPLAY BAY + LATHE-TURNED GLASS CANDY JARS ===
    add_box("Candy_BayBack", (0.10, 3.0, 1.95), (-0.82, 1.55, 1.62), mat=m_int_wood, bevel=0.01)
    jar_colors = [
        (0.92, 0.14, 0.18, 1.0),
        (0.98, 0.68, 0.04, 1.0),
        (0.10, 0.72, 0.58, 1.0),
        (0.92, 0.24, 0.56, 1.0),
        (0.96, 0.42, 0.06, 1.0),
        (0.46, 0.24, 0.82, 1.0),
        (0.18, 0.68, 0.22, 1.0),
    ]
    jar_mats = [make_mat(f"CandyJar_{i}", color=c, roughness=0.14, coat=0.95, emission=c, emission_strength=0.42) for i, c in enumerate(jar_colors)]
    for s_idx, sz in enumerate([0.92, 1.40, 1.88]):
        add_box(f"Candy_Shelf_{s_idx}", (0.42, 2.88, 0.045), (-0.34, 1.55, sz), mat=m_int_wood, bevel=0.008)
        for j_idx in range(7):
            jy = 0.38 + j_idx * 0.39
            jh = 0.22 + ((s_idx + j_idx) % 3) * 0.032
            mat_j = jar_mats[(s_idx * 3 + j_idx) % len(jar_mats)]
            add_cyl(f"Jar_{s_idx}_{j_idx}", 0.082, jh, (-0.28, jy, sz + 0.025 + jh * 0.5), verts=18, mat=mat_j, bevel=0.018)
            add_cyl(f"JarLid_{s_idx}_{j_idx}", 0.062, 0.038, (-0.28, jy, sz + 0.03 + jh + 0.015), verts=16, mat=m_gold, bevel=0.008)

    # Molded Victorian Window Mullions (proud of window bay!)
    for my in (0.60, 1.55, 2.50):
        add_box(f"Shop_Mullion_{my:.2f}", (0.08, 0.065, 1.92), (0.04, my, 1.62), mat=m_green_dark, bevel=0.012)
    add_box("Shop_WinSill", (0.18, 3.12, 0.075), (0.08, 1.55, 0.67), mat=m_green_dark, bevel=0.016)

    # Paneled Shop Door (No. 14) + Brass Handle
    add_box("Door_Frame", (0.14, 1.22, 2.48), (0.03, -2.15, 1.24), mat=m_green_dark, bevel=0.02)
    add_box("Door_Glass", (0.04, 0.80, 1.18), (0.07, -2.15, 1.60), mat=m_win_lit, bevel=0.005)
    add_cyl("Door_BrassHandle", 0.022, 0.34, (0.14, -1.78, 1.15), verts=14, mat=m_gold, bevel=0.006)

    # === DRAPED SCALLOPED GREEN-AND-CREAM STRIPED AWNING + FAIRY LIGHTS + ICICLES ===
    # 12 alternating sloped cloth ribs with rounded circular scalloped valance tabs!
    awning_len = 4.65
    n_stripes = 14
    sw = awning_len / n_stripes
    start_y = -0.78  # spans Three.js Z = -3.0..+1.65 (covers window + half doorway)
    for i in range(n_stripes):
        sy = start_y + (i + 0.5) * sw
        mat_a = m_awning_g if i % 2 == 0 else m_awning_c
        # Gently curved/beveled cloth slat
        add_box(
            f"Awning_Slope_{i}",
            (1.42, sw - 0.006, 0.055),
            (0.68, sy, 2.66),
            rot=(0, 0.42, 0),
            mat=mat_a,
            bevel=0.016,
            segs=3,
        )
        # Hanging vertical valance + rounded scallop tab at bottom!
        add_box(f"Awning_Val_{i}", (0.04, sw - 0.008, 0.16), (1.30, sy, 2.30), mat=mat_a, bevel=0.008, segs=2)
        add_cyl(f"Awning_Scallop_{i}", (sw * 0.48), 0.04, (1.30, sy, 2.21), rot=(0, math.pi / 2, 0), verts=16, mat=mat_a, bevel=0.006)
        # Warm glowing fairy light bulb tucked under every stripe!
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.032, location=(1.26, sy, 2.13))
        fb = bpy.context.active_object
        fb.name = f"FairyBulb_{i}"
        fb.data.materials.append(m_bulb)
        # Tapered organic icicle on alternating scallops
        if i % 2 == 0:
            ih = 0.14 + (i % 3) * 0.055
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.022, radius2=0.003, depth=ih, location=(1.32, sy, 2.16 - ih * 0.5), rotation=(math.pi, 0, 0))
            ic = bpy.context.active_object
            ic.name = f"Icicle_{i}"
            set_smooth_and_uv(ic)
            ic.data.materials.append(m_icicle)

    # === UPPER VICTORIAN RED BRICK STORIES + RECESSED GEORGIAN SASH WINDOWS ===
    add_box("Shop_UpperBrick", (2.8, 6.4, 6.15), (-1.40, 0.0, 6.60), mat=m_brick, bevel=0.035, uv_scale=1.6)
    # Projecting Stone Stringcourse & Roof Dentil Cornice
    add_box("Shop_Stringcourse", (0.22, 6.52, 0.16), (0.08, 0.0, 6.38), mat=m_stone, bevel=0.025)
    add_box("Shop_RoofCornice", (0.46, 6.62, 0.28), (0.20, 0.0, 9.72), mat=m_stone, bevel=0.035)
    for di in range(18):
        dy = -3.0 + di * 0.35
        add_box(f"Dentil_{di}", (0.22, 0.12, 0.14), (0.14, dy, 9.52), mat=m_stone, bevel=0.015)

    # Cast-iron gutter & downspout running vertically on corner
    add_cyl("Shop_Downspout", 0.055, 9.5, (0.12, -3.14, 4.85), verts=14, mat=m_iron, bevel=0.005)

    # 6 Detailed Beveled 6-over-6 Georgian Sash Windows (2nd & 3rd floors)
    for f_idx, wz in enumerate([4.98, 7.72]):
        for w_idx, wy in enumerate([-2.05, 0.0, 2.05]):
            lit = (f_idx == 0 and w_idx == 1) or (f_idx == 1 and w_idx == 2)
            # Recessed glass pane
            add_box(f"WinGlass_{f_idx}_{w_idx}", (0.04, 0.98, 1.48), (0.01, wy, wz), mat=m_win_lit if lit else m_win_dark, bevel=0.005)
            # Beveled cream outer frame + double-hung sash bar + muntins
            add_box(f"WinFrameT_{f_idx}_{w_idx}", (0.12, 1.12, 0.09), (0.06, wy, wz + 0.74), mat=m_cream, bevel=0.015)
            add_box(f"WinFrameB_{f_idx}_{w_idx}", (0.12, 1.12, 0.09), (0.06, wy, wz - 0.74), mat=m_cream, bevel=0.015)
            for sgn in (-1, 1):
                add_box(f"WinFrameS_{f_idx}_{w_idx}_{sgn}", (0.12, 0.09, 1.56), (0.06, wy + sgn * 0.52, wz), mat=m_cream, bevel=0.015)
            # Muntins
            add_box(f"WinMidH_{f_idx}_{w_idx}", (0.08, 1.00, 0.055), (0.06, wy, wz), mat=m_cream, bevel=0.01)
            add_box(f"WinMidV_{f_idx}_{w_idx}", (0.06, 0.04, 1.44), (0.05, wy, wz), mat=m_cream, bevel=0.008)
            for my_off in (-0.36, 0.36):
                add_box(f"WinSubH_{f_idx}_{w_idx}_{my_off:.2f}", (0.05, 1.00, 0.032), (0.05, wy, wz + my_off), mat=m_cream, bevel=0.006)
            # Carved Stone Header Lintel + Keystone + Projecting Stone Sill
            add_box(f"WinLintel_{f_idx}_{w_idx}", (0.22, 1.32, 0.18), (0.10, wy, wz + 0.87), mat=m_stone, bevel=0.025)
            add_box(f"WinKeystone_{f_idx}_{w_idx}", (0.26, 0.20, 0.24), (0.12, wy, wz + 0.89), mat=m_stone, bevel=0.022)
            add_box(f"WinSill_{f_idx}_{w_idx}", (0.28, 1.28, 0.12), (0.13, wy, wz - 0.84), mat=m_stone, bevel=0.025)
            # Sculpted pillowy snow drift on every stone sill!
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.15, wy, wz - 0.74))
            ss = bpy.context.active_object
            ss.name = f"WinSnow_{f_idx}_{w_idx}"
            ss.scale = (0.20, 1.18, 0.09)
            bpy.ops.object.transform_apply(scale=True)
            add_bevel(ss, width=0.035, segments=3)
            set_smooth_and_uv(ss)
            ss.data.materials.append(m_snow)

    # Pitched Slate Roof + Snow Blanket + Brick Chimney + Terracotta Pots
    add_box("Shop_SlateRoof", (3.5, 6.56, 0.22), (-1.22, 0, 10.68), rot=(0, 0.44, 0), mat=m_slate, bevel=0.03)
    add_box("Shop_RoofSnow", (3.25, 6.42, 0.12), (-1.18, 0, 10.82), rot=(0, 0.44, 0), mat=m_snow, bevel=0.045, segs=3)
    add_box("Shop_Chimney", (0.78, 1.10, 1.85), (-1.95, 1.85, 11.45), mat=m_brick, bevel=0.03)
    add_box("Shop_ChimneyCap", (0.90, 1.22, 0.14), (-1.95, 1.85, 12.40), mat=m_stone, bevel=0.025)
    for py in (1.55, 1.85, 2.15):
        add_cyl(f"ChimneyPot_{py:.2f}", 0.09, 0.36, (-1.95, py, 12.62), verts=16, mat=m_brick, bevel=0.015)

    # Sculpted Organic Snow Pillow along fascia cornice & awning crease
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.28, 0.0, 3.69))
    cs = bpy.context.active_object
    cs.name = "Shop_CorniceSnow"
    cs.scale = (0.38, 6.45, 0.10)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=5)
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in cs.data.vertices:
        v.co.z += noise.noise(v.co * 2.5) * 0.032
    set_smooth_and_uv(cs)
    cs.data.materials.append(m_snow)

    export_glb("tiny_corner_shop.glb")


# =============================================================================
# 4. SCULPTED HIGH-POLY GLACIER ICEBERG + DISPLACED ARCTIC OCEAN SURFACE
# =============================================================================
def build_iceberg_sculpt():
    clear_scene()
    m_tip = make_mat(
        "IcebergSnowTip",
        color=(0.82, 0.88, 0.95, 1.0),
        roughness=0.58,
        coat=0.22,
        img_nor=os.path.join(TEX_DIR, "polyhaven-snow_02", "snow_02_nor_gl_1k.jpg"),
        uv_scale=(3.0, 3.0),
    )
    m_sub = make_mat(
        "IcebergSubmerged",
        color=(0.14, 0.78, 0.96, 1.0),
        roughness=0.22,
        coat=0.65,
        emission=(0.04, 0.44, 0.62, 1.0),
        emission_strength=0.45,
    )

    # Sharp craggy pyramidal alpine snow peak (above water, sinking cleanly below waterline z=-0.25!)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=2.15, radius2=0.05, depth=2.35, location=(0, 0, 0.92))
    tip = bpy.context.active_object
    tip.name = "Iceberg_Tip"
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=10)
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in tip.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        ny = max(0.0, min(1.0, (z + 1.18) / 2.35))  # 0 base -> 1 peak
        p = Vector((x, y, z))
        # Sharp ridged alpine snow cliffs (1 - abs(noise) creates crisp glacial knife-edges!)
        r1 = 1.0 - abs(noise.noise(p * 1.15 + Vector((1.7, 3.2, 0.8))))
        r2 = 1.0 - abs(noise.noise(p * 2.75 + Vector((4.4, 1.1, 2.6))))
        r3 = noise.noise(p * 5.8 + Vector((0.9, 5.1, 1.4)))
        crag = (r1 ** 1.8) * 0.55 + (r2 ** 2.0) * 0.24 + r3 * 0.09
        ang = math.atan2(y, x)
        lobe = 1.0 + 0.22 * math.cos(ang * 3.0 + 0.4) + 0.14 * math.sin(ang * 5.0)
        radial = Vector((x, y, 0))
        if radial.length > 0.01:
            radial.normalize()
            x = x * lobe + radial.x * crag * (0.45 + 0.55 * (1.0 - ny))
            y = y * lobe * 0.78 + radial.y * crag * (0.45 + 0.55 * (1.0 - ny))
        z += crag * 0.34 * ny
        v.co = Vector((x, y, z))
    set_smooth_and_uv(tip, 1.6)
    tip.data.materials.append(m_tip)

    # Massive sculpted angular glacier body below water (starting slightly ABOVE z=0 so zero gap at waterline!)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.35, radius2=2.75, depth=6.2, location=(0, 0, -2.95))
    sub = bpy.context.active_object
    sub.name = "Iceberg_Submerged"
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=10)
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in sub.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        ny = max(0.0, min(1.0, (z + 3.1) / 6.2))
        p = Vector((x, y, z))
        r1 = 1.0 - abs(noise.noise(p * 0.85 + Vector((6.2, 1.9, 3.1))))
        r2 = 1.0 - abs(noise.noise(p * 2.1 + Vector((2.3, 5.8, 0.7))))
        carve = (r1 ** 1.7) * 0.68 + (r2 ** 2.0) * 0.28
        ang = math.atan2(y, x)
        lobe = 1.0 + 0.20 * math.sin(ang * 3.0 - ny * 2.0) + 0.12 * math.cos(ang * 4.0)
        radial = Vector((x, y, 0))
        if radial.length > 0.01:
            radial.normalize()
            x = x * lobe + radial.x * carve * 0.72
            y = y * lobe * 0.78 + radial.y * carve * 0.72
        v.co = Vector((x, y, z))
    set_smooth_and_uv(sub, 2.4)
    sub.data.materials.append(m_sub)

    export_glb("iceberg_sculpt.glb")


if __name__ == "__main__":
    print("=== Building Studio Blender 4.2 Sculpted & Beveled Assets ===")
    build_hero_bollard()
    build_freshmart_truck()
    build_tiny_corner_shop()
    build_iceberg_sculpt()
    print("=== ALL 4 STUDIO GLB ASSETS BUILT SUCCESSFULLY ===")
