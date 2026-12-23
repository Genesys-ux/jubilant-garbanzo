import React from "react";
import { Environment } from "@react-three/drei";
import {
  Bloom,
  BrightnessContrast,
  DepthOfField,
  EffectComposer,
  HueSaturation,
  N8AO,
  ToneMapping,
  Vignette,
} from "@react-three/postprocessing";
import { ToneMappingMode } from "postprocessing";
import { staticFile } from "remotion";
import { GRADING, PALETTE } from "../palette";

const SKY_HDRI = staticFile(
  "hdri/polyhaven-kloofendal_38d_partly_cloudy_puresky/kloofendal_38d_partly_cloudy_puresky_2k.hdr"
);

export const StreetLighting: React.FC<{ isIceberg?: boolean }> = ({ isIceberg = false }) => {
  if (isIceberg) {
    return (
      <>
        <directionalLight position={[-11, 7, 5]} intensity={2.9} color="#FFF4E2" />
        <hemisphereLight args={["#AED6FF", "#0C578E", 1.35]} />
        {/* Photographic partly-cloudy blue daylight HDRI as REAL sky backdrop! */}
        <Environment
          files={SKY_HDRI}
          background
          backgroundIntensity={0.85}
          backgroundRotation={[0, 1.35, 0]}
          environmentIntensity={0.55}
        />
      </>
    );
  }

  return (
    <>
      {/* Low winter morning key light from front-right high azimuth casting clean shadows toward shop */}
      <directionalLight
        castShadow
        position={[12, 11, 10]}
        intensity={4.0}
        color={PALETTE.sunWarm}
        shadow-mapSize={[2048, 2048]}
        shadow-bias={-0.00025}
        shadow-normalBias={0.025}
        shadow-camera-left={-16}
        shadow-camera-right={16}
        shadow-camera-top={16}
        shadow-camera-bottom={-16}
        shadow-camera-near={1}
        shadow-camera-far={52}
      />
      {/* Cool winter sky hemisphere fill vs warm ground bounce */}
      <hemisphereLight args={[PALETTE.hemiSky, PALETTE.hemiGround, 1.05]} />
      {/* Subtle cool rim backlight down the street corridor */}
      <directionalLight position={[-6, 7, -18]} intensity={1.05} color="#A6C8FF" />
      {/* Real CC0 Photographic Partly-Cloudy Daylight Sky HDRI tuned for deep crisp blue sky & target luma 112! */}
      <Environment
        files={SKY_HDRI}
        background
        backgroundIntensity={0.64}
        backgroundRotation={[0, 2.35, 0]}
        environmentIntensity={0.46}
      />
      {/* Atmospheric winter depth haze starting cleanly behind midground (Layer 2 Far Background) */}
      <fog attach="fog" args={[PALETTE.fogWinter, 20, 68]} />
    </>
  );
};

export interface PostFXProps {
  /** World-space focus distance from camera (meters); omit to disable DOF */
  focusWorldDistance?: number;
  /** World-space sharp depth zone (meters); smaller = stronger foreground/background cinema bokeh! */
  focusWorldRange?: number;
  bokehScale?: number;
  bloomIntensity?: number;
}

export const PostFX: React.FC<PostFXProps> = ({
  focusWorldDistance,
  focusWorldRange = 1.85,
  bokehScale = 6.2,
  bloomIntensity = 0.62,
}) => {
  const hasDof = focusWorldDistance !== undefined && bokehScale > 0;
  return (
    <EffectComposer multisampling={4}>
      <N8AO aoRadius={0.68} intensity={2.25} distanceFalloff={0.8} quality="high" />
      <DepthOfField
        worldFocusDistance={focusWorldDistance ?? 6}
        worldFocusRange={hasDof ? focusWorldRange : 500}
        bokehScale={hasDof ? bokehScale : 0}
      />
      <Bloom
        intensity={bloomIntensity}
        luminanceThreshold={0.92}
        luminanceSmoothing={0.22}
        mipmapBlur
      />
      <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
      <HueSaturation saturation={GRADING.saturation} />
      <BrightnessContrast brightness={-0.015} contrast={GRADING.contrast} />
      <Vignette offset={GRADING.vignetteOffset} darkness={GRADING.vignetteDarkness} />
    </EffectComposer>
  );
};
