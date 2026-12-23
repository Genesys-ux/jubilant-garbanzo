"""
Extract, chroma-key (including enclosed limb holes), despill, add Segment Zero
die-cut cardboard sticker rim, and normalize horizontal center + foot baseline
for all 9 full-body character poses.
"""
import os
import numpy as np
from PIL import Image, ImageFilter

ART_DIR = r"C:\Users\lutfi\.gemini\antigravity\brain\209f3053-f31f-4e44-b887-d60f084ce0a6"
OUT_DIR = r"c:\Users\lutfi\Downloads\ese\public\chars\poses"
QA_DIR = os.path.join(ART_DIR, "charref")
os.makedirs(OUT_DIR, exist_ok=True)

OLDMAN_SRC = os.path.join(ART_DIR, "oldman_poses_1797956573769.jpg")
DRIVER_SRC = os.path.join(ART_DIR, "driver_poses_1797956743373.jpg")
KIDS_SRC = os.path.join(ART_DIR, "kids_poses_1797956531528.jpg")


def key_green(im: Image.Image) -> Image.Image:
    """Clean continuous alpha key + green despill for #00FF00 background (including enclosed holes)."""
    arr = np.array(im.convert("RGB"), dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    max_rb = np.maximum(r, b)
    excess = g - max_rb

    # Pure foreground where excess <= 14; pure background where excess >= 120
    alpha = 1.0 - np.clip((excess - 14.0) / 106.0, 0.0, 1.0)
    # Suppress green spill on semi-transparent & edge pixels
    edge_mask = excess > 8.0
    g_clean = np.where(edge_mask, np.minimum(g, max_rb + 4.0), g)

    # Zero out tiny isolated noise specks (< 25 alpha)
    alpha = np.where(alpha < 0.08, 0.0, alpha)

    rgba = np.stack([r, g_clean, b, alpha * 255.0], axis=-1)
    return Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), mode="RGBA")


def key_magenta(im: Image.Image) -> Image.Image:
    """Clean continuous alpha key + magenta despill for #FF00FF background (including enclosed holes)."""
    arr = np.array(im.convert("RGB"), dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    min_rb = np.minimum(r, b)
    excess = min_rb - g

    # Note: Old Man's muted brick-red collar tie has low B (~55) and G (~50), so min_rb - g ~ 5!
    # Pure #FF00FF background has min_rb - g ~ 245.
    alpha = 1.0 - np.clip((excess - 26.0) / 115.0, 0.0, 1.0)
    edge_mask = excess > 18.0
    r_clean = np.where(edge_mask, np.minimum(r, g + 14.0), r)
    b_clean = np.where(edge_mask, np.minimum(b, g + 16.0), b)

    alpha = np.where(alpha < 0.08, 0.0, alpha)

    # Also clean any faint pinkish pixels on the pure white face above mustache (ensuring 100% pure white face)
    # White face pixels have R>225, G>210, B>210; if R-G > 8 and G > 205, neutralize to pure white!
    pinkish_white = (alpha > 0.9) & (r > 225) & (g > 205) & (b > 205) & ((r - g) > 7)
    r_clean = np.where(pinkish_white, 255.0, r_clean)
    g_clean = np.where(pinkish_white, 255.0, g)
    b_clean = np.where(pinkish_white, 255.0, b_clean)

    rgba = np.stack([r_clean, g_clean, b_clean, alpha * 255.0], axis=-1)
    return Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), mode="RGBA")


def split_columns(im_rgba: Image.Image, expected_count: int):
    """Split horizontal sprite sheet into `expected_count` character columns via vertical alpha projection."""
    alpha = np.array(im_rgba)[..., 3]
    col_has_fg = (alpha > 32).sum(axis=0) > 5

    segments = []
    in_seg = False
    start = 0
    for x, val in enumerate(col_has_fg):
        if val and not in_seg:
            in_seg = True
            start = x
        elif not val and in_seg:
            in_seg = False
            if x - start > 40:
                segments.append((start, x))
    if in_seg and len(col_has_fg) - start > 40:
        segments.append((start, len(col_has_fg)))

    assert len(segments) == expected_count, f"Expected {expected_count} segments, found {len(segments)}: {segments}"

    crops = []
    for x0, x1 in segments:
        sub = im_rgba.crop((x0, 0, x1, im_rgba.height))
        bbox = sub.getbbox()
        crops.append(sub.crop(bbox))
    return crops


def add_diecut_cardboard_rim(sprite: Image.Image, rim_px: int = 4) -> Image.Image:
    """
    Add Segment Zero's signature crisp physical die-cut paper/cardboard rim outside
    the dark charcoal-plum ink contour:
    - Warm sunlit cream-paper highlight rim (#F2EDE4) around the silhouette
    - Subtle cool shaded cardboard bevel (#7A747E) offset (+2, +3) on bottom-right
    """
    pad = rim_px + 8
    w, h = sprite.width + pad * 2, sprite.height + pad * 2
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base.paste(sprite, (pad, pad))

    a = base.split()[3]
    # Hard mask of character silhouette to dilate cleanly without magnifying faint noise
    solid_a = a.point(lambda v: 255 if v > 110 else 0)

    # Dilate for warm paper die-cut sticker rim
    rim_mask = solid_a.filter(ImageFilter.MaxFilter(rim_px * 2 + 1))
    rim_mask = rim_mask.filter(ImageFilter.GaussianBlur(0.85))
    rim_mask = rim_mask.point(lambda v: min(255, int(v * 1.35)) if v > 35 else 0)

    # Offset cool cardboard edge thickness (+2px right, +3px down)
    bevel_mask = Image.new("L", (w, h), 0)
    bevel_mask.paste(rim_mask, (2, 3))

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Bottom-right cardboard thickness bevel
    bevel_layer = Image.new("RGBA", (w, h), (88, 82, 96, 255))
    bevel_layer.putalpha(bevel_mask)
    out = Image.alpha_composite(out, bevel_layer)

    # 2. Crisp warm sunlit die-cut paper border
    paper_layer = Image.new("RGBA", (w, h), (242, 238, 230, 255))
    paper_layer.putalpha(rim_mask)
    out = Image.alpha_composite(out, paper_layer)

    # 3. Original despilled hand-inked character artwork on top
    out = Image.alpha_composite(out, base)
    return out.crop(out.getbbox())


def torso_center_x(im: Image.Image) -> float:
    """
    Compute horizontal center X of the head band (top 10%..26% of sprite height,
    strictly above any outstretched arms) so pose swaps & flipX align to 1px!
    """
    a = np.array(im)[..., 3] > 128
    h, w = a.shape
    band = a[int(h * 0.10) : int(h * 0.26), :]
    xs = np.where(band)[1]
    if len(xs) == 0:
        return w / 2.0
    return float(np.percentile(xs, 50))


def head_to_torso_height(im: Image.Image) -> int:
    """Full pixel height of cropped sprite (head top to lowest boot sole)."""
    return im.height


def pack_normalized(
    sprites: list[Image.Image],
    names: list[str],
    canvas_size: tuple[int, int],
    target_heights: list[int],
    anchor_x: int,
    foot_y: int,
):
    cw, ch = canvas_size
    saved = []
    for sp, name, th in zip(sprites, names, target_heights):
        rimmed = add_diecut_cardboard_rim(sp, rim_px=3)
        scale = th / float(rimmed.height)
        nw = max(1, int(round(rimmed.width * scale)))
        nh = max(1, int(round(rimmed.height * scale)))
        resized = rimmed.resize((nw, nh), Image.Resampling.LANCZOS)

        cx = torso_center_x(resized)
        paste_x = int(round(anchor_x - cx))
        paste_y = foot_y - nh

        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        canvas.paste(resized, (paste_x, paste_y), resized)
        out_path = os.path.join(OUT_DIR, f"{name}.png")
        canvas.save(out_path)
        print(f"Saved {name}.png ({cw}x{ch}), scaled=({nw}x{nh}), paste=({paste_x},{paste_y})")
        saved.append((name, canvas))
    return saved


def main():
    oldman_crops = split_columns(key_magenta(Image.open(OLDMAN_SRC)), 2)
    driver_crops = split_columns(key_green(Image.open(DRIVER_SRC)), 3)
    kids_crops = split_columns(key_green(Image.open(KIDS_SRC)), 4)

    all_saved = []
    # Normalize Old Man poses onto 1040x1100 with spine centered at x=520, boots at y=1092
    all_saved += pack_normalized(
        oldman_crops,
        ["oldman_weary", "oldman_stern"],
        canvas_size=(1040, 1100),
        target_heights=[1020, 1020],
        anchor_x=520,
        foot_y=1092,
    )

    # Normalize Driver poses onto 1040x1100 with spine centered at x=520, boots at y=1092
    all_saved += pack_normalized(
        driver_crops,
        ["driver_walk_a", "driver_walk_b", "driver_laugh"],
        canvas_size=(1040, 1100),
        target_heights=[1025, 1025, 1025],
        anchor_x=520,
        foot_y=1092,
    )

    # Normalize Kids poses onto 900x1000 with spine centered at x=450, boots at y=992
    all_saved += pack_normalized(
        kids_crops,
        ["kid_pink_watch", "kid_blue_watch", "kid_pink_shock", "kid_blue_shock"],
        canvas_size=(900, 1000),
        target_heights=[900, 940, 910, 950],
        anchor_x=450,
        foot_y=992,
    )

    # Build a dark/street-toned QA contact sheet to inspect edges, die-cut rims, & alignment!
    cols = 5
    rows = 2
    tw, th = 300, 370
    qa = Image.new("RGBA", (cols * tw, rows * th), (58, 62, 74, 255))
    # Draw subtle checkerboard + red baseline indicator
    qpx = qa.load()
    for y in range(qa.height):
        for x in range(qa.width):
            if ((x // 24) + (y // 24)) % 2 == 0:
                qpx[x, y] = (46, 50, 60, 255)

    for idx, (name, im) in enumerate(all_saved):
        r = idx // cols
        c = idx % cols
        thumb = im.resize((tw, th), Image.Resampling.LANCZOS)
        cell = Image.new("RGBA", (cols * tw, rows * th), (0, 0, 0, 0))
        cell.paste(thumb, (c * tw, r * th))
        qa = Image.alpha_composite(qa, cell)

    qa_path = os.path.join(QA_DIR, "extracted_poses_qa.png")
    qa.convert("RGB").save(qa_path)
    print("Saved QA sheet:", qa_path)


if __name__ == "__main__":
    main()
