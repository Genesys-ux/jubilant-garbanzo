"""
Clean magenta (#FF00FF) chroma-key + edge despill + bounding-box crop
for Nano Banana 2.5D hand-inked character outfit & prop sheets.
"""
import os
from collections import deque
from PIL import Image

ART_DIR = r"C:\Users\lutfi\.gemini\antigravity\brain\209f3053-f31f-4e44-b887-d60f084ce0a6"
OUT_DIR = r"c:\Users\lutfi\Downloads\ese\public\chars"
os.makedirs(OUT_DIR, exist_ok=True)


def key_magenta(img: Image.Image) -> Image.Image:
    im = img.convert("RGBA")
    w, h = im.size
    px = im.load()

    def mag_score(r, g, b):
        # High when pixel is magenta (high R & B, low G)
        return min(r, b) - g

    # Flood-fill from image border so any interior pinkish colors (ham/tomato/bow-tie) stay 100% intact!
    visited = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if mag_score(r, g, b) > 55:
                visited[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            idx = y * w + x
            if not visited[idx]:
                r, g, b, _ = px[x, y]
                if mag_score(r, g, b) > 55:
                    visited[idx] = 1
                    q.append((x, y))

    while q:
        x, y = q.popleft()
        px[x, y] = (0, 0, 0, 0)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    r, g, b, _ = px[nx, ny]
                    if mag_score(r, g, b) > 38:
                        visited[idx] = 1
                        q.append((nx, ny))

    # 2-pass edge fringe anti-alias & magenta despill along contour boundary
    for _ in range(2):
        border_changes = []
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                r, g, b, a = px[x, y]
                if a == 0:
                    continue
                # Check if adjacent to transparent pixel
                has_trans = (
                    px[x - 1, y][3] == 0
                    or px[x + 1, y][3] == 0
                    or px[x, y - 1][3] == 0
                    or px[x, y + 1][3] == 0
                )
                if has_trans:
                    ms = mag_score(r, g, b)
                    if ms > 16:
                        # Remove magenta spill by clamping R & B down near G and feathering alpha
                        new_a = max(0, min(255, int(a * (1.0 - min(1.0, (ms - 10) / 85.0)))))
                        cap = g + 12
                        nr = min(r, cap)
                        nb = min(b, cap)
                        border_changes.append((x, y, (nr, g, nb, new_a)))
        for x, y, col in border_changes:
            px[x, y] = col

    # Also flood-fill enclosed magenta holes (e.g., inside earmuffs arch if any)
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            r, g, b, a = px[x, y]
            if a > 0 and mag_score(r, g, b) > 125 and r > 180 and b > 180 and g < 85:
                px[x, y] = (0, 0, 0, 0)

    return im


def crop_tight(im: Image.Image, pad=8) -> Image.Image:
    bbox = im.getbbox()
    if not bbox:
        return im
    x0 = max(0, bbox[0] - pad)
    y0 = max(0, bbox[1] - pad)
    x1 = min(im.width, bbox[2] + pad)
    y1 = min(im.height, bbox[3] + pad)
    return im.crop((x0, y0, x1, y1))


def process_all():
    oldman = crop_tight(key_magenta(Image.open(os.path.join(ART_DIR, "raw_oldman_torso_right_1797953321873.jpg"))))
    oldman.save(os.path.join(OUT_DIR, "oldman_torso.png"))
    print("saved oldman_torso.png", oldman.size)

    driver = crop_tight(key_magenta(Image.open(os.path.join(ART_DIR, "raw_driver_torso_1797953269694.jpg"))))
    driver.save(os.path.join(OUT_DIR, "driver_torso.png"))
    print("saved driver_torso.png", driver.size)

    sheet = Image.open(os.path.join(ART_DIR, "raw_props_sheet_1797953274315.jpg"))
    sw, sh = sheet.size
    quads = {
        "cap_freshmart.png": (0, 0, sw // 2, sh // 2),
        "sandwich.png": (sw // 2, 0, sw, sh // 2),
        "boot.png": (0, sh // 2, sw // 2, sh),
        "earmuffs.png": (sw // 2, sh // 2, sw, sh),
    }
    for name, box in quads.items():
        part = crop_tight(key_magenta(sheet.crop(box)))
        part.save(os.path.join(OUT_DIR, name))
        print(f"saved {name}", part.size)


if __name__ == "__main__":
    process_all()
