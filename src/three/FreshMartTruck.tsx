import React, { useMemo } from "react";
import { useGLTF } from "@react-three/drei";
import { random, staticFile } from "remotion";
import * as THREE from "three";
import { PALETTE } from "../palette";
import {
  makeAppleBadgeTexture,
  makeCabStickerTexture,
  makeFreshMartSideTexture,
  makeLicensePlateTexture,
  makeWindshieldCrackTexture,
} from "./textures";

const TRUCK_URL = staticFile("models/studio/freshmart_truck.glb");

export interface FreshMartTruckProps {
  position: [number, number, number];
  rotationY?: number;
  wheelSpin?: number;
  /** 0 = intact detailed truck, 1 = deep V-crumple + breakaway tilted headlight pods + engine exposure */
  crumple?: number;
  pitch?: number;
  impactElapsedSec?: number;
  headlightsOn?: boolean;
}

const ImpactDebrisBurst: React.FC<{ elapsedSec: number }> = ({ elapsedSec }) => {
  const particles = useMemo(() => {
    return Array.from({ length: 135 }, (_, i) => {
      const isGlass = i % 3 === 0;
      const spreadX = (random(`db-vx-${i}`) - 0.5) * 5.0;
      const upY = 1.5 + random(`db-vy-${i}`) * 4.0;
      const fwdZ = 1.1 + random(`db-vz-${i}`) * 4.8;
      const sz = isGlass
        ? 0.013 + random(`db-sz-${i}`) * 0.022
        : 0.014 + random(`db-sz-${i}`) * 0.026;
      return {
        x0: (random(`db-x0-${i}`) - 0.5) * 1.65,
        y0: 0.35 + random(`db-y0-${i}`) * 1.9,
        z0: 2.38 + (random(`db-z0-${i}`) - 0.5) * 0.25,
        vx: spreadX * 1.12,
        vy: upY * 0.88,
        vz: fwdZ * 0.85,
        rx: random(`db-rx-${i}`) * 14,
        ry: random(`db-ry-${i}`) * 14,
        sz,
        isGlass,
      };
    });
  }, []);

  if (elapsedSec <= 0) return null;
  const g = -9.8;

  return (
    <group>
      {particles.map((p, i) => {
        const t = elapsedSec;
        const x = p.x0 + p.vx * t;
        const rawY = p.y0 + p.vy * t + 0.5 * g * t * t;
        const y = Math.max(0.03, rawY);
        const z = p.z0 + p.vz * t;
        const settled = rawY <= 0.03;
        return (
          <mesh
            key={i}
            position={[x, y, z]}
            rotation={settled ? [0, p.ry, 0] : [p.rx * t, p.ry * t, p.rx * t * 0.6]}
            scale={p.isGlass ? [p.sz * 1.5, p.sz * 0.2, p.sz] : [p.sz, p.sz * 0.72, p.sz]}
          >
            <dodecahedronGeometry args={[1, 0]} />
            <meshStandardMaterial
              color={p.isGlass ? "#DDEEFF" : PALETTE.snowPure}
              emissive={p.isGlass ? "#A8D0F5" : "#000000"}
              emissiveIntensity={p.isGlass ? 0.3 : 0}
              roughness={p.isGlass ? 0.1 : 0.65}
              metalness={p.isGlass ? 0.3 : 0}
            />
          </mesh>
        );
      })}
    </group>
  );
};

export const FreshMartTruck: React.FC<FreshMartTruckProps> = ({
  position,
  rotationY = 0,
  wheelSpin = 0,
  crumple = 0,
  pitch = 0,
  impactElapsedSec,
}) => {
  const { scene } = useGLTF(TRUCK_URL);
  const { sideTex, badgeTex, plateTex, crackTex, stickerTex } = useMemo(
    () => ({
      sideTex: makeFreshMartSideTexture(),
      badgeTex: makeAppleBadgeTexture(),
      plateTex: makeLicensePlateTexture("FM 7024"),
      crackTex: makeWindshieldCrackTexture(),
      stickerTex: makeCabStickerTexture(),
    }),
    []
  );

  const cloned = useMemo(() => {
    const root = scene.clone(true);
    root.traverse((obj) => {
      // Physically break, tilt & splay separate hinged Headlight Pods on impact (like ref_04_crash!)
      if (obj.name === "HeadlightPod_L" || obj.name === "HeadlightPod_R") {
        const side = obj.name === "HeadlightPod_L" ? -1 : 1;
        obj.position.x = side * (0.84 + crumple * 0.2);
        obj.position.y = 0.8 - crumple * 0.18;
        obj.position.z = 2.33 - crumple * 0.12;
        obj.rotation.set(crumple * 0.22, side * crumple * 0.42, -side * crumple * 0.36);
      }

      if (!(obj as THREE.Mesh).isMesh) return;
      const mesh = obj as THREE.Mesh;
      mesh.castShadow = mesh.name !== "Truck_Windshield";
      mesh.receiveShadow = true;

      // Crystal-clear transparent see-through windshield glass so cab interior reads crisply!
      if (mesh.name === "Truck_Windshield") {
        mesh.material = new THREE.MeshPhysicalMaterial({
          color: new THREE.Color("#C4DFF6"),
          roughness: 0.06,
          metalness: 0.08,
          clearcoat: 1.0,
          transparent: true,
          opacity: 0.17,
          depthWrite: false,
        });
      }

      // Drive REAL Blender-sculpted 'Crumple' Shape Key on Cab Front!
      if (mesh.morphTargetInfluences && mesh.morphTargetInfluences.length > 0) {
        mesh.morphTargetInfluences[0] = crumple;
      }

      // Spin all 4 sculpted wheels deterministically
      if (mesh.name.startsWith("Wheel_")) {
        mesh.rotation.x = wheelSpin;
      }
    });
    return root;
  }, [scene, crumple, wheelSpin]);

  // Center Apple emblem recedes neatly inside the V-crumple pocket
  const badgeIndent = crumple * 0.56;

  return (
    <group position={position} rotation={[pitch, rotationY, 0]}>
      <primitive object={cloned} />

      {/* Subtle warm interior cab fill light so steering wheel, seats & dashboard read clearly through windshield! */}
      <pointLight position={[0, 1.95, 1.75]} color="#E6F0FF" intensity={2.2} distance={3.2} decay={2} />

      {/* FreshMart Smiling Apple Cargo Box Decals */}
      <mesh position={[1.098, 1.74, -1.08]} rotation={[0, Math.PI / 2, 0]}>
        <planeGeometry args={[3.45, 1.85]} />
        <meshPhysicalMaterial map={sideTex} roughness={0.3} clearcoat={0.65} />
      </mesh>
      <mesh position={[-1.098, 1.74, -1.08]} rotation={[0, -Math.PI / 2, 0]}>
        <planeGeometry args={[3.45, 1.85]} />
        <meshPhysicalMaterial map={sideTex} roughness={0.3} clearcoat={0.65} />
      </mesh>

      {/* Center Red Apple Emblem inside Chrome Badge Bezel */}
      <mesh position={[0, 1.16 + crumple * 0.03, 2.418 - badgeIndent]}>
        <circleGeometry args={[0.114, 24]} />
        <meshStandardMaterial map={badgeTex} roughness={0.28} />
      </mesh>

      {/* Roof Fridge Unit Mini Apple Emblem */}
      <mesh position={[0, 2.76, 1.915]}>
        <circleGeometry args={[0.075, 20]} />
        <meshStandardMaterial map={badgeTex} roughness={0.3} />
      </mesh>

      {/* Front License Plate FM 7024 */}
      {crumple < 0.65 && (
        <mesh position={[0, 0.46, 2.482 - badgeIndent * 0.85]}>
          <planeGeometry args={[0.52, 0.13]} />
          <meshStandardMaterial map={plateTex} roughness={0.35} />
        </mesh>
      )}

      {/* Yellow "27" inspection sticker in lower-right windshield corner (like ref_04_crash!) */}
      <mesh position={[0.78, 1.54, 2.332]} rotation={[-0.08, 0, 0]}>
        <planeGeometry args={[0.11, 0.11]} />
        <meshStandardMaterial map={stickerTex} roughness={0.4} />
      </mesh>

      {/* Shattered Spiderweb Windshield Crack Overlay (transparent glass behind shows full interior!) */}
      {crumple > 0.12 && (
        <mesh position={[0, 1.82, 2.34]} rotation={[-0.08, 0, 0]}>
          <planeGeometry args={[1.84, 0.84]} />
          <meshBasicMaterial
            map={crackTex}
            transparent
            opacity={Math.min(0.95, crumple * 1.35)}
            depthWrite={false}
            toneMapped={false}
          />
        </mesh>
      )}

      {impactElapsedSec !== undefined && <ImpactDebrisBurst elapsedSec={impactElapsedSec} />}
    </group>
  );
};

useGLTF.preload(TRUCK_URL);
