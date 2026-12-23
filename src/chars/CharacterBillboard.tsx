import React, { useMemo } from "react";
import { useTexture } from "@react-three/drei";
import { Easing, interpolate, staticFile } from "remotion";
import * as THREE from "three";

export type CharKind = "oldman" | "driver" | "kidPink" | "kidBlue";
export type CharExpression = "deadpan" | "weary" | "smug" | "laugh" | "shock";
export type CharPose =
  | "proudWeary"
  | "sternPoint"
  | "mockWalk"
  | "mockLaugh"
  | "kidWatch"
  | "kidShock";

const POSE_URLS = {
  oldmanWeary: staticFile("chars/poses/oldman_weary.png"),
  oldmanStern: staticFile("chars/poses/oldman_stern.png"),
  driverWalkA: staticFile("chars/poses/driver_walk_a.png"),
  driverWalkB: staticFile("chars/poses/driver_walk_b.png"),
  driverLaugh: staticFile("chars/poses/driver_laugh.png"),
  kidPinkWatch: staticFile("chars/poses/kid_pink_watch.png"),
  kidPinkShock: staticFile("chars/poses/kid_pink_shock.png"),
  kidBlueWatch: staticFile("chars/poses/kid_blue_watch.png"),
  kidBlueShock: staticFile("chars/poses/kid_blue_shock.png"),
} as const;

useTexture.preload(Object.values(POSE_URLS));

let cachedContactShadow: THREE.CanvasTexture | null = null;
function getContactShadowTexture(): THREE.CanvasTexture {
  if (cachedContactShadow) return cachedContactShadow;
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 128;
  const ctx = canvas.getContext("2d")!;
  ctx.clearRect(0, 0, 256, 128);

  // Soft ambient-occlusion shadow pool under both planted boots
  const drawBlob = (cx: number, cy: number, rx: number, ry: number, alpha: number) => {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(1, ry / rx);
    const g = ctx.createRadialGradient(0, 0, rx * 0.12, 0, 0, rx);
    g.addColorStop(0, `rgba(16, 12, 24, ${alpha})`);
    g.addColorStop(0.55, `rgba(20, 15, 30, ${alpha * 0.52})`);
    g.addColorStop(1, "rgba(20, 15, 30, 0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(0, 0, rx, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  };

  // Broad soft base AO + twin darker boot contact cores
  drawBlob(128, 64, 112, 46, 0.34);
  drawBlob(92, 64, 52, 26, 0.42);
  drawBlob(164, 64, 52, 26, 0.42);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  cachedContactShadow = tex;
  return tex;
}

export interface CharacterBillboardProps {
  kind: CharKind;
  expression: CharExpression;
  pose?: CharPose;
  prop?: "sandwich" | "lollipopRed" | "lollipopCyan" | "none";
  position: [number, number, number];
  cameraPos: [number, number, number];
  localFrame: number;
  /** Optional frame where pose/expression snaps (adds 3-frame anticipation crouch + spring pop) */
  reactionFrame?: number;
  height?: number;
  /** Extra vertical jump offset (keeps ground contact shadow anchored on the sidewalk!) */
  jumpY?: number;
  walkPhase?: number;
  walkAmp?: number;
  bodyTilt?: number;
  flipX?: boolean;
}

/**
 * Studio-Grade Segment Zero 2.5D Die-Cut Standee Character Rig:
 * - Unified hand-illustrated full-body pose sprites (pure #FFFFFF bean head, zero nose, zero blush,
 *   expressive cel-shaded fabrics, curved dark-ink noodle limbs, cuffed mittens, XXXX-laced boots,
 *   and crisp physical die-cut paper sticker border).
 * - Multi-slice 3D extruded cardboard edge backplate catching real directional sunlight + casting
 *   crisp alpha-cutout 3D ground shadows + dual-boot pavement contact AO.
 * - 100% deterministic Remotion kinematics: stepped walk-stride pose swapping, heel-strike bounce,
 *   ground-locked breathing squash & stretch, and 3-frame anticipation -> overshoot reaction pops.
 */
export const CharacterBillboard: React.FC<CharacterBillboardProps> = ({
  kind,
  expression,
  pose = "proudWeary",
  position,
  cameraPos,
  localFrame,
  reactionFrame,
  height = kind === "kidPink" || kind === "kidBlue" ? 1.16 : 1.56,
  jumpY = 0,
  walkPhase = 0,
  walkAmp = 0,
  bodyTilt = 0,
  flipX = false,
}) => {
  const textures = useTexture(POSE_URLS);

  useMemo(() => {
    for (const tex of Object.values(textures)) {
      if (tex.colorSpace !== THREE.SRGBColorSpace) {
        tex.colorSpace = THREE.SRGBColorSpace;
        tex.anisotropy = 16;
        tex.minFilter = THREE.LinearMipmapLinearFilter;
        tex.magFilter = THREE.LinearFilter;
        tex.needsUpdate = true;
      }
    }
  }, [textures]);

  const contactShadowTex = useMemo(() => getContactShadowTexture(), []);

  // Select active hand-illustrated full-body pose deterministically
  let activeTex: THREE.Texture;
  if (kind === "oldman") {
    const isStern = pose === "sternPoint" || expression === "deadpan";
    activeTex = isStern ? textures.oldmanStern : textures.oldmanWeary;
  } else if (kind === "driver") {
    if (pose === "mockLaugh" || expression === "laugh") {
      activeTex = textures.driverLaugh;
    } else {
      // Stepped 2.5D paper-cutout stride swap synced to walkPhase!
      const strideBeat = Math.sin(walkPhase) >= 0;
      activeTex = strideBeat ? textures.driverWalkA : textures.driverWalkB;
    }
  } else if (kind === "kidPink") {
    const isShock = pose === "kidShock" || expression === "shock";
    activeTex = isShock ? textures.kidPinkShock : textures.kidPinkWatch;
  } else {
    const isShock = pose === "kidShock" || expression === "shock";
    activeTex = isShock ? textures.kidBlueShock : textures.kidBlueWatch;
  }

  // Real 3D shadow map cutout matching active pose silhouette
  const depthMat = useMemo(
    () =>
      new THREE.MeshDepthMaterial({
        depthPacking: THREE.RGBADepthPacking,
        map: activeTex,
        alphaTest: 0.35,
        side: THREE.DoubleSide,
      }),
    [activeTex]
  );

  const isKid = kind === "kidPink" || kind === "kidBlue";
  // Normalized sprite aspect ratios: adults 1040x1100 (foot at y=1092), kids 900x1000 (foot at y=992)
  const aspect = isKid ? 900 / 1000 : 1040 / 1100;
  const footMarginRatio = isKid ? 8 / 1000 : 8 / 1100;
  const planeH = height;
  const planeW = planeH * aspect;
  // Vertical center of plane so boot soles sit strictly at y = 0 (zero floating!)
  const planeCenterY = planeH * (0.5 - footMarginRatio);

  // Deterministic Y-only billboard facing active camera
  const baseYaw = Math.atan2(cameraPos[0] - position[0], cameraPos[2] - position[2]);

  // === LIVING DETERMINISTIC 2.5D KINEMATICS ===
  const phaseSeed = kind === "oldman" ? 0.0 : kind === "driver" ? 1.7 : kind === "kidPink" ? 0.8 : 2.4;
  const breath = Math.sin(localFrame * 0.12 + phaseSeed);
  let scaleX = 1 - breath * 0.012;
  let scaleY = 1 + breath * 0.017;

  // Walk cycle bounce, heel-strike squash & jaunty paper-standee swagger
  const strideAbs = Math.abs(Math.sin(walkPhase));
  const walkBounceY = strideAbs * 0.042 * height * walkAmp;
  const heelSquash = (1 - strideAbs) * 0.032 * walkAmp;
  scaleY *= 1 - heelSquash + strideAbs * 0.02 * walkAmp;
  scaleX *= 1 + heelSquash * 0.85;

  const walkTiltZ = Math.cos(walkPhase) * 0.042 * walkAmp;
  const walkSwaggerYaw = Math.sin(walkPhase) * 0.065 * walkAmp;

  // Snappy 3-frame anticipation crouch -> spring overshoot pop on reactionFrame!
  if (reactionFrame !== undefined) {
    const dt = localFrame - reactionFrame;
    if (dt >= -3 && dt <= 10) {
      const reactScaleY = interpolate(
        dt,
        [-3, -1, 2, 6, 10],
        [1.0, 0.92, 1.075, 0.985, 1.0],
        {
          easing: Easing.out(Easing.quad),
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        }
      );
      const reactScaleX = 1 + (1 - reactScaleY) * 0.72;
      scaleY *= reactScaleY;
      scaleX *= reactScaleX;
    }
  }

  // Laughing rhythm bounce (Driver mocking) & Startled micro-tremble (Kids crash reaction)
  const laughBounceY =
    pose === "mockLaugh" ? Math.abs(Math.sin(localFrame * 0.52)) * 0.024 * height : 0;
  const shockTrembleX =
    pose === "kidShock" && localFrame < (reactionFrame ?? 15) + 26
      ? Math.sin(localFrame * 1.65 + phaseSeed) * 0.012
      : 0;

  const totalLiftY = jumpY + walkBounceY + laughBounceY;
  const contactScale = Math.max(0.55, 1 - totalLiftY * 1.6);
  const contactOpacity = Math.max(0.22, 1 - totalLiftY * 2.2);

  return (
    <group position={[position[0], position[1], position[2]]} rotation={[0, baseYaw, 0]}>
      {/* Grounded Dual-Boot Pavement Contact AO Shadow (stays locked on sidewalk during jumps/bounces!) */}
      <mesh
        position={[0, 0.004, 0.02]}
        rotation={[-Math.PI / 2, 0, 0]}
        scale={[contactScale, contactScale, 1]}
        renderOrder={-1}
      >
        <planeGeometry args={[planeW * 0.52, planeW * 0.23]} />
        <meshBasicMaterial
          map={contactShadowTex}
          transparent
          opacity={contactOpacity}
          depthWrite={false}
          toneMapped={false}
        />
      </mesh>

      {/* Foot-pivoted animated 3D Die-Cut Cardboard Standee */}
      <group
        position={[shockTrembleX, totalLiftY, 0]}
        rotation={[0, walkSwaggerYaw, bodyTilt + walkTiltZ]}
        scale={[flipX ? -scaleX : scaleX, scaleY, 1]}
      >
        {/* 3D Extruded Cardboard Thickness Backplate Slices (catches warm sun & cool fill naturally!) */}
        {[-0.008, -0.016, -0.024].map((zSlice, idx) => (
          <mesh
            key={idx}
            position={[0, planeCenterY, zSlice]}
            castShadow={idx === 1}
            customDepthMaterial={idx === 1 ? depthMat : undefined}
          >
            <planeGeometry args={[planeW, planeH]} />
            <meshStandardMaterial
              map={activeTex}
              color={idx === 0 ? "#D8D2C8" : "#7B747E"}
              transparent
              alphaTest={0.36}
              roughness={0.86}
              metalness={0.02}
              side={THREE.DoubleSide}
            />
          </mesh>
        ))}

        {/* Front Crisp Hand-Illustrated Die-Cut Artwork (keeps #FFFFFF head brightest luma anchor!) */}
        <mesh
          position={[0, planeCenterY, 0]}
          castShadow
          customDepthMaterial={depthMat}
        >
          <planeGeometry args={[planeW, planeH]} />
          <meshBasicMaterial
            map={activeTex}
            color="#FFFFFF"
            transparent
            alphaTest={0.18}
            side={THREE.DoubleSide}
            toneMapped={false}
          />
        </mesh>
      </group>
    </group>
  );
};
