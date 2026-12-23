import React, { useMemo } from "react";
import { useGLTF } from "@react-three/drei";
import { staticFile } from "remotion";
import * as THREE from "three";
import { makeBollardPaintTexture, makeBollardPlateTexture } from "./textures";

const BOLLARD_URL = staticFile("models/studio/hero_bollard.glb");

export interface BollardProps {
  position: [number, number, number];
  label: string;
  /** 0 = intact yellow outer shell, 1 = shell clipped open cleanly to reveal sculpted rebar & concrete core */
  xray?: number;
  /** Render subterranean steel sleeve, displaced concrete core & rusted rebar cage */
  showUnderground?: boolean;
  /** Snow beret on top of dome */
  snowCap?: boolean;
  rotationY?: number;
}

export const Bollard: React.FC<BollardProps> = ({
  position,
  label,
  xray = 0,
  showUnderground = false,
  snowCap = true,
  rotationY = 0.25,
}) => {
  const { scene } = useGLTF(BOLLARD_URL);

  const { paintMap, plateMap } = useMemo(
    () => ({
      paintMap: makeBollardPaintTexture(),
      plateMap: makeBollardPlateTexture(label),
    }),
    [label]
  );

  // World-space clipping plane slicing the +X camera-facing half open during X-ray
  const clipPlanes = useMemo(() => {
    if (xray <= 0.001) return [];
    const cutX = THREE.MathUtils.lerp(position[0] + 0.18, position[0] - 0.01, xray);
    return [new THREE.Plane(new THREE.Vector3(-1, 0, 0), cutX)];
  }, [xray, position]);

  const cloned = useMemo(() => {
    const root = scene.clone(true);
    root.traverse((obj) => {
      if (!(obj as THREE.Mesh).isMesh) return;
      const mesh = obj as THREE.Mesh;
      mesh.castShadow = true;
      mesh.receiveShadow = true;

      // Toggle visibility of subterranean rebar/concrete core and sculpted snow cap
      if (mesh.name.startsWith("Core_")) {
        mesh.visible = showUnderground || xray > 0.01;
      }
      if (mesh.name === "Bollard_SnowCap") {
        mesh.visible = snowCap && xray < 0.25;
      }

      // Clone material so each bollard can independently clip & display weathered paint map
      if (mesh.material) {
        const mat = (mesh.material as THREE.MeshStandardMaterial).clone();
        if (mesh.name === "Bollard_Shell") {
          mat.map = paintMap;
          mat.color.set("#FFFFFF");
          mat.needsUpdate = true;
        }
        if (
          mesh.name === "Bollard_Shell" ||
          mesh.name.startsWith("Bollard_Band_") ||
          mesh.name === "Core_GalvSleeve"
        ) {
          mat.clippingPlanes = clipPlanes;
          mat.side = xray > 0.01 ? THREE.DoubleSide : THREE.FrontSide;
        }
        mesh.material = mat;
      }
    });
    return root;
  }, [scene, paintMap, clipPlanes, showUnderground, snowCap, xray]);

  return (
    <group position={position} rotation={[0, rotationY, 0]}>
      <primitive object={cloned} />
      {/* Stamped riveted metal plate ("01" .. "05") */}
      {xray < 0.35 && (
        <mesh position={[0, 0.155, 0.107]} castShadow>
          <boxGeometry args={[0.084, 0.044, 0.008]} />
          <meshStandardMaterial map={plateMap} roughness={0.42} metalness={0.38} />
        </mesh>
      )}
    </group>
  );
};

useGLTF.preload(BOLLARD_URL);
