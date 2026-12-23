import React, { useMemo } from "react";
import { useGLTF, useTexture } from "@react-three/drei";
import { random, staticFile } from "remotion";
import * as THREE from "three";
import { LAYOUT, PALETTE } from "../palette";
import { Bollard } from "./Bollard";
import {
  configureRepeat,
  makeChalkboardTexture,
  makeRulerBadgeTexture,
  makeShopSignTexture,
} from "./textures";

const LAMP_URL = staticFile("models/polyhaven-street_lamp_01/street_lamp_01_1k.gltf");
const PIGEON_URL = staticFile("models/studio/pigeon_hero.glb");
const SHOP_URL = staticFile("models/studio/tiny_corner_shop.glb");
const BAKERY_URL = staticFile("models/studio/victorian_bakery.glb");
const CURB_URL = staticFile("models/studio/curb_and_snow.glb");
const DRESSING_URL = staticFile("models/studio/street_set_dressing.glb");

/** Cloned Poly Haven Victorian cast-iron street lamp + warm glowing lantern core */
const VictorianLamp: React.FC<{
  position: [number, number, number];
  rotationY?: number;
  withLight?: boolean;
}> = ({ position, rotationY = 0, withLight = false }) => {
  const { scene } = useGLTF(LAMP_URL);
  const cloned = useMemo(() => {
    const copy = scene.clone(true);
    copy.traverse((obj) => {
      if ((obj as THREE.Mesh).isMesh) {
        obj.castShadow = true;
        obj.receiveShadow = true;
      }
    });
    return copy;
  }, [scene]);

  return (
    <group position={position} rotation={[0, rotationY, 0]}>
      <primitive object={cloned} scale={0.92} />
      <mesh position={[0, 3.62, 0]}>
        <cylinderGeometry args={[0.12, 0.08, 0.32, 8]} />
        <meshStandardMaterial
          color="#FFF2B0"
          emissive={PALETTE.lampGlow}
          emissiveIntensity={2.8}
          toneMapped={false}
        />
      </mesh>
      <mesh position={[0, 3.92, 0]} scale={[1, 0.35, 1]}>
        <sphereGeometry args={[0.17, 14, 10]} />
        <meshStandardMaterial color={PALETTE.snowPure} roughness={0.65} />
      </mesh>
      {withLight && (
        <pointLight
          position={[0, 3.4, 0.25]}
          color="#FFCE73"
          intensity={3.8}
          distance={10}
          decay={2}
        />
      )}
    </group>
  );
};

/** Sculpted Hero 3D Rock-Dove Pigeon perched prominently right on top of Bollard #03 (zero clipping!) */
export const PerchedPigeon: React.FC<{
  position: [number, number, number];
  headBob?: number;
}> = ({ position, headBob = 0 }) => {
  const { scene } = useGLTF(PIGEON_URL);
  const cloned = useMemo(() => {
    const copy = scene.clone(true);
    copy.traverse((obj) => {
      if ((obj as THREE.Mesh).isMesh) {
        obj.castShadow = true;
        obj.receiveShadow = true;
      }
    });
    return copy;
  }, [scene]);

  return (
    <group
      position={[position[0], position[1] + 0.012 + headBob * 0.008, position[2]]}
      rotation={[headBob * 0.07, 1.15, 0]}
    >
      <primitive object={cloned} scale={1.18} />
    </group>
  );
};

/** Mid/Far Background Victorian Townhouse (uses cloned beveled Bakery silhouette for consistent depth!) */
const DistantTownhouse: React.FC<{
  position: [number, number, number];
  rotationY?: number;
  tint: string;
  shopTint: string;
  signTex?: THREE.Texture;
}> = ({ position, rotationY = 0, tint, shopTint, signTex }) => {
  const { scene } = useGLTF(BAKERY_URL);
  const cloned = useMemo(() => {
    const copy = scene.clone(true);
    copy.traverse((obj) => {
      if (!(obj as THREE.Mesh).isMesh) return;
      const mesh = obj as THREE.Mesh;
      mesh.receiveShadow = true;
      if (mesh.name.startsWith("Bak_Bracket")) {
        mesh.visible = Boolean(signTex);
      }
      if (mesh.name === "Bak_Upper") {
        const m = (mesh.material as THREE.MeshStandardMaterial).clone();
        m.color.set(tint);
        mesh.material = m;
      } else if (mesh.name.startsWith("Bak_Back") || mesh.name.startsWith("Bak_Stall") || mesh.name.startsWith("Bak_Transom")) {
        const m = (mesh.material as THREE.MeshStandardMaterial).clone();
        m.color.set(shopTint);
        mesh.material = m;
      }
    });
    return copy;
  }, [scene, tint, shopTint, signTex]);

  return (
    <group position={position} rotation={[0, rotationY, 0]}>
      <primitive object={cloned} />
      {signTex && (
        <mesh position={[0.75, 3.45, 1.8]}>
          <boxGeometry args={[0.92, 0.52, 0.06]} />
          <meshStandardMaterial map={signTex} roughness={0.45} />
        </mesh>
      )}
    </group>
  );
};

export interface StreetWorldProps {
  showInstallRubble?: boolean;
  showPigeon?: boolean;
  pigeonBob?: number;
  bollard1Xray?: number;
  cutawayMode?: boolean;
  loadProgress?: number;
  rulerReveal?: number;
}

export const StreetWorld: React.FC<StreetWorldProps> = ({
  showInstallRubble = false,
  showPigeon = false,
  pigeonBob = 0,
  bollard1Xray = 0,
  cutawayMode = false,
  loadProgress = 0,
  rulerReveal = 0,
}) => {
  // Load our sculpted beveled Blender 4.2 architectural & set-dressing GLBs!
  const shopGltf = useGLTF(SHOP_URL);
  const bakeryGltf = useGLTF(BAKERY_URL);
  const curbGltf = useGLTF(CURB_URL);
  const dressingGltf = useGLTF(DRESSING_URL);

  const heroShop = useMemo(() => {
    const c = shopGltf.scene.clone(true);
    c.traverse((o) => {
      if ((o as THREE.Mesh).isMesh) {
        o.castShadow = true;
        o.receiveShadow = true;
      }
    });
    return c;
  }, [shopGltf]);

  const heroBakery = useMemo(() => {
    const c = bakeryGltf.scene.clone(true);
    c.traverse((o) => {
      if ((o as THREE.Mesh).isMesh) {
        o.castShadow = true;
        o.receiveShadow = true;
      }
    });
    return c;
  }, [bakeryGltf]);

  const heroCurb = useMemo(() => {
    const c = curbGltf.scene.clone(true);
    c.traverse((o) => {
      if ((o as THREE.Mesh).isMesh) {
        o.castShadow = true;
        o.receiveShadow = true;
      }
    });
    return c;
  }, [curbGltf]);

  const streetDressing = useMemo(() => {
    const c = dressingGltf.scene.clone(true);
    c.traverse((o) => {
      if ((o as THREE.Mesh).isMesh) {
        o.castShadow = true;
        o.receiveShadow = true;
      }
    });
    return c;
  }, [dressingGltf]);

  // Real CC0 Poly Haven PBR maps WITH real Ambient Occlusion (aoMap) & Displacement (displacementMap)!
  const [
    cobbleDiffRaw,
    cobbleNorRaw,
    cobbleRoughRaw,
    cobbleAoRaw,
    cobbleDispRaw,
    paverDiffRaw,
    paverNorRaw,
    paverRoughRaw,
    paverAoRaw,
    paverDispRaw,
    snowDiffRaw,
    snowNorRaw,
    concreteDiffRaw,
    concreteNorRaw,
    soilDiffRaw,
    soilNorRaw,
  ] = useTexture([
    staticFile("textures/polyhaven-square_cobblestone/square_cobblestone_diff_1k.jpg"),
    staticFile("textures/polyhaven-square_cobblestone/square_cobblestone_nor_gl_1k.jpg"),
    staticFile("textures/polyhaven-square_cobblestone/square_cobblestone_rough_1k.jpg"),
    staticFile("textures/polyhaven-square_cobblestone/square_cobblestone_ao_1k.jpg"),
    staticFile("textures/polyhaven-square_cobblestone/square_cobblestone_disp_1k.jpg"),
    staticFile("textures/polyhaven-square_concrete_pavers/square_concrete_pavers_diff_1k.jpg"),
    staticFile("textures/polyhaven-square_concrete_pavers/square_concrete_pavers_nor_gl_1k.jpg"),
    staticFile("textures/polyhaven-square_concrete_pavers/square_concrete_pavers_rough_1k.jpg"),
    staticFile("textures/polyhaven-square_concrete_pavers/square_concrete_pavers_ao_1k.jpg"),
    staticFile("textures/polyhaven-square_concrete_pavers/square_concrete_pavers_disp_1k.jpg"),
    staticFile("textures/polyhaven-snow_02/snow_02_diff_1k.jpg"),
    staticFile("textures/polyhaven-snow_02/snow_02_nor_gl_1k.jpg"),
    staticFile("textures/polyhaven-cracked_concrete_wall/cracked_concrete_wall_diff_1k.jpg"),
    staticFile("textures/polyhaven-cracked_concrete_wall/cracked_concrete_wall_nor_gl_1k.jpg"),
    staticFile("textures/polyhaven-brown_mud_rocks_01/brown_mud_rocks_01_diff_1k.jpg"),
    staticFile("textures/polyhaven-brown_mud_rocks_01/brown_mud_rocks_01_nor_gl_1k.jpg"),
  ]);

  const maps = useMemo(() => {
    return {
      cobbleDiff: configureRepeat(cobbleDiffRaw, 2.8, 18, true),
      cobbleNor: configureRepeat(cobbleNorRaw, 2.8, 18, false),
      cobbleRough: configureRepeat(cobbleRoughRaw, 2.8, 18, false),
      cobbleAo: configureRepeat(cobbleAoRaw, 2.8, 18, false),
      cobbleDisp: configureRepeat(cobbleDispRaw, 2.8, 18, false),

      paverDiff: configureRepeat(paverDiffRaw, 0.85, 11.5, true),
      paverNor: configureRepeat(paverNorRaw, 0.85, 11.5, false),
      paverRough: configureRepeat(paverRoughRaw, 0.85, 11.5, false),
      paverAo: configureRepeat(paverAoRaw, 0.85, 11.5, false),
      paverDisp: configureRepeat(paverDispRaw, 0.85, 11.5, false),

      snowDiff: configureRepeat(snowDiffRaw, 0.7, 16, true),
      snowNor: configureRepeat(snowNorRaw, 0.7, 16, false),

      concreteDiff: configureRepeat(concreteDiffRaw, 4, 1.2, true),
      concreteNor: configureRepeat(concreteNorRaw, 4, 1.2, false),

      soilDiff: configureRepeat(soilDiffRaw, 6, 3.0, true),
      soilNor: configureRepeat(soilNorRaw, 6, 3.0, false),

      tinyCornerSign: makeShopSignTexture("TINY CORNER SHOP", "#0F3D1E", "#F7D896"),
      candyInnerSign: makeShopSignTexture("CANDY & SWEETS", "#10391D", "#F7D896"),
      bakerySign: makeShopSignTexture("BAKERY", "#0C3E34", "#F7D896"),
      bakeryBracket: makeShopSignTexture("BAKERY", "#5A2416", "#F7E2B8", "HOT BREAD"),
      tailorBracket: makeShopSignTexture("TAILOR", "#2C2B3A", "#F7E2B8"),
      freshMartSign: makeShopSignTexture("FRESHMART", "#174B30", "#FFFFFF"),
      no14Sign: makeShopSignTexture("No. 14", "#1A1E22", "#F7D896"),
      chalkboard: makeChalkboardTexture(),
      ruler1m: makeRulerBadgeTexture(),
    };
  }, [
    cobbleDiffRaw,
    cobbleNorRaw,
    cobbleRoughRaw,
    cobbleAoRaw,
    cobbleDispRaw,
    paverDiffRaw,
    paverNorRaw,
    paverRoughRaw,
    paverAoRaw,
    paverDispRaw,
    snowDiffRaw,
    snowNorRaw,
    concreteDiffRaw,
    concreteNorRaw,
    soilDiffRaw,
    soilNorRaw,
  ]);

  // Anti-clipping broken stone & soil clods strictly outside bollard flange, Old Man's boots, and curb edge!
  const rubbleClods = useMemo(() => {
    const out: Array<{
      pos: [number, number, number];
      rot: [number, number, number];
      scale: [number, number, number];
      color: string;
    }> = [];
    for (let i = 0; i < 96 && out.length < 58; i++) {
      const a = random(`rubble-a-${i}`) * Math.PI * 2;
      const dist = 0.25 + random(`rubble-d-${i}`) * 0.88;
      const rx = LAYOUT.bollardX + Math.cos(a) * dist;
      const rz = LAYOUT.bollardZ[4] + Math.sin(a) * dist;
      // Keep strictly inside sidewalk (anti-clipping against curbstone) & clear of Old Man boots (-1.12, 2.02)
      if (rx > -0.22 || rx < -2.2) continue;
      if (Math.hypot(rx - -1.12, rz - 2.02) < 0.42) continue;
      // Keep clear of Bollard #04 (-0.34, 1.15)
      if (Math.hypot(rx - LAYOUT.bollardX, rz - LAYOUT.bollardZ[3]) < 0.28) continue;
      const sz = 0.016 + random(`rubble-s-${i}`) * 0.042;
      const pick = random(`rubble-c-${i}`);
      out.push({
        pos: [rx, LAYOUT.sidewalkY + sz * 0.45, rz],
        rot: [
          random(`rubble-rx-${i}`) * 3,
          random(`rubble-ry-${i}`) * 3,
          random(`rubble-rz-${i}`) * 3,
        ],
        scale: [sz * 1.25, sz * 0.62, sz * 0.95],
        color: pick > 0.65 ? "#877B6E" : pick > 0.3 ? "#4D2E1B" : "#6B4528",
      });
    }
    return out;
  }, []);

  // Embedded 3D protruding pebbles & clay rocks along cutaway earth cross-section!
  const soilRocks = useMemo(() => {
    return Array.from({ length: 48 }, (_, i) => ({
      pos: [
        -0.31,
        -1.28 - random(`sr-y-${i}`) * 2.1,
        -3.5 + random(`sr-z-${i}`) * 7.2,
      ] as [number, number, number],
      rot: [random(`sr-rx-${i}`) * 3, random(`sr-ry-${i}`) * 3, 0] as [number, number, number],
      scale: [
        0.04 + random(`sr-s-${i}`) * 0.06,
        0.03 + random(`sr-s2-${i}`) * 0.05,
        0.05 + random(`sr-s3-${i}`) * 0.08,
      ] as [number, number, number],
      color: random(`sr-c-${i}`) > 0.5 ? "#7C5236" : "#4E3424",
    }));
  }, []);

  // Overhead utility wires sagging across street
  const utilityWires = useMemo(() => {
    const geos: THREE.TubeGeometry[] = [];
    for (const z of [-6.5, -15.5, -24.5]) {
      for (const h of [7.1, 7.45]) {
        const curve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(-3.4, h, z),
          new THREE.Vector3(1.7, h - 0.55, z - 0.4),
          new THREE.Vector3(6.8, h + 0.1, z),
        ]);
        geos.push(new THREE.TubeGeometry(curve, 16, 0.012, 5, false));
      }
    }
    return geos;
  }, []);

  // Glowing golden load-distribution tubes in cutaway slab
  const loadCurves = useMemo(() => {
    const paths = [
      new THREE.CatmullRomCurve3([
        new THREE.Vector3(-0.18, 0.22, LAYOUT.bollardZ[0]),
        new THREE.Vector3(-0.18, -0.35, LAYOUT.bollardZ[0]),
        new THREE.Vector3(-0.18, -0.58, LAYOUT.bollardZ[1]),
        new THREE.Vector3(-0.18, -0.58, LAYOUT.bollardZ[2]),
        new THREE.Vector3(-0.18, -0.58, LAYOUT.bollardZ[3]),
        new THREE.Vector3(-0.18, -0.58, LAYOUT.bollardZ[4]),
      ]),
      new THREE.CatmullRomCurve3([
        new THREE.Vector3(-0.18, -0.25, LAYOUT.bollardZ[0]),
        new THREE.Vector3(-0.18, -0.92, LAYOUT.bollardZ[0] + 0.35),
        new THREE.Vector3(-0.18, -0.95, LAYOUT.bollardZ[2]),
        new THREE.Vector3(-0.18, -0.95, LAYOUT.bollardZ[4]),
      ]),
      new THREE.CatmullRomCurve3([
        new THREE.Vector3(-0.18, -0.95, LAYOUT.bollardZ[1]),
        new THREE.Vector3(-0.14, -1.48, LAYOUT.bollardZ[1] - 0.35),
        new THREE.Vector3(-0.12, -2.02, LAYOUT.bollardZ[1] - 0.65),
      ]),
      new THREE.CatmullRomCurve3([
        new THREE.Vector3(-0.18, -0.95, LAYOUT.bollardZ[2]),
        new THREE.Vector3(-0.14, -1.52, LAYOUT.bollardZ[2]),
        new THREE.Vector3(-0.12, -2.08, LAYOUT.bollardZ[2]),
      ]),
      new THREE.CatmullRomCurve3([
        new THREE.Vector3(-0.18, -0.95, LAYOUT.bollardZ[3]),
        new THREE.Vector3(-0.14, -1.48, LAYOUT.bollardZ[3] + 0.35),
        new THREE.Vector3(-0.12, -2.02, LAYOUT.bollardZ[3] + 0.65),
      ]),
    ];
    return paths.map((c) => new THREE.TubeGeometry(c, 48, 0.035, 8, false));
  }, []);

  return (
    <group>
      {/* Realistic sky comes directly from photographic Poly Haven HDRI background in StreetLighting! */}

      {/* === REAL DISPLACED COBBLESTONE ROAD + WET ICE SHEEN === */}
      {!cutawayMode ? (
        <group>
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[3.6, LAYOUT.roadY - 0.015, -14]} receiveShadow>
            <planeGeometry args={[7.4, 58, 48, 160]} />
            <meshPhysicalMaterial
              map={maps.cobbleDiff}
              normalMap={maps.cobbleNor}
              normalScale={new THREE.Vector2(1.5, 1.5)}
              roughnessMap={maps.cobbleRough}
              aoMap={maps.cobbleAo}
              aoMapIntensity={1.15}
              displacementMap={maps.cobbleDisp}
              displacementScale={0.032}
              color="#766E80"
              roughness={0.48}
              metalness={0.06}
              clearcoat={0.55}
              clearcoatRoughness={0.2}
            />
          </mesh>
          {/* Glossy frozen black-ice reflection patches catching streetlamp & sky highlights */}
          {[
            [1.05, -0.8, 1.4, 8.5],
            [2.45, -5.5, 1.6, 12.0],
            [1.3, -12.0, 1.5, 10.0],
          ].map(([px, pz, pw, pl], idx) => (
            <mesh key={idx} rotation={[-Math.PI / 2, 0, 0]} position={[px, LAYOUT.roadY + 0.012, pz]} receiveShadow>
              <planeGeometry args={[pw, pl]} />
              <meshPhysicalMaterial
                color="#A6BED8"
                roughness={0.08}
                metalness={0.08}
                clearcoat={1.0}
                clearcoatRoughness={0.06}
                transparent
                opacity={0.22}
              />
            </mesh>
          ))}
          {/* Blender-sculpted individual chamfered granite curbstones + lumpy snow gutter drifts */}
          <primitive object={heroCurb} />
        </group>
      ) : (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[2.2, LAYOUT.roadY, -17.8]} receiveShadow>
          <planeGeometry args={[9.5, 30, 32, 64]} />
          <meshPhysicalMaterial
            map={maps.cobbleDiff}
            normalMap={maps.cobbleNor}
            aoMap={maps.cobbleAo}
            color="#766E80"
            roughness={0.52}
            clearcoat={0.45}
          />
        </mesh>
      )}

      {/* === REAL DISPLACED STONE SIDEWALK PAVING WITH AO === */}
      <mesh
        rotation={[-Math.PI / 2, 0, 0]}
        position={[cutawayMode ? -2.1 : -1.9, LAYOUT.sidewalkY - 0.008, -14]}
        receiveShadow
      >
        <planeGeometry args={[cutawayMode ? 3.44 : 3.8, 58, 28, 140]} />
        <meshStandardMaterial
          map={maps.paverDiff}
          normalMap={maps.paverNor}
          normalScale={new THREE.Vector2(1.15, 1.15)}
          roughnessMap={maps.paverRough}
          aoMap={maps.paverAo}
          aoMapIntensity={1.15}
          displacementMap={maps.paverDisp}
          displacementScale={0.018}
          color="#C2AE9C"
          roughness={0.8}
        />
      </mesh>
      {/* Solid sidewalk edge slab underneath displaced top */}
      <mesh position={[cutawayMode ? -2.1 : -1.9, LAYOUT.sidewalkY / 2 - 0.01, -14]} receiveShadow>
        <boxGeometry args={[cutawayMode ? 3.44 : 3.78, LAYOUT.sidewalkY, 58]} />
        <meshStandardMaterial color="#857E77" roughness={0.85} />
      </mesh>

      {/* Right Sidewalk (FreshMart side) */}
      {!cutawayMode && (
        <mesh position={[6.3, LAYOUT.sidewalkY / 2, -14]} receiveShadow>
          <boxGeometry args={[1.8, LAYOUT.sidewalkY, 58]} />
          <meshStandardMaterial
            map={maps.paverDiff}
            normalMap={maps.paverNor}
            aoMap={maps.paverAo}
            color="#B5A495"
            roughness={0.84}
          />
        </mesh>
      )}

      {/* === 5 STUDIO BLENDER HERO YELLOW SAFETY BOLLARDS === */}
      {LAYOUT.bollardZ.map((bz, idx) => (
        <Bollard
          key={idx}
          position={[LAYOUT.bollardX, LAYOUT.sidewalkY, bz]}
          label={`0${idx + 1}`}
          xray={idx === 0 ? bollard1Xray : 0}
          showUnderground={cutawayMode || (idx === 0 && bollard1Xray > 0.01)}
          snowCap={!showInstallRubble || idx < 4}
          rotationY={cutawayMode ? Math.PI / 2 : 0.22}
        />
      ))}

      {/* Real 3D Pigeon perched on Bollard #03 */}
      {showPigeon && (
        <PerchedPigeon
          position={[LAYOUT.bollardX, LAYOUT.sidewalkY + 0.99, LAYOUT.bollardZ[2]]}
          headBob={pigeonBob}
        />
      )}

      {/* Hook Shot Rubble Clods & Forged Sledgehammer around Bollard #05 */}
      {showInstallRubble && (
        <group>
          {rubbleClods.map((c, i) => (
            <mesh key={i} position={c.pos} rotation={c.rot} scale={c.scale} castShadow receiveShadow>
              <dodecahedronGeometry args={[1, 0]} />
              <meshStandardMaterial
                map={maps.soilDiff}
                normalMap={maps.soilNor}
                color={c.color}
                roughness={0.95}
              />
            </mesh>
          ))}
          <group position={[-1.08, LAYOUT.sidewalkY + 0.048, 2.55]} rotation={[0, 0.55, 0]}>
            <mesh rotation={[0, 0, Math.PI / 2]} castShadow>
              <cylinderGeometry args={[0.02, 0.022, 0.85, 14]} />
              <meshStandardMaterial color="#7C4824" roughness={0.76} />
            </mesh>
            <mesh position={[0.42, 0.01, 0]} castShadow>
              <boxGeometry args={[0.14, 0.095, 0.2]} />
              <meshStandardMaterial color="#2C3038" roughness={0.38} metalness={0.86} />
            </mesh>
          </group>
        </group>
      )}

      {/* === SUBTERRANEAN CUTAWAY DIORAMA === */}
      {cutawayMode && (
        <group>
          <directionalLight position={[9, 1.2, 3.5]} intensity={2.7} color="#FFE4C2" />

          {/* Continuous 1m-deep Reinforced Concrete Beam */}
          <mesh position={[-0.78, -0.48, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.84, 1.12, 6.2]} />
            <meshStandardMaterial
              map={maps.concreteDiff}
              normalMap={maps.concreteNor}
              normalScale={new THREE.Vector2(1.2, 1.2)}
              color="#B8B0A2"
              roughness={0.88}
            />
          </mesh>
          {/* Exposed rusted steel rebar grid cage */}
          {[-0.12, -0.38, -0.64, -0.9].map((ry, i) => (
            <mesh key={`h-${i}`} position={[-0.31, ry, 0]} rotation={[Math.PI / 2, 0, 0]}>
              <cylinderGeometry args={[0.017, 0.017, 6.1, 10]} />
              <meshStandardMaterial color="#8E4826" roughness={0.62} metalness={0.62} />
            </mesh>
          ))}
          {Array.from({ length: 18 }, (_, i) => {
            const rz = -2.8 + i * 0.33;
            return (
              <mesh key={`v-${i}`} position={[-0.31, -0.5, rz]}>
                <cylinderGeometry args={[0.014, 0.014, 1.05, 10]} />
                <meshStandardMaterial color="#8E4826" roughness={0.62} metalness={0.62} />
              </mesh>
            );
          })}

          {/* Deep Stratified Earth Cutaway Block + 3D Embedded Pebbles */}
          <mesh position={[-2.25, -3.4, -0.6]} receiveShadow>
            <boxGeometry args={[3.8, 4.82, 15.0]} />
            <meshStandardMaterial
              map={maps.soilDiff}
              normalMap={maps.soilNor}
              normalScale={new THREE.Vector2(1.5, 1.5)}
              color="#C47E52"
              roughness={0.92}
            />
          </mesh>
          <mesh position={[-0.33, -1.78, -0.6]} rotation={[0, Math.PI / 2, 0]}>
            <planeGeometry args={[15.0, 0.45]} />
            <meshStandardMaterial map={maps.soilDiff} color="#8D4E28" roughness={0.94} />
          </mesh>
          <mesh position={[-0.33, -2.65, -0.6]} rotation={[0, Math.PI / 2, 0]}>
            <planeGeometry args={[15.0, 0.95]} />
            <meshStandardMaterial map={maps.soilDiff} color="#6E391D" roughness={0.95} />
          </mesh>
          <mesh position={[-0.33, -4.15, -0.6]} rotation={[0, Math.PI / 2, 0]}>
            <planeGeometry args={[15.0, 2.2]} />
            <meshStandardMaterial map={maps.soilDiff} color="#532914" roughness={0.96} />
          </mesh>
          {soilRocks.map((rk, i) => (
            <mesh key={i} position={rk.pos} rotation={rk.rot} scale={rk.scale}>
              <dodecahedronGeometry args={[1, 0]} />
              <meshStandardMaterial color={rk.color} roughness={0.9} />
            </mesh>
          ))}
          <mesh position={[1.1, -2.65, -4.9]} receiveShadow>
            <boxGeometry args={[3.2, 5.3, 3.8]} />
            <meshStandardMaterial
              map={maps.soilDiff}
              normalMap={maps.soilNor}
              color="#9B5A32"
              roughness={0.92}
            />
          </mesh>

          {/* Animated Glowing Golden Load-Distribution Lines */}
          {loadProgress > 0.01 &&
            loadCurves.map((geo, idx) => {
              const totalCount = geo.index ? geo.index.count : geo.attributes.position.count;
              const startAt = idx < 2 ? 0 : 0.45;
              const localP = THREE.MathUtils.clamp((loadProgress - startAt) / (1 - startAt), 0, 1);
              geo.setDrawRange(0, Math.floor(totalCount * localP));
              return (
                <mesh key={idx} geometry={geo}>
                  <meshStandardMaterial
                    color="#FFE082"
                    emissive={PALETTE.loadLineGold}
                    emissiveIntensity={3.5}
                    toneMapped={false}
                  />
                </mesh>
              );
            })}

          {/* Animated "1 m" Glowing Depth Ruler */}
          {rulerReveal > 0.01 && (
            <group
              position={[-0.14, -0.45, LAYOUT.bollardZ[0] + 0.5]}
              rotation={[0, Math.PI / 2, 0]}
              scale={rulerReveal}
            >
              <mesh>
                <boxGeometry args={[0.025, 1.0, 0.01]} />
                <meshStandardMaterial
                  color="#FFF2B8"
                  emissive="#F7D57E"
                  emissiveIntensity={1.6}
                  toneMapped={false}
                />
              </mesh>
              {[-0.5, -0.25, 0, 0.25, 0.5].map((ty, i) => (
                <mesh key={i} position={[0, ty, 0]}>
                  <boxGeometry args={[i === 0 || i === 4 ? 0.16 : 0.09, 0.022, 0.01]} />
                  <meshStandardMaterial
                    color="#FFF2B8"
                    emissive="#F7D57E"
                    emissiveIntensity={1.6}
                    toneMapped={false}
                  />
                </mesh>
              ))}
              <mesh position={[0.26, 0, 0.01]}>
                <planeGeometry args={[0.36, 0.18]} />
                <meshBasicMaterial map={maps.ruler1m} toneMapped={false} />
              </mesh>
            </group>
          )}
        </group>
      )}

      {/* === HERO STUDIO BLENDER BUILDING #1: TINY CORNER SHOP (z = 0) === */}
      <group position={[LAYOUT.facadeX, LAYOUT.sidewalkY, 0]}>
        <primitive object={heroShop} />
        {/* Warm shop window interior light spill onto snow & sidewalk */}
        <pointLight position={[0.35, 1.55, -1.55]} color="#FFBE6B" intensity={4.0} distance={7.5} decay={2} />
        {/* Crisp gilded fascia signboard & inner candy frieze & door plaque */}
        <mesh position={[0.29, 3.16, 0]} rotation={[0, Math.PI / 2, 0]}>
          <planeGeometry args={[6.2, 0.64]} />
          <meshStandardMaterial
            map={maps.tinyCornerSign}
            roughness={0.32}
            metalness={0.42}
            emissive="#543F15"
            emissiveIntensity={0.22}
          />
        </mesh>
        <mesh position={[-0.08, 2.25, -1.55]} rotation={[0, Math.PI / 2, 0]}>
          <planeGeometry args={[2.75, 0.32]} />
          <meshStandardMaterial
            map={maps.candyInnerSign}
            emissive="#C6892C"
            emissiveIntensity={0.35}
            roughness={0.4}
          />
        </mesh>
        <mesh position={[0.11, 2.66, 2.15]} rotation={[0, Math.PI / 2, 0]}>
          <planeGeometry args={[0.68, 0.24]} />
          <meshStandardMaterial map={maps.no14Sign} roughness={0.35} metalness={0.3} />
        </mesh>
        {/* Wooden A-Frame Chalkboard */}
        <group position={[0.52, 0.44, -2.75]} rotation={[0, 0.35, 0]}>
          <mesh rotation={[0, Math.PI / 2, 0.16]} castShadow>
            <boxGeometry args={[0.52, 0.88, 0.04]} />
            <meshStandardMaterial map={maps.chalkboard} roughness={0.75} />
          </mesh>
          <mesh position={[-0.14, 0, 0]} rotation={[0, Math.PI / 2, -0.16]} castShadow>
            <boxGeometry args={[0.52, 0.88, 0.04]} />
            <meshStandardMaterial color="#3B2B1B" roughness={0.85} />
          </mesh>
        </group>
      </group>

      {/* === HERO STUDIO BLENDER BUILDING #2: VICTORIAN BAKERY (z = -6.4) === */}
      <group position={[LAYOUT.facadeX, LAYOUT.sidewalkY, -6.4]}>
        <primitive object={heroBakery} />
        <mesh position={[0.29, 2.98, 0]} rotation={[0, Math.PI / 2, 0]}>
          <planeGeometry args={[5.8, 0.56]} />
          <meshStandardMaterial map={maps.bakerySign} roughness={0.38} metalness={0.32} />
        </mesh>
        <mesh position={[0.75, 3.48, 1.8]} castShadow>
          <boxGeometry args={[0.96, 0.56, 0.07]} />
          <meshStandardMaterial map={maps.bakeryBracket} roughness={0.45} />
        </mesh>
      </group>

      {/* === BEVELED VICTORIAN TOWNHOUSES RECEDING DOWN STREET (Mid & Far Layers) === */}
      <DistantTownhouse position={[LAYOUT.facadeX, LAYOUT.sidewalkY, -12.8]} tint="#B95434" shopTint="#421C20" signTex={maps.tailorBracket} />
      <DistantTownhouse position={[LAYOUT.facadeX, LAYOUT.sidewalkY, -19.2]} tint="#C26444" shopTint="#173245" />
      <DistantTownhouse position={[LAYOUT.facadeX, LAYOUT.sidewalkY, -25.6]} tint="#C7A680" shopTint="#1B4634" />
      <DistantTownhouse position={[LAYOUT.facadeX, LAYOUT.sidewalkY, -31.8]} tint="#B5563B" shopTint="#3B251F" />

      {/* Opposite Street Side (FreshMart & Townhouses) */}
      {!cutawayMode && (
        <group>
          <DistantTownhouse position={[LAYOUT.oppositeFacadeX, LAYOUT.sidewalkY, 0]} rotationY={Math.PI} tint="#C9AD8C" shopTint="#194C30" />
          <mesh position={[LAYOUT.oppositeFacadeX - 0.3, LAYOUT.sidewalkY + 2.98, 0]} rotation={[0, -Math.PI / 2, 0]}>
            <planeGeometry args={[6.0, 0.6]} />
            <meshStandardMaterial map={maps.freshMartSign} roughness={0.35} />
          </mesh>
          <DistantTownhouse position={[LAYOUT.oppositeFacadeX, LAYOUT.sidewalkY, -6.6]} rotationY={Math.PI} tint="#B85639" shopTint="#263242" />
          <DistantTownhouse position={[LAYOUT.oppositeFacadeX, LAYOUT.sidewalkY, -13.2]} rotationY={Math.PI} tint="#C46C47" shopTint="#3A2622" />
          <DistantTownhouse position={[LAYOUT.oppositeFacadeX, LAYOUT.sidewalkY, -19.8]} rotationY={Math.PI} tint="#C4A784" shopTint="#1E4238" />
          <DistantTownhouse position={[LAYOUT.oppositeFacadeX, LAYOUT.sidewalkY, -26.4]} rotationY={Math.PI} tint="#B65B3E" shopTint="#2C2E3C" />
        </group>
      )}

      {/* === REALISTIC VICTORIAN T-JUNCTION TERRACE, CLOCK SPIRE, WINTER TREES, POSTBOX, DRAINS & CRATES === */}
      {!cutawayMode && <primitive object={streetDressing} />}

      {/* Real Poly Haven Cast-Iron Street Lamps */}
      <VictorianLamp position={[-0.42, LAYOUT.sidewalkY, -4.5]} withLight />
      <VictorianLamp position={[-0.42, LAYOUT.sidewalkY, -13.2]} withLight />
      <VictorianLamp position={[-0.42, LAYOUT.sidewalkY, -22.5]} />
      {!cutawayMode && (
        <>
          <VictorianLamp position={[5.65, LAYOUT.sidewalkY, -7.8]} rotationY={Math.PI} />
          <VictorianLamp position={[5.65, LAYOUT.sidewalkY, -17.5]} rotationY={Math.PI} />
        </>
      )}

      {/* Overhead Utility Wires */}
      {!cutawayMode &&
        utilityWires.map((geo, idx) => (
          <mesh key={idx} geometry={geo}>
            <meshBasicMaterial color="#1D222D" />
          </mesh>
        ))}
    </group>
  );
};

useGLTF.preload(LAMP_URL);
useGLTF.preload(PIGEON_URL);
useGLTF.preload(SHOP_URL);
useGLTF.preload(BAKERY_URL);
useGLTF.preload(CURB_URL);
useGLTF.preload(DRESSING_URL);
