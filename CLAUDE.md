# Proyek: 5 Steel Posts vs FreshMart Truck (Segment Zero Style — Three.js + Remotion)

## Aturan Mutlak Produksi
- **Format**: 1080×1920 (9:16), 30 fps.
- **Determinisme**: Semua animasi WAJIB deterministik dari `useCurrentFrame()` + `interpolate()` / `spring()` / `random(seed)` dari `remotion`. Dilarang memakai `useFrame()`, `Math.random()`, `Date.now()`, atau simulasi fisika non-deterministik.
- **Masking Effect (Karakter vs Dunia)**:
  - Aset 3D lingkungan murni PBR (tanpa outline/garis tepi kartun).
  - Karakter 2D Billboard (kanvas `600×1000`, kaki di `y=975`, tinggi ~3,5× kepala, kepala putih `#ffffff` berbentuk kacang rasio `0,93`, mata oval hitam kecil di bawah kelopak datar tinggi & berdekatan, mulut minimalis, **TANPA hidung & TANPA rona pipi**, outline ungu-prem gelap `#201628–#2f1d28` lebih tebal di sisi bayangan bawah, melempar bayangan siluet nyata via `customDepthMaterial`, `toneMapped={false}` agar kepala selalu paling terang).
- **Kamera & Pacing**:
  - Ketinggian default 0,4–0,85 m (low-angle sinematik), FOV vertikal 55–68°.
  - Setiap shot wajib bergerak terarah (`push-in 0,15–0,35%/frame`, `0,6%/frame` pada kata penekanan) — tanpa *handheld float* acak. Shake hanya sinusoidal teredam saat tabrakan.
  - ASL 2,0–3,5 detik; tidak ada frame statis > 2,5 detik.
  - Selalu hadirkan 5 lapisan kedalaman: Sky (0–5%) → Far Background berkabut (10–20%) → Mid-Background (30–50%) → Active Layer hero + bollard (100%) → Foreground gelap/buram dekat lensa (110–150%).
- **Pencahayaan, ACES & QA Luma**:
  - Key light matahari pagi rendah hangat `#ffd29a`, hemisphere fill biru dingin `#9cc0ff`, HDRI `qwantani_morning_puresky_1k.hdr` intensity `0.55`, N8AO, Bloom pada lampu jalan/etalase/garis beban, DepthOfField bokeh latar depan/belakang.
  - Color grading: `ACES_FILMIC`, `exposure: 0.42` (dikalibrasi terhadap intensitas cahaya), `saturation: 1.2`, `contrast: 1.22`, `warmth: 0.07`, `vignette: 0.55`.
  - **Luma QA wajib**: rata-rata YAVG di rentang **100–130 / 255** (target **112**), kepala putih karakter = elemen paling terang.
- **Palet Terkunci (dari referensi)**:
  - Bollard: `#F9C102` (cat bubuk + clearcoat + speckle normal + grime bawah), pita reflektif `#FDF3E4`
  - Etalase toko: `#154E25` / `#092422`, huruf emas `#F7D896`
  - Bata Victoria: `#BB502C` (PBR `polyhaven-red_brick`)
  - Cobblestone jalan: `#564D5B` (PBR `polyhaven-square_cobblestone` + lapisan es/basah)
  - Trotoar: `#917560` (PBR `polyhaven-square_concrete_pavers`)
  - Langit: `#3E66A8 → #A9C6E8`

## Perintah Penting (Windows PowerShell: gunakan `npm.cmd` / `npx.cmd`)
- Preview Studio: `npx.cmd remotion studio`
- Render still frame tertentu: `npx.cmd remotion still BollardStory out/frame_0090.png --frame=90 --gl=angle`
- QA Luma & Side-by-Side: `node scripts/qa-luma.mjs out/frame_0090.png`
- Render MP4 penuh: `npx.cmd remotion render BollardStory out/final.mp4 --gl=angle --crf=16`

## Referensi Visual
Lihat folder `reference/` untuk frame kunci referensi asli:
- `ref_01_bollards.png` — Kakek & 5 bollard di depan Tiny Corner Shop
- `ref_02_driver.png` — Sopir FreshMart & merpati mengejek bollard
- `ref_03_truck_park.png` — Truk parkir mepet tiang 01
- `ref_04_crash.png` — Tabrakan frontal, bumper terlipat, kaca retak, serpihan salju
- `ref_05_iceberg.png` — Analogi gunung es bawah air
- `ref_06_cutaway.png` — Potongan melintang tanah, slab beton, garis beban emas + CTA
