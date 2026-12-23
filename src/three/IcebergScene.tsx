import React, { useMemo } from "react";
import { useGLTF, useTexture } from "@react-three/drei";
import { random, staticFile } from "remotion";
import * as THREE from "three";
import { configureRepeat, makeCausticsTexture } from "./textures";

const ICEBERG_URL = staticFile("models/studio/iceberg_sculpt.glb");

export const IcebergScene: React.FC<{ localFrame: number }> = ({ localFrame }) => {
  const { scene } = useGLTF(ICEBERG_URL);
  const [snowNorRaw] = useTexture([
    staticFile("textures/polyhaven-snow_02/snow_02_nor_gl_1k.jpg"),
  ]);

  const causticsTex = useMemo(() => makeCausticsTexture(), []);
  const snowNor = useMemo(() => configureRepeat(snowNorRaw, 3.0, 3.0, false), [snowNorRaw]);

  // Smooth large-scale drifting water caustics
  const animatedCaustics = useMemo(() => {
    const t = causticsTex.clone();
    t.wrapS = THREE.RepeatWrapping;
    t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(1.65, 2.3);
    t.offset.set(localFrame * 0.0028, -localFrame * 0.0018);
    t.needsUpdate = true;
    return t;
  }, [causticsTex, localFrame]);

  // Clone V2 sharp sculpted Blender glacier
  const sculptedBerg = useMemo(() => {
    const root = scene.clone(true);
    root.traverse((obj) => {
      if (!(obj as THREE.Mesh).isMesh) return;
      const mesh = obj as THREE.Mesh;
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      if (mesh.name === "Iceberg_Submerged") {
        mesh.material = new THREE.MeshPhysicalMaterial({
          map: animatedCaustics,
          normalMap: snowNor,
          normalScale: new THREE.Vector2(0.7, 0.7),
          color: new THREE.Color("#42DAFA"),
          emissive: new THREE.Color("#0B7DA8"),
          emissiveIntensity: 0.44,
          roughness: 0.48,
          clearcoat: 0.1,
          clearcoatRoughness: 0.45,
        });
      } else if (mesh.name === "Iceberg_Tip") {
        mesh.material = new THREE.MeshPhysicalMaterial({
          color: new THREE.Color("#DFEAF4"),
          normalMap: snowNor,
          normalScale: new THREE.Vector2(1.3, 1.3),
          roughness: 0.68,
          clearcoat: 0.06,
          sheen: 0.25,
          sheenColor: new THREE.Color("#FFFFFF"),
        });
      }
    });
    return root;
  }, [scene, animatedCaustics, snowNor]);

  // Choppy sunlit 3D ocean surface mesh
  const oceanGeo = useMemo(() => {
    const geo = new THREE.PlaneGeometry(58, 42, 64, 48);
    geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position;
    const t = localFrame * 0.055;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const z = pos.getZ(i);
      const wave =
        Math.sin(x * 1.15 + t) * 0.048 +
        Math.cos(z * 1.45 - t * 0.9) * 0.042 +
        Math.sin((x - z) * 2.6 + t * 1.4) * 0.02;
      pos.setY(i, wave);
    }
    geo.computeVertexNormals();
    return geo;
  }, [localFrame]);

  const { bubbles, distantPeaks, godRayTex } = useMemo(() => {
    const b = Array.from({ length: 120 }, (_, i) => ({
      x: (random(`bub-x-${i}`) - 0.5) * 7.2,
      y0: -6.2 + random(`bub-y-${i}`) * 5.8,
      z: -1.5 + random(`bub-z-${i}`) * 4.5,
      speed: 0.008 + random(`bub-s-${i}`) * 0.015,
      r: 0.011 + random(`bub-r-${i}`) * 0.026,
    }));

    const peaks = [
      { pos: [-10.5, 1.35, -24] as [number, number, number], s: [7.5, 3.2, 3] as [number, number, number] },
      { pos: [-3.5, 0.85, -28] as [number, number, number], s: [8.0, 2.1, 3] as [number, number, number] },
      { pos: [9.5, 1.25, -25] as [number, number, number], s: [6.8, 2.7, 3] as [number, number, number] },
    ];

    const canvas = document.createElement("canvas");
    canvas.width = 128;
    canvas.height = 512;
    const ctx = canvas.getContext("2d")!;
    const hGrad = ctx.createLinearGradient(0, 0, 128, 0);
    hGrad.addColorStop(0, "rgba(140, 238, 255, 0)");
    hGrad.addColorStop(0.5, "rgba(165, 244, 255, 1)");
    hGrad.addColorStop(1, "rgba(140, 238, 255, 0)");
    ctx.fillStyle = hGrad;
    ctx.fillRect(0, 0, 128, 512);
    ctx.globalCompositeOperation = "destination-in";
    const vGrad = ctx.createLinearGradient(0, 0, 0, 512);
    vGrad.addColorStop(0, "rgba(255,255,255,0)");
    vGrad.addColorStop(0.14, "rgba(255,255,255,0.95)");
    vGrad.addColorStop(0.75, "rgba(255,255,255,0.35)");
    vGrad.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = vGrad;
    ctx.fillRect(0, 0, 128, 512);
    const tex = new THREE.CanvasTexture(canvas);
    tex.colorSpace = THREE.SRGBColorSpace;

    return { bubbles: b, distantPeaks: peaks, godRayTex: tex };
  }, []);

  const bobY = Math.sin(localFrame * 0.045) * 0.045;

  return (
    <group>
      {/* Note: Above-water sky uses the real photographic Poly Haven cloudy blue sky HDRI background! */}
      {/* Underwater deep oceanic backdrop wall strictly below waterline (y <= 0) */}
      <mesh position={[0, -14.5, -20]}>
        <planeGeometry args={[86, 29]} />
        <meshBasicMaterial color="#0A4C82" toneMapped={false} />
      </mesh>
      <mesh position={[0, -2.6, -16]}>
        <planeGeometry args={[76, 5.2]} />
        <meshBasicMaterial color="#1473AD" transparent opacity={0.72} toneMapped={false} />
      </mesh>

      {/* Distant misty snow-capped arctic mountains along horizon */}
      {distantPeaks.map((pk, idx) => (
        <mesh key={idx} position={pk.pos} scale={pk.s}>
          <coneGeometry args={[1, 1, 7]} />
          <meshStandardMaterial color="#D6E5F4" roughness={0.95} />
        </mesh>
      ))}

      {/* Tiny distant seabirds soaring above the glacier peak (like ref_05_iceberg!) */}
      {[
        [-1.95 + localFrame * 0.008, 2.55, -5.5],
        [-1.35 + localFrame * 0.007, 2.72, -6.2],
        [-0.75 + localFrame * 0.009, 2.48, -5.8],
      ].map(([bx, by, bz], i) => (
        <group key={i} position={[bx, by, bz]} scale={0.14}>
          <mesh position={[-0.35, 0, 0]} rotation={[0, 0, 0.35 + Math.sin(localFrame * 0.35 + i) * 0.25]}>
            <boxGeometry args={[0.7, 0.07, 0.14]} />
            <meshBasicMaterial color="#2C3E52" />
          </mesh>
          <mesh position={[0.35, 0, 0]} rotation={[0, 0, -0.35 - Math.sin(localFrame * 0.35 + i) * 0.25]}>
            <boxGeometry args={[0.7, 0.07, 0.14]} />
            <meshBasicMaterial color="#2C3E52" />
          </mesh>
        </group>
      ))}

      {/* === V2 SHARP SCULPTED BLENDER GLACIER ICEBERG (sunk slightly into ocean so zero dark waterline seam!) === */}
      <group position={[0, bobY - 0.12, 0]} scale={[0.92, 0.96, 0.92]}>
        <primitive object={sculptedBerg} />
      </group>

      {/* === CHOPPY SUNLIT 3D OCEAN WATERLINE SURFACE === */}
      <mesh geometry={oceanGeo} position={[0, 0.04, -4]}>
        <meshPhysicalMaterial
          color="#289EC6"
          emissive="#105E84"
          emissiveIntensity={0.28}
          normalMap={snowNor}
          normalScale={new THREE.Vector2(0.55, 0.55)}
          roughness={0.14}
          metalness={0.08}
          clearcoat={0.95}
          clearcoatRoughness={0.08}
          transparent
          opacity={0.82}
        />
      </mesh>

      {/* Soft diagonal volumetric underwater sunlight shafts */}
      {[-2.8, -1.5, 1.5, 2.8].map((gx, i) => (
        <mesh
          key={i}
          position={[gx, -3.1, 0.7 + (i % 2) * 0.5]}
          rotation={[0, 0, i < 2 ? 0.26 : -0.24]}
        >
          <planeGeometry args={[1.1, 7.2]} />
          <meshBasicMaterial
            map={godRayTex}
            transparent
            opacity={0.22}
            blending={THREE.AdditiveBlending}
            depthWrite={false}
            side={THREE.DoubleSide}
            toneMapped={false}
          />
        </mesh>
      ))}

      {/* Rising underwater bubbles */}
      {bubbles.map((b, i) => {
        const y = ((b.y0 + localFrame * b.speed + 6.2) % 5.8) - 6.0;
        return (
          <mesh key={i} position={[b.x, y, b.z]}>
            <sphereGeometry args={[b.r, 8, 8]} />
            <meshBasicMaterial color="#BCEEFF" transparent opacity={0.55} toneMapped={false} />
          </mesh>
        );
      })}
    </group>
  );
};

useGLTF.preload(ICEBERG_URL);
