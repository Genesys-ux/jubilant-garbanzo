import React from "react";
import { ThreeCanvas } from "@remotion/three";
import { AbsoluteFill, Series, useVideoConfig } from "remotion";
import * as THREE from "three";
import { GRADING } from "./palette";
import { SHOTS, type ShotSpec } from "./shots";
import { ShotScene } from "./three/ShotScene";
import {
  ChannelWatermark,
  FinalCTAOverlay,
  ImpactFlash,
  ShotCaptions,
} from "./ui/Overlays";

const ShotUnit: React.FC<{ shot: ShotSpec }> = ({ shot }) => {
  const { width, height } = useVideoConfig();

  return (
    <AbsoluteFill style={{ backgroundColor: "#141A26" }}>
      <ThreeCanvas
        width={width}
        height={height}
        shadows="percentage"
        dpr={1}
        gl={{
          antialias: false,
          powerPreference: "high-performance",
          toneMapping: THREE.ACESFilmicToneMapping,
          toneMappingExposure: GRADING.exposure,
        }}
      >
        <ShotScene shot={shot} />
      </ThreeCanvas>
      <ShotCaptions captions={shot.captions} />
      {shot.id === "climax_crash" && <ImpactFlash hitFrame={18} />}
      {shot.id === "science_cutaway" && <FinalCTAOverlay startFrame={62} />}
    </AbsoluteFill>
  );
};

export const BollardStory: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0E131D" }}>
      <Series>
        {SHOTS.map((shot) => (
          <Series.Sequence
            key={shot.id}
            name={shot.name}
            durationInFrames={shot.durationInFrames}
          >
            <ShotUnit shot={shot} />
          </Series.Sequence>
        ))}
      </Series>
      <ChannelWatermark />
    </AbsoluteFill>
  );
};
