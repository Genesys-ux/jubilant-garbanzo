import React, { useLayoutEffect } from "react";
import { useThree } from "@react-three/fiber";
import { Easing, interpolate } from "remotion";
import * as THREE from "three";

export interface CamKey {
  f: number;
  pos: [number, number, number];
  look: [number, number, number];
  fov: number;
}

export interface EvaluatedCamera {
  pos: [number, number, number];
  look: [number, number, number];
  fov: number;
}

const smoothEase = Easing.bezier(0.38, 0.0, 0.22, 1.0);

/**
 * Pure deterministic camera evaluator (used by both CameraRig and 2.5D billboards).
 * Zero handheld float; damped sinusoidal impact shake triggers ONLY when shakeAt is set.
 */
export function evaluateCamera(
  keys: CamKey[],
  localFrame: number,
  shakeAt?: number,
  shakeStrength = 0.065
): EvaluatedCamera {
  const frames = keys.map((k) => k.f);
  const lerp = (sel: (k: CamKey) => number) =>
    keys.length === 1
      ? sel(keys[0])
      : interpolate(localFrame, frames, keys.map(sel), {
          easing: smoothEase,
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });

  let x = lerp((k) => k.pos[0]);
  let y = lerp((k) => k.pos[1]);
  const z = lerp((k) => k.pos[2]);

  const lx = lerp((k) => k.look[0]);
  const ly = lerp((k) => k.look[1]);
  const lz = lerp((k) => k.look[2]);
  const fov = lerp((k) => k.fov);

  if (shakeAt !== undefined && localFrame >= shakeAt) {
    const t = (localFrame - shakeAt) / 30;
    const amp = shakeStrength * Math.exp(-t * 6.5);
    x += Math.sin(t * 78) * amp;
    y += Math.cos(t * 62) * amp * 0.72;
  }

  return {
    pos: [x, y, z],
    look: [lx, ly, lz],
    fov,
  };
}

export const CameraRig: React.FC<{
  evaluated: EvaluatedCamera;
}> = ({ evaluated }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;

  useLayoutEffect(() => {
    camera.position.set(evaluated.pos[0], evaluated.pos[1], evaluated.pos[2]);
    camera.fov = evaluated.fov;
    camera.near = 0.08;
    camera.far = 220;
    camera.lookAt(evaluated.look[0], evaluated.look[1], evaluated.look[2]);
    camera.updateProjectionMatrix();
  }, [camera, evaluated]);

  return null;
};
