"""
Ultra-detailed Blender 4.2 Hero Vehicle (FreshMart Delivery Truck with transparent see-through cab interior,
detailed steering wheel, dashboard, seats, rear cab window, 7-slat chrome grille, recessed radiator core,
fluted twin headlight lenses, ribbed amber turn signals, multi-piece stepped bumper, leaf springs,
hinged breakaway headlight pods + deep V-crumple engine exposure!) AND Hero 3D Pigeon GLB!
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


def build_detailed_freshmart_truck():
    clear_scene()

    # Realistic sleek glossy automotive painted cab (smooth sheetmetal, no corrugated ribs!)
    m_white = make_mat(
        "TruckCabWhite",
        color=(0.82, 0.79, 0.76, 1.0),
        roughness=0.20,
        metallic=0.04,
        coat=0.95,
        coat_rough=0.10,
    )
    m_white_clean = make_mat("TruckBoxWhite", color=(0.85, 0.82, 0.79, 1.0), roughness=0.24, coat=0.88, coat_rough=0.14)
    m_trim = make_mat("TruckRubberTrim", color=(0.055, 0.058, 0.068, 1.0), roughness=0.58, metallic=0.12)
    m_steel = make_mat("TruckDarkSteel", color=(0.09, 0.098, 0.11, 1.0), roughness=0.40, metallic=0.78)
    m_chrome = make_mat("TruckChrome", color=(0.90, 0.92, 0.95, 1.0), roughness=0.10, metallic=0.98)
    m_red = make_mat("TruckRed", color=(0.72, 0.04, 0.03, 1.0), roughness=0.26, coat=0.85)
    m_orange = make_mat("TruckOrange", color=(0.88, 0.24, 0.02, 1.0), roughness=0.26, coat=0.85)
    # CRYSTAL-CLEAR TRANSPARENT WINDSHIELD GLASS so camera sees STRAIGHT THROUGH INTO DETAILED CAB INTERIOR!
    m_glass = make_mat("TruckClearGlass", color=(0.78, 0.88, 0.96, 1.0), roughness=0.04, metallic=0.05, coat=1.0, alpha=0.18)
    m_hl_lens = make_mat("TruckHeadlightGlow", color=(1.0, 0.97, 0.86, 1.0), roughness=0.08, emission=(1.0, 0.94, 0.74, 1.0), emission_strength=3.4)
    m_amber = make_mat("TruckAmberRibbed", color=(1.0, 0.44, 0.02, 1.0), roughness=0.18, coat=0.9, emission=(1.0, 0.40, 0.02, 1.0), emission_strength=1.9)
    m_tire = make_mat("TruckTire", color=(0.04, 0.042, 0.048, 1.0), roughness=0.88, metallic=0.02)
    m_rim = make_mat("TruckRim", color=(0.66, 0.70, 0.75, 1.0), roughness=0.24, metallic=0.90)
    m_snow = make_mat("TruckSnow", color=(0.90, 0.94, 0.98, 1.0), roughness=0.68)
    m_leather = make_mat("CabLeatherSeat", color=(0.18, 0.095, 0.06, 1.0), roughness=0.52, coat=0.25)
    m_dash = make_mat("CabDashboard", color=(0.10, 0.11, 0.13, 1.0), roughness=0.68)
    m_headliner = make_mat("CabHeadliner", color=(0.56, 0.54, 0.50, 1.0), roughness=0.85)
    m_gauge = make_mat("CabGaugeGlow", color=(1.0, 0.72, 0.20, 1.0), roughness=0.2, emission=(1.0, 0.65, 0.12, 1.0), emission_strength=1.8)
    m_radiator = make_mat("EngineRadiator", color=(0.16, 0.17, 0.19, 1.0), roughness=0.50, metallic=0.82)
    m_copper = make_mat("EnginePipe", color=(0.45, 0.22, 0.08, 1.0), roughness=0.45, metallic=0.78)

    # =========================================================================
    # A. DETAILED SEE-THROUGH CAB INTERIOR (visible straight through windshield!)
    #    Note: Blender -Y faces Three.js +Z (forward). Z is up!
    # =========================================================================
    # Floor pan + light-colored headliner ceiling (makes interior clearly readable through windshield!)
    add_box("CabInt_Floor", (1.92, 1.38, 0.08), (0, -1.62, 0.88), mat=m_dash, bevel=0.01, segs=2)
    add_box("CabInt_Headliner", (1.92, 1.36, 0.06), (0, -1.62, 2.25), mat=m_headliner, bevel=0.01, segs=2)
    # Rear cab bulkhead with a REAL transparent rear window cutout (left/right/bottom/top walls) so light & street show through!
    add_box("CabInt_RearBot", (1.96, 0.10, 0.76), (0, -0.94, 1.24), mat=m_headliner, bevel=0.015, segs=2)
    add_box("CabInt_RearTop", (1.96, 0.10, 0.24), (0, -0.94, 2.16), mat=m_headliner, bevel=0.015, segs=2)
    for sgn in (-1, 1):
        add_box(f"CabInt_RearSide_{sgn}", (0.34, 0.10, 0.62), (sgn * 0.81, -0.94, 1.76), mat=m_headliner, bevel=0.015, segs=2)

    # Sculpted Dashboard Console + Instrument Binnacle + Glowing Digital Clock (08:14) + Center Console!
    add_box("CabInt_DashMain", (1.88, 0.42, 0.28), (0, -2.08, 1.30), mat=m_dash, bevel=0.04, segs=3)
    add_box("CabInt_DashHood", (0.58, 0.30, 0.16), (0.46, -2.06, 1.46), mat=m_dash, bevel=0.035, segs=3)
    add_box("CabInt_ClockPod", (0.28, 0.14, 0.12), (-0.02, -2.05, 1.47), mat=m_dash, bevel=0.02, segs=2)
    add_box("CabInt_ClockScreen", (0.20, 0.02, 0.07), (-0.02, -1.97, 1.47), mat=m_gauge, bevel=0.005, segs=2)
    # Center tunnel + gearstick + handbrake
    add_box("CabInt_Tunnel", (0.34, 0.92, 0.26), (0, -1.52, 1.02), mat=m_dash, bevel=0.03, segs=2)
    add_cyl("CabInt_GearStick", 0.014, 0.38, (-0.02, -1.68, 1.26), rot=(-0.18, 0, 0), verts=10, mat=m_chrome, bevel=0.002)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.036, location=(-0.02, -1.71, 1.45))
    bpy.context.active_object.data.materials.append(m_trim)

    # 3-Spoke Detailed Steering Wheel + Steering Column (clearly visible through cracked windshield!)
    add_cyl("CabInt_SteerCol", 0.036, 0.38, (0.46, -1.95, 1.38), rot=(0.95, 0, 0), verts=14, mat=m_trim, bevel=0.005)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.19, minor_radius=0.024, major_segments=28, minor_segments=10,
        location=(0.46, -1.84, 1.54), rotation=(0.95, 0, 0)
    )
    sw = bpy.context.active_object
    sw.name = "CabInt_SteeringWheel"
    set_smooth_and_uv(sw)
    sw.data.materials.append(m_trim)
    add_cyl("CabInt_SteerHub", 0.068, 0.045, (0.46, -1.84, 1.54), rot=(0.95, 0, 0), verts=18, mat=m_dash, bevel=0.01)
    for ang in (0.0, 2.1, -2.1):
        add_box(
            f"CabInt_Spoke_{ang:.1f}", (0.028, 0.16, 0.02),
            (0.46 + math.sin(ang) * 0.08, -1.84, 1.54 - math.cos(ang) * 0.05),
            rot=(0.95, 0, ang), mat=m_steel, bevel=0.004, segs=2
        )

    # Detailed Driver & Passenger Quilted Brown Leather Seats with Bolsters & Headrests!
    for sx in (-0.48, 0.48):
        add_box(f"Seat_Cushion_{sx:.2f}", (0.54, 0.50, 0.16), (sx, -1.42, 1.06), mat=m_leather, bevel=0.045, segs=3)
        add_box(f"Seat_Back_{sx:.2f}", (0.52, 0.16, 0.68), (sx, -1.16, 1.44), rot=(0.14, 0, 0), mat=m_leather, bevel=0.045, segs=3)
        add_box(f"Seat_Headrest_{sx:.2f}", (0.28, 0.12, 0.22), (sx, -1.12, 1.90), rot=(0.1, 0, 0), mat=m_leather, bevel=0.035, segs=3)
        for rx in (-0.07, 0.07):
            add_cyl(f"Seat_Post_{sx:.2f}_{rx:.2f}", 0.01, 0.12, (sx + rx, -1.13, 1.79), verts=8, mat=m_chrome, bevel=0.001)

    # Interior Rear-View Mirror + Sun Visors hanging at top of windshield!
    add_cyl("CabInt_MirrorStem", 0.012, 0.14, (0, -2.14, 2.16), verts=10, mat=m_trim, bevel=0.002)
    add_box("CabInt_RearMirror", (0.24, 0.04, 0.075), (0, -2.12, 2.08), mat=m_trim, bevel=0.012, segs=2)
    for vx in (-0.48, 0.48):
        add_box(f"CabInt_Visor_{vx:.2f}", (0.56, 0.18, 0.025), (vx, -2.14, 2.20), rot=(-0.25, 0, 0), mat=m_headliner, bevel=0.008, segs=2)

    # =========================================================================
    # B. EXPOSED ENGINE BAY & RADIATOR CORE (sits right behind front grille, revealed on crash!)
    # =========================================================================
    add_box("Engine_RadiatorCore", (1.28, 0.16, 0.56), (0, -1.94, 0.80), mat=m_radiator, bevel=0.015, segs=2)
    for ri in range(9):
        add_box(f"Engine_Fin_{ri}", (1.24, 0.04, 0.022), (0, -2.02, 0.56 + ri * 0.06), mat=m_steel, bevel=0.004, segs=2)
    # Tangled engine pipes & fan shroud behind radiator
    add_cyl("Engine_FanShroud", 0.24, 0.14, (0.05, -1.82, 0.82), rot=(math.pi / 2, 0, 0), verts=22, mat=m_trim, bevel=0.015)
    add_cyl("Engine_PipeL", 0.032, 0.58, (-0.38, -1.86, 0.92), rot=(0.4, 0.6, 0), verts=12, mat=m_copper, bevel=0.004)
    add_cyl("Engine_PipeR", 0.028, 0.62, (0.36, -1.84, 0.72), rot=(-0.3, -0.5, 0), verts=12, mat=m_steel, bevel=0.004)

    # =========================================================================
    # C. ULTRA-DETAILED CAB SHELL + SCULPTED CRUMPLE ZONE
    # =========================================================================
    deform_parts = []

    # Sculpted curved lower front nose apron + subtle recess line under windshield
    apron = add_box("Cab_FrontApron", (2.06, 0.36, 0.90), (0, -2.18, 0.94), mat=m_white, bevel=0.065, segs=4)
    deform_parts.append(apron)

    # Upper windshield intake vent slots (just like ref_03_truck_park!)
    for side in (-1, 1):
        for vi in range(5):
            vx = side * (0.58 + vi * 0.075)
            slot = add_box(f"Cab_VentSlot_{side}_{vi}", (0.032, 0.04, 0.075), (vx, -2.355, 1.24), mat=m_trim, bevel=0.005, segs=2)
            deform_parts.append(slot)

    # Molded Roof Brow + Drip Rails + Corner Marker Lamps
    roof = add_box("Cab_Roof", (2.08, 1.56, 0.30), (0, -1.62, 2.40), mat=m_white, bevel=0.075, segs=4)
    drip_front = add_box("Cab_DripRail", (2.10, 0.08, 0.05), (0, -2.35, 2.26), mat=m_trim, bevel=0.015, segs=2)
    deform_parts.extend([roof, drip_front])

    # Slender Beveled A-Pillars + Framed Side Doors with Open Side Windows + Molded Wheel Arches + Steps!
    for side in (-1, 1):
        pillar = add_box(f"Cab_APillar_{side}", (0.11, 0.14, 0.94), (side * 0.985, -2.29, 1.82), rot=(0.08, 0, 0), mat=m_white, bevel=0.032, segs=3)
        door_bot = add_box(f"Cab_DoorBot_{side}", (0.12, 1.32, 0.88), (side * 0.99, -1.56, 1.02), mat=m_white, bevel=0.035, segs=3)
        door_bpillar = add_box(f"Cab_BPillar_{side}", (0.12, 0.24, 1.72), (side * 0.99, -1.02, 1.48), mat=m_white, bevel=0.035, segs=3)
        door_handle = add_box(f"Cab_Handle_{side}", (0.04, 0.16, 0.045), (side * 1.06, -1.32, 1.28), mat=m_trim, bevel=0.01, segs=2)
        stripe_r = add_box(f"Cab_StripeR_{side}", (0.025, 1.28, 0.13), (side * 1.055, -1.56, 1.14), mat=m_red, bevel=0.005, segs=2)
        stripe_o = add_box(f"Cab_StripeO_{side}", (0.025, 1.28, 0.065), (side * 1.055, -1.56, 1.03), mat=m_orange, bevel=0.005, segs=2)
        # Sculpted wheel arch flare + side step
        arch_top = add_box(f"Cab_Arch_{side}", (0.18, 0.96, 0.12), (side * 1.02, -1.52, 0.90), mat=m_trim, bevel=0.035, segs=3)
        step = add_box(f"Cab_Step_{side}", (0.16, 0.42, 0.05), (side * 0.98, -1.52, 0.36), mat=m_steel, bevel=0.01, segs=2)
        deform_parts.extend([pillar, door_bot, door_bpillar, door_handle, stripe_r, stripe_o, arch_top, step])

        # Multi-Arm Commercial Truck Wing Mirrors (upper + lower tubular brackets + sculpted mirror housing + wide-angle lower pod!)
        arm_t = add_cyl(f"MirrorArmT_{side}", 0.015, 0.28, (side * 1.13, -2.14, 2.02), rot=(0, math.pi / 2, 0), verts=12, mat=m_trim, bevel=0.002)
        arm_b = add_cyl(f"MirrorArmB_{side}", 0.015, 0.28, (side * 1.13, -2.14, 1.56), rot=(0, math.pi / 2, 0), verts=12, mat=m_trim, bevel=0.002)
        arm_v = add_cyl(f"MirrorArmV_{side}", 0.015, 0.48, (side * 1.26, -2.14, 1.79), verts=12, mat=m_trim, bevel=0.002)
        m_main = add_box(f"MirrorMain_{side}", (0.10, 0.13, 0.34), (side * 1.24, -2.16, 1.86), mat=m_trim, bevel=0.028, segs=3)
        m_conv = add_box(f"MirrorConv_{side}", (0.09, 0.11, 0.14), (side * 1.24, -2.16, 1.60), mat=m_trim, bevel=0.022, segs=3)
        deform_parts.extend([arm_t, arm_b, arm_v, m_main, m_conv])

    # Heavy Multi-Piece Stepped Front Bumper (upper steel rail + white valence strip + lower bumper + rubber corner caps + fog blocks!)
    bumper_main = add_box("Cab_BumperMain", (2.12, 0.30, 0.22), (0, -2.32, 0.46), mat=m_trim, bevel=0.038, segs=4)
    bumper_val = add_box("Cab_BumperVal", (2.06, 0.16, 0.075), (0, -2.37, 0.59), mat=m_white, bevel=0.02, segs=3)
    bumper_lip = add_box("Cab_BumperLip", (1.96, 0.16, 0.065), (0, -2.41, 0.34), mat=m_chrome, bevel=0.018, segs=3)
    deform_parts.extend([bumper_main, bumper_val, bumper_lip])
    for side in (-1, 1):
        cap = add_box(f"BumperCap_{side}", (0.24, 0.34, 0.24), (side * 0.99, -2.30, 0.46), mat=m_trim, bevel=0.04, segs=3)
        fog = add_box(f"BumperFog_{side}", (0.18, 0.08, 0.09), (side * 0.78, -2.46, 0.46), mat=m_steel, bevel=0.015, segs=2)
        deform_parts.extend([cap, fog])

    # Deep 7-Slat Chrome/Gunmetal Radiator Grille + Molded Surround Frame
    grille_frame = add_box("Cab_GrilleFrame", (1.36, 0.10, 0.44), (0, -2.34, 0.82), mat=m_trim, bevel=0.02, segs=2)
    deform_parts.append(grille_frame)
    for gi in range(7):
        gz = 0.64 + gi * 0.058
        slat = add_box(f"Cab_GrilleSlat_{gi}", (1.28, 0.055, 0.022), (0, -2.40, gz), mat=m_chrome if gi % 2 == 0 else m_steel, bevel=0.007, segs=2)
        deform_parts.append(slat)

    # Recessed Beveled Chrome Apple Emblem Bezel
    badge_ring = add_cyl("Cab_BadgeRing", 0.14, 0.065, (0, -2.38, 1.16), rot=(math.pi / 2, 0, 0), verts=36, mat=m_chrome, bevel=0.014)
    deform_parts.append(badge_ring)

    # Windshield Rubber Gasket Surround + Detailed Twin Wiper Arms
    ws_bot = add_box("WS_GasketBot", (1.98, 0.09, 0.085), (0, -2.34, 1.38), mat=m_trim, bevel=0.02, segs=2)
    ws_top = add_box("WS_GasketTop", (1.98, 0.09, 0.07), (0, -2.27, 2.25), mat=m_trim, bevel=0.02, segs=2)
    deform_parts.extend([ws_bot, ws_top])
    for wx in (-0.42, 0.34):
        piv = add_cyl(f"WS_Pivot_{wx:.2f}", 0.022, 0.04, (wx - 0.25, -2.38, 1.40), rot=(math.pi / 2, 0, 0), verts=10, mat=m_trim, bevel=0.004)
        wiper = add_box(f"WS_Wiper_{wx:.2f}", (0.64, 0.028, 0.024), (wx, -2.40, 1.44), rot=(0, 0.14, 0), mat=m_trim, bevel=0.005, segs=2)
        deform_parts.extend([piv, wiper])

    # Join deformable cab shell, apply world origin -> subdivide front zone -> sculpt deep V-Crumple Shape Key!
    bpy.ops.object.select_all(action="DESELECT")
    for obj in deform_parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = deform_parts[0]
    bpy.ops.object.join()
    cab = bpy.context.active_object
    cab.name = "Truck_CabFront"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(cab.data)
    front_edges = [e for e in bm.edges if any(v.co.y < -1.95 and v.co.z < 1.50 for v in e.verts)]
    bmesh.ops.subdivide_edges(bm, edges=front_edges, cuts=2, use_grid_fill=True)
    bmesh.update_edit_mesh(cab.data)
    bpy.ops.object.mode_set(mode="OBJECT")

    cab.shape_key_add(name="Basis", from_mix=False)
    sk = cab.shape_key_add(name="Crumple", from_mix=False)
    for idx, v in enumerate(cab.data.vertices):
        co = v.co.copy()
        if co.y < -1.65 and co.z < 1.48:
            wz = max(0.0, 1.0 - abs(co.z - 0.76) / 0.80)
            wy = max(0.0, min(1.0, (-co.y - 1.75) / 0.72))
            # Sharp V-fold center cavity wrapping tightly around Bollard #01 without clipping through it!
            center_factor = math.exp(-((co.x / 0.44) ** 2))
            indent_y = 0.74 * center_factor * wz * wy
            wing_factor = max(0.0, min(1.0, (abs(co.x) - 0.30) / 0.60))
            side_sign = 1.0 if co.x >= 0 else -1.0
            splay_x = side_sign * 0.18 * wing_factor * wz * wy
            droop_z = -0.18 * wing_factor * wz * wy + 0.05 * center_factor * wz * wy
            crinkle = noise.noise(co * 6.0) * 0.045 * wz * wy
            co.x += splay_x + crinkle * 0.4
            co.y += indent_y + crinkle
            co.z += droop_z + crinkle * 0.5
        sk.data[idx].co = co
    sk.value = 0.0

    # =========================================================================
    # D. SEPARATE HINGED TWIN-HEADLIGHT PODS (HeadlightPod_L, HeadlightPod_R)
    #    Built as separate rigid beveled assemblies so on crash they cleanly break & tilt ±24 deg like ref_04_crash!!
    # =========================================================================
    for side, pod_name in [(-1, "HeadlightPod_L"), (1, "HeadlightPod_R")]:
        pod_parts = []
        # Molded black steel housing + beveled chrome border trim
        housing = add_box("Pod_Box", (0.46, 0.20, 0.28), (0, 0, 0), mat=m_steel, bevel=0.032, segs=3)
        trim_ring = add_box("Pod_Trim", (0.43, 0.06, 0.25), (0, -0.09, 0), mat=m_chrome, bevel=0.015, segs=2)
        # Ribbed translucent amber turn signal bar on top
        sig_base = add_box("Pod_Sig", (0.44, 0.14, 0.088), (0, -0.02, 0.185), mat=m_amber, bevel=0.018, segs=3)
        pod_parts.extend([housing, trim_ring, sig_base])
        # Vertical plastic lens ribs across amber turn signal!
        for ri in range(7):
            rx = -0.18 + ri * 0.06
            rib = add_box(f"Pod_Rib_{ri}", (0.012, 0.02, 0.076), (rx, -0.092, 0.185), mat=m_orange, bevel=0.003, segs=2)
            pod_parts.append(rib)
        # Asymmetric twin round chrome headlights (outer larger lamp r=0.096, inner smaller lamp r=0.072 like ref_03/04!)
        outer_x = side * 0.105
        inner_x = -side * 0.105
        for lx, lr in [(outer_x, 0.096), (inner_x, 0.074)]:
            bezel = add_cyl(f"Pod_Bez_{lx:.2f}", lr, 0.065, (lx, -0.09, -0.005), rot=(math.pi / 2, 0, 0), verts=28, mat=m_chrome, bevel=0.012)
            cup = add_cyl(f"Pod_Cup_{lx:.2f}", lr * 0.80, 0.032, (lx, -0.112, -0.005), rot=(math.pi / 2, 0, 0), verts=24, mat=m_hl_lens, bevel=0.008)
            pod_parts.extend([bezel, cup])

        bpy.ops.object.select_all(action="DESELECT")
        for p in pod_parts:
            p.select_set(True)
        bpy.context.view_layer.objects.active = housing
        bpy.ops.object.join()
        pod = bpy.context.active_object
        pod.name = pod_name
        pod.location = (side * 0.84, -2.33, 0.80)

    # Crystal-Clear Transparent Windshield Glass (low alpha so detailed cab interior shows straight through!)
    add_box("Truck_Windshield", (1.88, 0.03, 0.86), (0, -2.30, 1.82), rot=(0.08, 0, 0), mat=m_glass, bevel=0.006, segs=2)

    # =========================================================================
    # E. ROOF REFRIGERATION UNIT, CARGO BOX, CHASSIS & 4 DETAILED TREADED WHEELS
    # =========================================================================
    add_box("Truck_FridgeBody", (1.60, 0.96, 0.44), (0, -1.42, 2.75), mat=m_white_clean, bevel=0.075, segs=4)
    for vx in (-0.43, 0.43):
        add_box(f"Truck_FridgeVent_{vx:.2f}", (0.50, 0.06, 0.24), (vx, -1.90, 2.76), mat=m_trim, bevel=0.015, segs=2)
        for li in range(4):
            add_box(f"FridgeLouver_{vx:.2f}_{li}", (0.46, 0.03, 0.018), (vx, -1.93, 2.68 + li * 0.05), mat=m_steel, bevel=0.004, segs=2)
    for mx in (-0.70, 0.70):
        add_box(f"Truck_RoofLight_{mx:.2f}", (0.10, 0.06, 0.075), (mx, -1.90, 2.84), mat=m_amber, bevel=0.015, segs=2)

    # Insulated Cargo Box + Extruded Aluminum Trim + Side Stripes + Roof Snow
    add_box("Truck_CargoBox", (2.18, 3.68, 2.10), (0, 1.08, 1.74), mat=m_white_clean, bevel=0.065, segs=4)
    for rz in (0.72, 2.77):
        add_box(f"Cargo_RailZ_{rz:.2f}", (2.22, 3.72, 0.065), (0, 1.08, rz), mat=m_chrome, bevel=0.015, segs=2)
    for side in (-1, 1):
        add_box(f"Cargo_Red_{side}", (0.02, 3.55, 0.16), (side * 1.095, 1.08, 0.92), mat=m_red, bevel=0.005, segs=2)
        add_box(f"Cargo_Org_{side}", (0.02, 3.55, 0.075), (side * 1.095, 1.08, 0.79), mat=m_orange, bevel=0.005, segs=2)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 1.08, 2.84))
    rsnow = bpy.context.active_object
    rsnow.name = "Truck_RoofSnow"
    rsnow.scale = (1.92, 3.35, 0.14)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=5)
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in rsnow.data.vertices:
        if v.co.z > 2.84:
            v.co.z += noise.noise(v.co * 2.2) * 0.055
    set_smooth_and_uv(rsnow)
    rsnow.data.materials.append(m_snow)

    # Undercarriage: Steel Ladder Frame + Front Axle + Leaf Springs + Fuel Tank + Mudflaps
    for cx in (-0.42, 0.42):
        add_box(f"Chassis_Rail_{cx:.2f}", (0.14, 4.75, 0.22), (cx, 0.15, 0.50), mat=m_steel, bevel=0.02, segs=2)
        add_box(f"Chassis_Spring_{cx:.2f}", (0.09, 1.15, 0.06), (cx * 1.5, -1.52, 0.44), mat=m_steel, bevel=0.01, segs=2)
    add_cyl("Chassis_FrontAxle", 0.065, 1.80, (0, -1.52, 0.42), rot=(0, math.pi / 2, 0), verts=16, mat=m_steel, bevel=0.01)
    add_cyl("Chassis_FuelTank", 0.22, 0.95, (-0.82, 0.05, 0.52), rot=(math.pi / 2, 0, 0), verts=20, mat=m_steel, bevel=0.02)

    # 4 Detailed Treaded Wheels
    for wname, wpos in [
        ("Wheel_FL", (-0.98, -1.52, 0.42)),
        ("Wheel_FR", (0.98, -1.52, 0.42)),
        ("Wheel_RL", (-0.98, 1.68, 0.42)),
        ("Wheel_RR", (0.98, 1.68, 0.42)),
    ]:
        parts = []
        tire = add_cyl(f"{wname}_Tire", 0.42, 0.28, (0, 0, 0), rot=(0, math.pi / 2, 0), verts=36, mat=m_tire, bevel=0.055)
        rim = add_cyl(f"{wname}_Rim", 0.24, 0.30, (0, 0, 0), rot=(0, math.pi / 2, 0), verts=28, mat=m_rim, bevel=0.02)
        side_dir = -1.0 if wpos[0] < 0 else 1.0
        hub = add_cyl(f"{wname}_Hub", 0.095, 0.07, (side_dir * 0.14, 0, 0), rot=(0, math.pi / 2, 0), verts=16, mat=m_steel, bevel=0.01)
        parts.extend([tire, rim, hub])
        for li in range(8):
            a = (li / 8.0) * math.tau
            lug = add_cyl(
                f"{wname}_Lug_{li}", 0.018, 0.035,
                (side_dir * 0.155, math.cos(a) * 0.155, math.sin(a) * 0.155),
                rot=(0, math.pi / 2, 0), verts=6, mat=m_steel, bevel=0.003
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


def build_hero_pigeon():
    """
    Charming, plump, clearly readable 3D stylized realistic Pigeon matching ref_02_driver.png!
    Origin at exact bottom of feet (Z = 0 in Blender -> Y = 0 in Three.js!). Total height ~0.27m, length ~0.36m.
    """
    clear_scene()
    m_body = make_mat("PigeonGrey", color=(0.38, 0.43, 0.52, 1.0), roughness=0.68)
    m_wing = make_mat("PigeonWing", color=(0.24, 0.28, 0.36, 1.0), roughness=0.72)
    m_bar = make_mat("PigeonDarkBar", color=(0.07, 0.08, 0.11, 1.0), roughness=0.78)
    m_neck = make_mat("PigeonIridescent", color=(0.14, 0.40, 0.38, 1.0), roughness=0.32, metallic=0.35, coat=0.55)
    m_purple = make_mat("PigeonNeckViolet", color=(0.34, 0.18, 0.36, 1.0), roughness=0.35, metallic=0.3)
    m_beak = make_mat("PigeonBeak", color=(0.82, 0.42, 0.12, 1.0), roughness=0.38)
    m_cere = make_mat("PigeonCere", color=(0.88, 0.85, 0.82, 1.0), roughness=0.65)
    m_feet = make_mat("PigeonPinkFeet", color=(0.76, 0.28, 0.30, 1.0), roughness=0.60)
    m_eye = make_mat("PigeonEye", color=(0.02, 0.02, 0.02, 1.0), roughness=0.05, coat=1.0)
    m_iris = make_mat("PigeonIris", color=(0.94, 0.48, 0.06, 1.0), roughness=0.2, emission=(0.9, 0.4, 0.05, 1.0), emission_strength=0.25)

    # Plump sculpted teardrop body (faces -Y in Blender -> +Z in Three.js)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=0.095, location=(0, 0.0, 0.135))
    body = bpy.context.active_object
    body.name = "Pigeon_Body"
    body.scale = (0.86, 1.48, 0.92)
    body.rotation_euler = (-0.28, 0, 0)
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    set_smooth_and_uv(body)
    body.data.materials.append(m_body)

    # Folded Left & Right Wings with twin signature dark pigeon wing bars!
    for side in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.088, location=(side * 0.068, 0.025, 0.138))
        w = bpy.context.active_object
        w.name = f"Pigeon_Wing_{side}"
        w.scale = (0.34, 1.38, 0.72)
        w.rotation_euler = (-0.30, side * 0.12, side * 0.15)
        bpy.ops.object.transform_apply(rotation=True, scale=True)
        set_smooth_and_uv(w)
        w.data.materials.append(m_wing)

        # Twin dark rock-dove wing bars
        for bi, by in enumerate([0.04, 0.085]):
            add_box(f"Pigeon_Bar_{side}_{bi}", (0.018, 0.024, 0.085), (side * 0.092, by, 0.125 - bi * 0.012), rot=(0.2, 0, side * 0.12), mat=m_bar, bevel=0.006, segs=2)

    # Layered Tail Feathers fan
    add_box("Pigeon_Tail", (0.085, 0.16, 0.022), (0, 0.175, 0.085), rot=(-0.38, 0, 0), mat=m_bar, bevel=0.008, segs=2)

    # Iridescent Green & Violet Neck Collar
    add_cyl("Pigeon_NeckGreen", 0.056, 0.065, (0, -0.092, 0.195), rot=(0.25, 0, 0), verts=22, mat=m_neck, bevel=0.015)
    add_cyl("Pigeon_NeckViolet", 0.062, 0.042, (0, -0.082, 0.172), rot=(0.28, 0, 0), verts=22, mat=m_purple, bevel=0.012)

    # Alert Sculpted Head + Orange Beak + White Cere + Bright Orange-Ringed Eyes!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=16, radius=0.056, location=(0, -0.108, 0.242))
    head = bpy.context.active_object
    head.name = "Pigeon_Head"
    head.scale = (0.90, 1.06, 0.96)
    bpy.ops.object.transform_apply(scale=True)
    set_smooth_and_uv(head)
    head.data.materials.append(m_body)

    # Beak pointing forward (-Y)
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.019, radius2=0.003, depth=0.056, location=(0, -0.176, 0.236), rotation=(-math.pi / 2 - 0.12, 0, 0))
    beak = bpy.context.active_object
    beak.name = "Pigeon_Beak"
    set_smooth_and_uv(beak)
    beak.data.materials.append(m_beak)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.015, location=(0, -0.156, 0.246))
    cere = bpy.context.active_object
    cere.scale = (1.1, 0.9, 0.7)
    bpy.ops.object.transform_apply(scale=True)
    cere.data.materials.append(m_cere)

    for side in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=10, radius=0.013, location=(side * 0.044, -0.130, 0.252))
        bpy.context.active_object.data.materials.append(m_iris)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=10, radius=0.0095, location=(side * 0.048, -0.133, 0.252))
        bpy.context.active_object.data.materials.append(m_eye)

    # Pink Legs & 3-Toed Feet planted cleanly at Z = 0.0!
    for side in (-1, 1):
        lx = side * 0.032
        add_cyl(f"Pigeon_Leg_{side}", 0.0075, 0.068, (lx, -0.01, 0.038), rot=(0.12, 0, 0), verts=10, mat=m_feet, bevel=0.002)
        for ta in (-0.42, 0.0, 0.42):
            add_cyl(
                f"Pigeon_Toe_{side}_{ta:.1f}", 0.005, 0.042,
                (lx + math.sin(ta) * 0.018, -0.025 - math.cos(ta) * 0.018, 0.006),
                rot=(math.pi / 2, 0, ta), verts=8, mat=m_feet, bevel=0.002
            )
        add_cyl(f"Pigeon_BackToe_{side}", 0.005, 0.026, (lx, 0.012, 0.006), rot=(math.pi / 2, 0, 0), verts=8, mat=m_feet, bevel=0.002)

    export_glb("pigeon_hero.glb")


if __name__ == "__main__":
    build_detailed_freshmart_truck()
    build_hero_pigeon()
    print("=== DETAILED TRUCK & HERO PIGEON BUILT ===")
