import * as THREE from "three";

const canvasCache = new Map<string, THREE.CanvasTexture>();

function getCachedCanvasTexture(
  key: string,
  width: number,
  height: number,
  draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void,
  srgb = true
): THREE.CanvasTexture {
  const existing = canvasCache.get(key);
  if (existing) return existing;

  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d")!;
  draw(ctx, width, height);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  tex.anisotropy = 8;
  tex.needsUpdate = true;
  canvasCache.set(key, tex);
  return tex;
}

export function configureRepeat(
  tex: THREE.Texture,
  repeatX: number,
  repeatY: number,
  isColor = false
): THREE.Texture {
  const cloned = tex.clone();
  cloned.wrapS = THREE.RepeatWrapping;
  cloned.wrapT = THREE.RepeatWrapping;
  cloned.repeat.set(repeatX, repeatY);
  cloned.colorSpace = isColor ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  cloned.anisotropy = 8;
  cloned.needsUpdate = true;
  return cloned;
}

/**
 * Bollard stamped riveted plate texture ("01" .. "05")
 */
export function makeBollardPlateTexture(label: string): THREE.CanvasTexture {
  return getCachedCanvasTexture(`bollard-plate-${label}`, 256, 128, (ctx, w, h) => {
    ctx.fillStyle = "#E7AD05";
    ctx.fillRect(0, 0, w, h);

    // Subtle brushed grime border
    ctx.strokeStyle = "#8C6200";
    ctx.lineWidth = 8;
    ctx.strokeRect(6, 6, w - 12, h - 12);

    // Four dark rivets
    const rivets = [
      [22, 22],
      [w - 22, 22],
      [22, h - 22],
      [w - 22, h - 22],
    ];
    ctx.fillStyle = "#2E230B";
    for (const [rx, ry] of rivets) {
      ctx.beginPath();
      ctx.arc(rx, ry, 7, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.fillStyle = "#1E170A";
    ctx.font = "900 72px 'Arial Black', Impact, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(label, w / 2, h / 2 + 4);
  });
}

/**
 * Bollard vertical grime & subtle paint-chipping albedo map
 */
export function makeBollardPaintTexture(): THREE.CanvasTexture {
  return getCachedCanvasTexture("bollard-paint-albedo", 512, 512, (ctx, w, h) => {
    // Even vibrant safety-yellow powder coat (safe across cube-projected dome & cylinder UVs)
    const grad = ctx.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0.0, "#FFCB08");
    grad.addColorStop(0.5, "#F9BE02");
    grad.addColorStop(1.0, "#F1B002");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);

    // Subtle weathered road flecks & industrial speckle
    let seed = 4219;
    const rand = () => {
      seed = (seed * 16807) % 2147483647;
      return (seed - 1) / 2147483646;
    };
    for (let i = 0; i < 420; i++) {
      const x = rand() * w;
      const y = rand() * h;
      const r = 0.7 + rand() * 2.1;
      ctx.fillStyle = `rgba(110, 64, 4, ${0.06 + rand() * 0.14})`;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }
  });
}

/**
 * Victorian storefront gilded sign texture (e.g. "TINY CORNER SHOP", "BAKERY", "CANDY & SWEETS")
 */
export function makeShopSignTexture(
  text: string,
  bgColor: string,
  textColor = "#F7D896",
  subtext?: string
): THREE.CanvasTexture {
  return getCachedCanvasTexture(
    `shop-sign-${text}-${bgColor}-${subtext ?? ""}`,
    1024,
    256,
    (ctx, w, h) => {
      ctx.fillStyle = bgColor;
      ctx.fillRect(0, 0, w, h);

      // Gold double border trim
      ctx.strokeStyle = textColor;
      ctx.lineWidth = 8;
      ctx.strokeRect(14, 14, w - 28, h - 28);
      ctx.lineWidth = 2.5;
      ctx.strokeRect(26, 26, w - 52, h - 52);

      // Subtle bevel shadow behind gold lettering
      ctx.font = `900 ${subtext ? 88 : 104}px Georgia, 'Times New Roman', serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      const cy = subtext ? h * 0.44 : h * 0.52;

      ctx.fillStyle = "rgba(0,0,0,0.45)";
      ctx.fillText(text, w / 2 + 4, cy + 5);

      const goldGrad = ctx.createLinearGradient(0, cy - 55, 0, cy + 55);
      goldGrad.addColorStop(0, "#FFF2C2");
      goldGrad.addColorStop(0.5, textColor);
      goldGrad.addColorStop(1, "#C4953C");
      ctx.fillStyle = goldGrad;
      ctx.fillText(text, w / 2, cy);

      if (subtext) {
        ctx.font = "700 34px Georgia, serif";
        ctx.fillStyle = "#E8D2A4";
        ctx.fillText(subtext, w / 2, h * 0.78);
      }
    }
  );
}

/**
 * Green & cream vertical striped awning texture
 */
export function makeAwningStripeTexture(
  stripeA = "#145A2B",
  stripeB = "#F2E9D2"
): THREE.CanvasTexture {
  return getCachedCanvasTexture(`awning-${stripeA}-${stripeB}`, 512, 256, (ctx, w, h) => {
    const count = 12;
    const sw = w / count;
    for (let i = 0; i < count; i++) {
      ctx.fillStyle = i % 2 === 0 ? stripeA : stripeB;
      ctx.fillRect(i * sw, 0, sw + 1, h);
    }
    // Subtle fabric weave lines
    ctx.fillStyle = "rgba(0,0,0,0.06)";
    for (let y = 0; y < h; y += 6) {
      ctx.fillRect(0, y, w, 2);
    }
  });
}

/**
 * FreshMart smiling red apple logo + brand side banner
 */
export function makeFreshMartSideTexture(): THREE.CanvasTexture {
  return getCachedCanvasTexture("freshmart-side", 1024, 512, (ctx, w, h) => {
    ctx.fillStyle = "#F0EAE6";
    ctx.fillRect(0, 0, w, h);

    // Lower safety stripes (red + orange)
    ctx.fillStyle = "#CF2A26";
    ctx.fillRect(0, h - 88, w, 46);
    ctx.fillStyle = "#EF761A";
    ctx.fillRect(0, h - 42, w, 22);

    // Smiling red apple emblem on left
    const ax = 240;
    const ay = 225;
    // Leaf
    ctx.fillStyle = "#2E8A38";
    ctx.beginPath();
    ctx.ellipse(ax + 34, ay - 122, 34, 16, -0.5, 0, Math.PI * 2);
    ctx.fill();
    // Stem
    ctx.strokeStyle = "#4A2E1B";
    ctx.lineWidth = 12;
    ctx.beginPath();
    ctx.moveTo(ax, ay - 95);
    ctx.quadraticCurveTo(ax + 6, ay - 125, ax + 16, ay - 135);
    ctx.stroke();

    // Apple body
    const grad = ctx.createRadialGradient(ax - 35, ay - 35, 16, ax, ay, 130);
    grad.addColorStop(0, "#FF594F");
    grad.addColorStop(0.7, "#D9231E");
    grad.addColorStop(1, "#9B120E");
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.moveTo(ax, ay - 88);
    ctx.bezierCurveTo(ax + 95, ay - 120, ax + 145, ay - 10, ax + 100, ay + 85);
    ctx.bezierCurveTo(ax + 60, ay + 130, ax + 15, ay + 110, ax, ay + 96);
    ctx.bezierCurveTo(ax - 15, ay + 110, ax - 60, ay + 130, ax - 100, ay + 85);
    ctx.bezierCurveTo(ax - 145, ay - 10, ax - 95, ay - 120, ax, ay - 88);
    ctx.closePath();
    ctx.fill();

    // Gloss highlight
    ctx.fillStyle = "rgba(255,255,255,0.28)";
    ctx.beginPath();
    ctx.ellipse(ax - 46, ay - 26, 20, 42, 0.35, 0, Math.PI * 2);
    ctx.fill();

    // Cute brand text "FRESHMART"
    ctx.fillStyle = "#D42520";
    ctx.font = "900 102px 'Arial Black', Impact, sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText("FRESHMART", 390, 210);

    ctx.fillStyle = "#42464D";
    ctx.font = "700 32px Arial, sans-serif";
    ctx.fillText("FRESH PRODUCE · DAILY DELIVERY", 396, 286);
  });
}

/**
 * Small round apple emblem for truck grille & roof
 */
export function makeAppleBadgeTexture(): THREE.CanvasTexture {
  return getCachedCanvasTexture("freshmart-badge", 256, 256, (ctx, w, h) => {
    ctx.fillStyle = "#D8DCE2";
    ctx.beginPath();
    ctx.arc(w / 2, h / 2, 120, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#3E4249";
    ctx.lineWidth = 14;
    ctx.stroke();

    // Red apple icon
    ctx.fillStyle = "#DB241E";
    ctx.beginPath();
    ctx.arc(w / 2 - 22, h / 2 + 12, 54, 0, Math.PI * 2);
    ctx.arc(w / 2 + 22, h / 2 + 12, 54, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "#2E8A38";
    ctx.beginPath();
    ctx.ellipse(w / 2 + 18, h / 2 - 58, 22, 11, -0.5, 0, Math.PI * 2);
    ctx.fill();
  });
}

/**
 * Truck license plate ("FM 7024")
 */
export function makeLicensePlateTexture(plate = "FM 7024"): THREE.CanvasTexture {
  return getCachedCanvasTexture(`plate-${plate}`, 512, 128, (ctx, w, h) => {
    ctx.fillStyle = "#F3F4F6";
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = "#1D449B";
    ctx.fillRect(0, 0, 56, h);
    ctx.strokeStyle = "#22252A";
    ctx.lineWidth = 10;
    ctx.strokeRect(5, 5, w - 10, h - 10);

    ctx.fillStyle = "#16181D";
    ctx.font = "900 76px 'Arial Black', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(plate, w / 2 + 24, h / 2 + 4);
  });
}

/**
 * Shattered spiderweb windshield overlay texture (transparent + crisp white crack lines)
 */
export function makeWindshieldCrackTexture(): THREE.CanvasTexture {
  return getCachedCanvasTexture("windshield-crack", 1024, 512, (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);

    const drawImpact = (cx: number, cy: number, maxR: number, rays: number, seedInit: number) => {
      let s = seedInit;
      const rand = () => {
        s = (s * 16807) % 2147483647;
        return (s - 1) / 2147483646;
      };

      // Central crushed white core
      const coreGrad = ctx.createRadialGradient(cx, cy, 4, cx, cy, 42);
      coreGrad.addColorStop(0, "rgba(255,255,255,0.92)");
      coreGrad.addColorStop(0.5, "rgba(215,235,255,0.45)");
      coreGrad.addColorStop(1, "rgba(255,255,255,0)");
      ctx.fillStyle = coreGrad;
      ctx.beginPath();
      ctx.arc(cx, cy, 42, 0, Math.PI * 2);
      ctx.fill();

      // Radial cracks
      for (let i = 0; i < rays; i++) {
        let angle = (i / rays) * Math.PI * 2 + (rand() - 0.5) * 0.22;
        const len = maxR * (0.45 + rand() * 0.6);
        ctx.strokeStyle = `rgba(240, 248, 255, ${0.55 + rand() * 0.4})`;
        ctx.lineWidth = 1.2 + rand() * 1.8;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        let px = cx;
        let py = cy;
        const steps = 6;
        for (let k = 1; k <= steps; k++) {
          angle += (rand() - 0.5) * 0.28;
          px += Math.cos(angle) * (len / steps);
          py += Math.sin(angle) * (len / steps);
          ctx.lineTo(px, py);
        }
        ctx.stroke();
      }

      // Concentric web rings
      for (let ring = 1; ring <= 4; ring++) {
        const rr = ring * (maxR * 0.16);
        ctx.strokeStyle = "rgba(235, 245, 255, 0.55)";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        for (let i = 0; i <= rays; i++) {
          const a = (i / rays) * Math.PI * 2;
          const jitter = rr * (0.88 + rand() * 0.24);
          const x = cx + Math.cos(a) * jitter;
          const y = cy + Math.sin(a) * jitter;
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
    };

    drawImpact(w * 0.42, h * 0.62, 310, 22, 101);
    drawImpact(w * 0.78, h * 0.64, 240, 18, 307);
    drawImpact(w * 0.22, h * 0.52, 160, 14, 709);
  });
}

/**
 * Large-scale fluid organic underwater ocean sunlight caustics (wavy sunlit ribbons, NOT tiny uniform honeycomb!)
 */
export function makeCausticsTexture(): THREE.CanvasTexture {
  const tex = getCachedCanvasTexture("iceberg-caustics-v2", 512, 512, (ctx, w, h) => {
    const img = ctx.createImageData(w, h);
    const data = img.data;
    const tau = Math.PI * 2;
    for (let y = 0; y < h; y++) {
      const v = y / h;
      for (let x = 0; x < w; x++) {
        const u = x / w;
        // Domain-warped multi-frequency wave interference produces realistic shimmering ocean caustics!
        const wx = u + 0.06 * Math.sin(v * tau * 3.0 + u * tau * 2.0) + 0.03 * Math.cos(u * tau * 5.0 - v * tau * 3.0);
        const wy = v + 0.06 * Math.cos(u * tau * 3.0 - v * tau * 2.0) + 0.03 * Math.sin(v * tau * 4.0 + u * tau * 4.0);

        const c1 = Math.abs(Math.sin(wx * tau * 3.0 + Math.sin(wy * tau * 2.0) * 1.6));
        const c2 = Math.abs(Math.sin(wy * tau * 3.0 - Math.cos(wx * tau * 3.0) * 1.4));
        const c3 = Math.abs(Math.sin((wx + wy) * tau * 2.0 + Math.sin((wx - wy) * tau * 3.0)));

        // Bright sharp caustic web lines where wave gradients pinch near 0
        const web1 = Math.pow(Math.max(0, 1 - c1 * 2.6), 2.4);
        const web2 = Math.pow(Math.max(0, 1 - c2 * 2.6), 2.4);
        const web3 = Math.pow(Math.max(0, 1 - c3 * 2.8), 2.8);
        const glow = Math.min(1, web1 * 0.72 + web2 * 0.68 + web3 * 0.45);

        // Soft macro ice color variation (bright cyan -> deep arctic teal)
        const macro = 0.5 + 0.5 * Math.sin(wx * tau * 1.0) * Math.cos(wy * tau * 1.0);
        const idx = (y * w + x) * 4;
        data[idx] = Math.min(255, Math.round(14 + macro * 26 + glow * 205));
        data[idx + 1] = Math.min(255, Math.round(148 + macro * 42 + glow * 98));
        data[idx + 2] = Math.min(255, Math.round(196 + macro * 28 + glow * 54));
        data[idx + 3] = 255;
      }
    }
    ctx.putImageData(img, 0, 0);
  });
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(1.6, 2.2);
  return tex;
}

/** Small yellow windshield inspection sticker ("27") matching ref_04_crash.png */
export function makeCabStickerTexture(): THREE.CanvasTexture {
  return getCachedCanvasTexture("cab-sticker-27", 128, 128, (ctx, w, h) => {
    ctx.fillStyle = "#F4DC5E";
    ctx.fillRect(8, 8, w - 16, h - 16);
    ctx.strokeStyle = "#1E2228";
    ctx.lineWidth = 8;
    ctx.strokeRect(8, 8, w - 16, h - 16);
    ctx.fillStyle = "#16181C";
    ctx.font = "900 66px 'Arial Black', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("27", w / 2, h / 2 + 4);
  });
}

/**
 * 1 m measurement graphic for X-ray cutaway bollard
 */
export function makeRulerBadgeTexture(): THREE.CanvasTexture {
  return getCachedCanvasTexture("ruler-1m", 256, 128, (ctx, w, h) => {
    ctx.fillStyle = "#22252A";
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = "#F5DF9A";
    ctx.lineWidth = 8;
    ctx.strokeRect(4, 4, w - 8, h - 8);
    ctx.fillStyle = "#FFFFFF";
    ctx.font = "900 72px Arial, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("1 m", w / 2, h / 2 + 4);
  });
}

/**
 * Crisp A-frame chalkboard texture
 */
export function makeChalkboardTexture(): THREE.CanvasTexture {
  return getCachedCanvasTexture("chalkboard", 256, 384, (ctx, w, h) => {
    ctx.fillStyle = "#1E2623";
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = "#6F4E2D";
    ctx.lineWidth = 18;
    ctx.strokeRect(9, 9, w - 18, h - 18);

    ctx.fillStyle = "#E6E4D8";
    ctx.font = "700 32px Georgia, serif";
    ctx.textAlign = "center";
    ctx.fillText("TODAY", w / 2, 74);
    ctx.font = "600 24px Georgia, serif";
    ctx.fillStyle = "#F5D786";
    ctx.fillText("HOT COCOA", w / 2, 134);
    ctx.fillText("& SWEETS", w / 2, 168);
    ctx.fillStyle = "#E6E4D8";
    ctx.font = "700 34px Georgia, serif";
    ctx.fillText("$2.50", w / 2, 240);
  });
}
