import React from "react";
import { loadFont } from "@remotion/google-fonts/Montserrat";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import type { CaptionChunk } from "../shots";

const { fontFamily } = loadFont("normal", {
  weights: ["700", "800", "900"],
  subsets: ["latin"],
});

/** Crisp Segment Zero-style 1-3 word centered white captions */
export const ShotCaptions: React.FC<{ captions: CaptionChunk[] }> = ({ captions }) => {
  const frame = useCurrentFrame();
  const active = captions.find((c) => frame >= c.startFrame && frame < c.endFrame);
  if (!active) return null;

  const localF = frame - active.startFrame;

  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        justifyContent: "flex-end",
        alignItems: "center",
        paddingBottom: 350,
      }}
    >
      <div
        style={{
          fontFamily,
          fontWeight: 900,
          fontSize: 64,
          lineHeight: 1.08,
          color: "#FFFFFF",
          textAlign: "center",
          letterSpacing: -0.8,
          maxWidth: "88%",
          WebkitTextStroke: "3px rgba(14, 12, 18, 0.82)",
          paintOrder: "stroke fill",
          textShadow: "0 5px 0 rgba(10, 8, 16, 0.72), 0 8px 24px rgba(0, 0, 0, 0.58)",
          scale: `${interpolate(localF, [0, 3], [0.92, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.out(Easing.cubic),
          })}`,
        }}
      >
        {active.text}
      </div>
    </AbsoluteFill>
  );
};

/** Subtle channel watermark in clean upper safe zone (never collides with CTA) */
export const ChannelWatermark: React.FC<{ label?: string }> = ({
  label = "Ø SEGMENT ZERO · REMAKE",
}) => (
  <AbsoluteFill
    style={{
      pointerEvents: "none",
      alignItems: "center",
      paddingTop: 92,
    }}
  >
    <div
      style={{
        fontFamily,
        fontWeight: 700,
        fontSize: 22,
        letterSpacing: 4.5,
        color: "rgba(255, 255, 255, 0.56)",
        textShadow: "0 2px 8px rgba(0,0,0,0.45)",
      }}
    >
      {label}
    </div>
  </AbsoluteFill>
);

/** Crisp 1-frame subtle impact flash on crash beat */
export const ImpactFlash: React.FC<{ hitFrame: number }> = ({ hitFrame }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [hitFrame - 1, hitFrame, hitFrame + 4], [0, 0.22, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  if (opacity <= 0.001) return null;
  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#FFFDF6",
        opacity,
        pointerEvents: "none",
      }}
    />
  );
};

/** Final CTA Card ("COMMENT ZERO" over wide subterranean concrete slab reveal) */
export const FinalCTAOverlay: React.FC<{ startFrame: number }> = ({ startFrame }) => {
  const frame = useCurrentFrame();
  if (frame < startFrame) return null;
  const f = frame - startFrame;

  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        alignItems: "center",
        paddingTop: 155,
        opacity: interpolate(f, [0, 8], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        }),
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          scale: `${interpolate(f, [0, 10], [0.88, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.out(Easing.back(1.3)),
          })}`,
        }}
      >
        <div
          style={{
            fontFamily,
            fontWeight: 900,
            fontSize: 54,
            letterSpacing: 3,
            color: "#FFFFFF",
            textShadow: "0 4px 18px rgba(0,0,0,0.75)",
          }}
        >
          COMMENT
        </div>
        <div
          style={{
            fontFamily,
            fontWeight: 900,
            fontSize: 162,
            lineHeight: 0.92,
            letterSpacing: -2,
            backgroundImage: "linear-gradient(180deg, #FFE494 0%, #F7A734 55%, #DF7418 100%)",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
            filter: "drop-shadow(0 8px 16px rgba(0,0,0,0.72))",
          }}
        >
          ZERO
        </div>
        <div
          style={{
            fontFamily,
            fontWeight: 700,
            fontSize: 31,
            marginTop: 14,
            color: "#FFFFFF",
            textShadow: "0 3px 12px rgba(0,0,0,0.85)",
          }}
        >
          Built with Three.js + Remotion
        </div>
      </div>
    </AbsoluteFill>
  );
};
